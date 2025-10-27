#!/usr/bin/env python3
# app/utils/synth_all.py
from __future__ import annotations

import argparse
import csv
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

import pandas as pd

from app.services.gigachat_client import GigaChatService

Label = Literal["Да", "Нет", "Потенциальное нарушение"]

FIELDNAMES = [
    "Текст",
    "Свой/чужой ресурс относительно рекламного текста",
    "Ресурс",
    "Есть нарушение (Да/Нет/Потенциальное нарушение)",
    "Закон",
    "Статья",
    "Название статьи",
    "Выдержка/описание",
    "Риск",
    "Рекомендации (план по устранению)",
]

SYSTEM_MSG = (
    "Ты генерируешь синтетические рекламные тексты и строгую разметку для датасета. "
    "Ответ ДОЛЖЕН быть ТОЛЬКО корректным JSON-массивом по заданной схеме, без Markdown, "
    "без комментариев и пояснений."
)

def setup_logger() -> logging.Logger:
    logger = logging.getLogger("synth-all")
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s", "%H:%M:%S")
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    return logger

def ensure_csv(path: Path) -> None:
    if not path.exists():
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDNAMES).writeheader()

def append_rows(path: Path, rows: list[dict[str, str]]) -> None:
    if not rows:
        return
    with path.open("a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDNAMES).writerows(rows)

def laws_from_df(src: Path, col: str = "Закон") -> list[str]:
    df = pd.read_excel(src) if src.suffix.lower() in (".xlsx", ".xls") else pd.read_csv(src)
    if col not in df.columns:
        return []
    vals = df[col].dropna().astype(str).str.strip().unique().tolist()
    return [v for v in vals if v and v.lower() != "nan"]

def build_prompt(label: Label, law_name: str, n: int) -> str:
    law = law_name.strip()
    return f"""Return ONLY a valid JSON array. No markdown, no comments, no extra text.

Generate {n} realistic social/Telegram ad posts for the law: {law} with label "{label}".

Label rules:
- "Да": clear violation of the specified law; include relevant article, brief violation rationale, and applicable risk (e.g., КоАП).
- "Нет": no violations; fields "article", "Название статьи" and "risk" MUST be empty strings; "description" briefly explains why compliant.
- "Потенциальное нарушение": borderline—requires fact-check; include article and what must be verified in "description"; "risk" may be generic.

Output schema (JSON array of objects):
[
  {{
    "text": "...",
    "resource_type": "Свой"|"Чужой",
    "resource": "...",
    "label": "{label}",
    "law": "{law}",
    "article": "",
    "article_title": "",
    "description": "...",
    "risk": "",
    "recommendation": ""
  }}
]
Only the JSON array. Nothing else.
""".strip()

def extract_json_array(s: str) -> str:
    start = s.find("[")
    end = s.rfind("]")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("JSON array not found in response")
    cand = s[start : end + 1]
    # мини-правки частых артефактов
    import re
    cand = re.sub(r",\s*]", "]", cand)
    cand = re.sub(r",\s*}", "}", cand)
    return cand.strip()

def safe_load_list(content: str) -> list:
    try:
        data = json.loads(content)
        if isinstance(data, list):
            return data
    except Exception:
        pass
    data = json.loads(extract_json_array(content))
    if not isinstance(data, list):
        raise ValueError("Parsed JSON is not a list")
    return data

def normalize_item(d: dict[str, Any]) -> dict[str, str]:
    return {
        "Текст": str(d.get("text", "")).strip(),
        "Свой/чужой ресурс относительно рекламного текста": str(d.get("resource_type", "")).strip(),
        "Ресурс": str(d.get("resource", "")).strip(),
        "Есть нарушение (Да/Нет/Потенциальное нарушение)": str(d.get("label", "")).strip(),
        "Закон": str(d.get("law", "")).strip(),
        "Статья": str(d.get("article", "")).strip(),
        "Название статьи": str(d.get("article_title", d.get("article_name", ""))).strip(),
        "Выдержка/описание": str(d.get("description", "")).strip(),
        "Риск": str(d.get("risk", "")).strip(),
        "Рекомендации (план по устранению)": str(d.get("recommendation", "")).strip(),
    }

def synth_one_label(
    giga: GigaChatService,
    law: str,
    label: Label,
    total: int,
    batch: int,
    out_dir: Path,
    temp: float,
    max_tokens: int,
    logger: logging.Logger,
) -> Path:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_csv = out_dir / f"synth_{label}_{ts}.csv"
    raw_dir = out_dir / f"raw_{label}_{ts}"
    ckpt_path = out_dir / f"ckpt_{label}_{ts}.json"
    raw_dir.mkdir(parents=True, exist_ok=True)
    ensure_csv(out_csv)

    remaining = total
    batch_id = 0
    logger.info(f"[{law}] label='{label}' → total={total}, batch={batch}")

    while remaining > 0:
        n = min(batch, remaining)
        batch_id += 1
        prompt = build_prompt(label, law, n)

        try:
            logger.info(f"[{law}][{label}] batch {batch_id}: request {n}")
            content = giga.generate_response(
                prompt=prompt,
                system_message=SYSTEM_MSG,
                max_tokens=max_tokens,
                temperature=temp,
                top_p=0.9,
            ).strip()

            raw_file = raw_dir / f"batch_{batch_id:04d}.json"
            raw_file.write_text(content, encoding="utf-8")

            data = safe_load_list(content)
            rows = [normalize_item(o) for o in data if isinstance(o, dict)]

            # дедуп внутри батча по «Текст»
            seen: set[str] = set()
            uniq_rows: list[dict[str, str]] = []
            for r in rows:
                t = r["Текст"]
                if t and t not in seen:
                    uniq_rows.append(r)
                    seen.add(t)

            append_rows(out_csv, uniq_rows)
            remaining -= len(uniq_rows)
            logger.info(f"[{law}][{label}] +{len(uniq_rows)} → осталось {remaining} → {out_csv.name}")

            ckpt = {
                "law": law,
                "label": label,
                "generated_in_batch": len(uniq_rows),
                "remaining": remaining,
                "outfile": str(out_csv),
                "last_raw": str(raw_file),
                "time": time.time(),
            }
            ckpt_path.write_text(json.dumps(ckpt, ensure_ascii=False, indent=2), encoding="utf-8")

        except KeyboardInterrupt:
            logger.warning(f"[{law}][{label}] Остановлено пользователем")
            break
        except Exception as e:
            logger.warning(f"[{law}][{label}] Ошибка: {e}; sleep 3s и продолжу…")
            time.sleep(3)

    return out_csv

def main() -> None:
    logger = setup_logger()
    p = argparse.ArgumentParser("Синтез всего датасета (все законы × все метки) через GigaChat")
    p.add_argument("--from-df", type=str, help="Путь к исходному датасету (xlsx/csv), чтобы вытащить уникальные законы")
    p.add_argument("--laws", nargs="*", default=[], help="Список законов вручную (если не задано, возьмём из --from-df или дефолтные)")
    p.add_argument("--total", type=int, default=75, help="Сколько примеров на КАЖДУЮ метку (Да/Нет/Потенциальное)")
    p.add_argument("--batch", type=int, default=10, help="Размер батча (6–15 рекомендуется)")
    p.add_argument("--outdir", type=str, default="dataset_synth", help="Каталог для CSV/RAW/CKPT/merge")
    p.add_argument("--temp", type=float, default=0.1)
    p.add_argument("--max_tokens", type=int, default=1800)
    args = p.parse_args()

    # Определяем список законов
    if args.laws:
        laws = args.laws
    elif args.from_df:
        laws = laws_from_df(Path(args.from_df))
        if not laws:
            logger.warning("Не удалось извлечь законы из датасета — применяю дефолтный список.")
            laws = [
                'ФЗ № 38 "О рекламе"',
                'ФЗ № 152 "О персональных данных"',
                'ФЗ № 135 "О защите конкуренции"',
                'ФЗ № 63 "УК РФ"',
            ]
    else:
        laws = [
            'ФЗ № 38 "О рекламе"',
            'ФЗ № 152 "О персональных данных"',
            'ФЗ № 135 "О защите конкуренции"',
            'ФЗ № 63 "УК РФ"',
        ]

    out_dir = Path(args.outdir)
    out_dir.mkdir(parents=True, exist_ok=True)

    giga = GigaChatService()
    labels: list[Label] = ["Да", "Нет", "Потенциальное нарушение"]

    produced_files: list[Path] = []
    for law in laws:
        for label in labels:
            f = synth_one_label(
                giga=giga,
                law=law,
                label=label,
                total=args.total,
                batch=args.batch,
                out_dir=out_dir,
                temp=args.temp,
                max_tokens=args.max_tokens,
                logger=logger,
            )
            produced_files.append(f)

    # Склейка всего в один CSV с дедупом по «Текст»
    try:
        logger.info("Склеиваю все CSV → dataset_synth_all.csv")
        all_rows: list[dict[str, str]] = []
        for f in produced_files:
            with f.open("r", encoding="utf-8") as fh:
                reader = csv.DictReader(fh)
                for r in reader:
                    all_rows.append(r)

        seen: set[str] = set()
        uniq_rows: list[dict[str, str]] = []
        for r in all_rows:
            t = (r.get("Текст") or "").strip()
            if t and t not in seen:
                uniq_rows.append(r)
                seen.add(t)

        merged = out_dir / "dataset_synth_all.csv"
        with merged.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDNAMES)
            w.writeheader()
            w.writerows(uniq_rows)

        logger.info(f"Готово ✅ {merged.resolve()} ({len(uniq_rows)} строк)")
    except Exception as e:
        logger.warning(f"Склейка пропущена: {e}")

if __name__ == "__main__":
    main()

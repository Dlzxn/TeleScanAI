import pandas as pd

import io


class XLSXReportBuilder:
    """
    Сервис для построения XLSX отчетов с результатами анализа нарушений.
    
    Attributes:
        column_names: Список названий колонок отчета
    """
    
    def __init__(self) -> None:
        """Инициализирует билдер отчетов с predefined структурой колонок."""
        self.column_names = [
            'Текст',
            'Свой/чужой ресурс относительно рекламного текста',
            'Ресурс',
            'Есть нарушение (Да/Нет/Потенциальное нарушение)',
            'Закон',
            'Статья',
            'Название статьи',
            'Выдержка/описание',
            'Риск',
            'Рекомендации (план по устранению)'
        ]

    def build_report(self, analysis_rows: list) -> bytes:
        """
        Строит XLSX файл из переданных данных анализа.
        
        Args:
            analysis_rows: Список объектов XLSXAnalysisRow с данными для отчета
            
        Returns:
            Байтовое содержимое XLSX файла
            
        Raises:
            Exception: В случае ошибок при создании файла
        """
        data = []
        for row in analysis_rows:
            data.append({
                'Текст': row.text,
                'Свой/чужой ресурс относительно рекламного текста': row.resource_type,
                'Ресурс': row.resource,
                'Есть нарушение (Да/Нет/Потенциальное нарушение)': row.has_violation,
                'Закон': row.law_name,
                'Статья': row.article_number,
                'Название статьи': row.article_title,
                'Выдержка/описание': row.description,
                'Риск': row.risk,
                'Рекомендации (план по устранению)': row.recommendation
            })

        df = pd.DataFrame(data, columns=self.column_names)

        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Анализ нарушений', index=False)
            
            worksheet = writer.sheets['Анализ нарушений']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width

        output.seek(0)
        return output.getvalue()
from datetime import datetime, timezone


def is_valid_date(date: "Messages") -> datetime:
    try:
        datetime.strptime(date.text, '%Y-%M-%D').replace(tzinfo=timezone.utc)
    except ValueError:
        return False

    return True
from datetime import datetime
from korean_lunar_calendar import KoreanLunarCalendar


def compute_hour_ganji(dt: datetime) -> str:
    """
    Compute the Hour Ganji for a given timezone-aware datetime using KoreanLunarCalendar.
    Returns a two-char string (stem+branch), e.g., '경자'.
    """
    cal = KoreanLunarCalendar()
    cal.setSolarDate(dt.year, dt.month, dt.day)
    return cal.getHourGanzhi(dt.hour)

from datetime import date, timedelta, datetime
from korean_lunar_calendar import KoreanLunarCalendar
import json, sqlite3, os

OUT_SQLITE = "ten_thousand_year_calendar.db"

def make_entry(d: date):
    cal = KoreanLunarCalendar()
    cal.setSolarDate(d.year, d.month, d.day)
    try:
        solar_term = cal.getSolarTerm()  # may not exist depending on version
    except Exception:
        solar_term = ""

    return {
        "date_solar": d.isoformat(),
        "date_lunar": cal.LunarIsoFormat(),
        "is_leap": cal.isIntercalation,
        "solar_term": solar_term,
        "year_ganji": "",
        "month_ganji": "",
        "day_ganji": "",
    }

def build_calendar(start=1900, end=2100):
    conn = sqlite3.connect(OUT_SQLITE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS calendar (
            date_solar TEXT PRIMARY KEY,
            date_lunar TEXT,
            is_leap INTEGER,
            solar_term TEXT,
            year_ganji TEXT,
            month_ganji TEXT,
            day_ganji TEXT
        )
    """)
    d = date(start, 1, 1)
    end_d = date(end, 12, 31)
    batch = []
    while d <= end_d:
        entry = make_entry(d)
        batch.append((
            entry["date_solar"], entry["date_lunar"], int(entry["is_leap"]),
            entry["solar_term"], entry["year_ganji"],
            entry["month_ganji"], entry["day_ganji"]
        ))
        if len(batch) >= 500:
            cur.executemany("INSERT OR REPLACE INTO calendar VALUES (?,?,?,?,?,?,?)", batch)
            conn.commit()
            batch.clear()
        d += timedelta(days=1)
    if batch:
        cur.executemany("INSERT OR REPLACE INTO calendar VALUES (?,?,?,?,?,?,?)", batch)
        conn.commit()
    conn.close()
    print("✅ Calendar DB built:", OUT_SQLITE)

if __name__ == "__main__":
    build_calendar()

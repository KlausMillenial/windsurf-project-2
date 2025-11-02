import sqlite3
from datetime import datetime
from typing import Optional, Dict

DB_PATH = "backend/ten_thousand_year_calendar.db"


def get_ganji_for_date(dt: datetime) -> Optional[Dict[str, str]]:
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "SELECT year_ganji, month_ganji, day_ganji FROM calendar WHERE date_solar = ?",
            (dt.date().isoformat(),),
        )
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        return {"year": row[0], "month": row[1], "day": row[2]}
    except Exception:
        return None

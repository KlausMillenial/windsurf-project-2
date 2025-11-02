import swisseph as swe  # noqa: F401 (placeholder import for future precise calcs)
from datetime import datetime, timedelta
from korean_lunar_calendar import KoreanLunarCalendar

# --- UTILITY HELPERS ---

def get_lunar_info(date: datetime) -> str:
    cal = KoreanLunarCalendar()
    cal.setSolarDate(date.year, date.month, date.day)
    return cal.LunarIsoFormat()


def get_stem_branch(year: int) -> str:
    stems = ["갑", "을", "병", "정", "무", "기", "경", "신", "임", "계"]
    branches = ["자", "축", "인", "묘", "진", "사", "오", "미", "신", "유", "술", "해"]
    stem_idx = (year - 4) % 10
    branch_idx = (year - 4) % 12
    return stems[stem_idx] + branches[branch_idx]


# --- 10-year Daeyun (대운) ---

def generate_daeyun_chart(birth_year: int, gender: str = "U", start_age: int = 5, end_age: int = 95):
    daeyun = []
    stems = ["갑", "을", "병", "정", "무", "기", "경", "신", "임", "계"]
    branches = ["자", "축", "인", "묘", "진", "사", "오", "미", "신", "유", "술", "해"]

    for age in range(start_age, end_age + 1, 10):
        idx = (birth_year + age - 4) % 60
        stem = stems[idx % 10]
        branch = branches[idx % 12]
        daeyun.append({
            "age": age,
            "ganji": stem + branch,
            "stem": stem,
            "branch": branch,
        })
    return daeyun


# --- Yearly Seyun (세운) ---

def generate_seyun_chart(current_year: int, range_years: int = 10):
    seyun = []
    for i in range(-5, range_years + 1):
        year = current_year + i
        seyun.append({
            "year": year,
            "ganji": get_stem_branch(year)
        })
    return seyun


# --- Monthly Wolun (월운) ---

def generate_wolun_chart(year: int):
    wolun = []
    stems = ["갑", "을", "병", "정", "무", "기", "경", "신", "임", "계"]
    branches = ["자", "축", "인", "묘", "진", "사", "오", "미", "신", "유", "술", "해"]
    for m in range(1, 13):
        idx = ((year * 12 + m) - 4) % 60
        wolun.append({
            "month": m,
            "ganji": stems[idx % 10] + branches[idx % 12]
        })
    return wolun


# --- Daily Iljin (일진) ---

def generate_iljin_calendar(year: int, month: int):
    days = []
    start_date = datetime(year, month, 1)
    for i in range(31):
        date = start_date + timedelta(days=i)
        if date.month != month:
            break
        days.append({
            "date": date.strftime("%Y-%m-%d"),
            # Simplified daily ganji placeholder; to be refined with exact sexagenary cycle
            "ganji": get_stem_branch(date.year + date.month + date.day),
            "lunar": get_lunar_info(date),
        })
    return days

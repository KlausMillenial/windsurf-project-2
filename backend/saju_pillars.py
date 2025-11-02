from datetime import datetime
from korean_lunar_calendar import KoreanLunarCalendar
import math

def compute_four_pillars(dt: datetime):
    """
    Compute Four Pillars (Year, Month, Day, Hour) from a given datetime.
    Returns a dict with {year, month, day, hour} each having {stem, branch}.
    """

    cal = KoreanLunarCalendar()
    cal.setSolarDate(dt.year, dt.month, dt.day)

    # YEAR GANJI ✅
    year_ganji = cal.getYearGanji()  # ex: '갑자'

    # MONTH GANJI (approximation)
    # The library does not support it directly, so we derive it roughly
    lunar_month = cal.lunarMonth
    heavenly_stems = ['갑','을','병','정','무','기','경','신','임','계']
    earthly_branches = ['자','축','인','묘','진','사','오','미','신','유','술','해']
    year_index = heavenly_stems.index(year_ganji[0])
    month_stem = heavenly_stems[(year_index * 2 + lunar_month) % 10]
    month_branch = earthly_branches[(lunar_month + 1) % 12]

    # DAY GANJI (approximation from solar day)
    day_index = int(dt.strftime("%j")) % 60
    day_stem = heavenly_stems[day_index % 10]
    day_branch = earthly_branches[day_index % 12]

    # HOUR GANJI (based on local time)
    hour_branch_index = int(((dt.hour + 1) / 2) % 12)
    hour_branch = earthly_branches[hour_branch_index]
    hour_stem = heavenly_stems[(day_index * 2 + hour_branch_index) % 10]

    def split_ganji(ganji):
        if not ganji or len(ganji) < 2:
            return {"stem": "", "branch": ""}
        return {"stem": ganji[0], "branch": ganji[1]}

    return {
        "year": split_ganji(year_ganji),
        "month": {"stem": month_stem, "branch": month_branch},
        "day": {"stem": day_stem, "branch": day_branch},
        "hour": {"stem": hour_stem, "branch": hour_branch},
    }

# Example
if __name__ == "__main__":
    print(compute_four_pillars(datetime(1992, 9, 22, 19, 50)))

from datetime import datetime
from korean_lunar_calendar import KoreanLunarCalendar
import swisseph as swe

# ------------------------------
# Base Data
# ------------------------------

stems = ['갑', '을', '병', '정', '무', '기', '경', '신', '임', '계']
branches = ['자', '축', '인', '묘', '진', '사', '오', '미', '신', '유', '술', '해']

# Hidden stems for each branch
hidden_stems = {
    '자': ['계'],
    '축': ['기', '계', '신'],
    '인': ['갑', '병', '무'],
    '묘': ['을'],
    '진': ['무', '을', '계'],
    '사': ['병', '무', '경'],
    '오': ['정', '기'],
    '미': ['기', '정', '을'],
    '신': ['경', '임', '무'],
    '유': ['신'],
    '술': ['무', '신', '정'],
    '해': ['임', '갑']
}

# Element map
element_map = {
    '갑': 'Wood', '을': 'Wood',
    '병': 'Fire', '정': 'Fire',
    '무': 'Earth', '기': 'Earth',
    '경': 'Metal', '신': 'Metal',
    '임': 'Water', '계': 'Water'
}

# Ten Gods relation table (Day Master element → Other element)
ten_gods_relation = {
    'Wood': {
        'Wood': ['비견', '겁재'],
        'Fire': ['식신', '상관'],
        'Earth': ['편재', '정재'],
        'Metal': ['편관', '정관'],
        'Water': ['편인', '정인']
    },
    'Fire': {
        'Fire': ['비견', '겁재'],
        'Earth': ['식신', '상관'],
        'Metal': ['편재', '정재'],
        'Water': ['편관', '정관'],
        'Wood': ['편인', '정인']
    },
    'Earth': {
        'Earth': ['비견', '겁재'],
        'Metal': ['식신', '상관'],
        'Water': ['편재', '정재'],
        'Wood': ['편관', '정관'],
        'Fire': ['편인', '정인']
    },
    'Metal': {
        'Metal': ['비견', '겁재'],
        'Water': ['식신', '상관'],
        'Wood': ['편재', '정재'],
        'Fire': ['편관', '정관'],
        'Earth': ['편인', '정인']
    },
    'Water': {
        'Water': ['비견', '겁재'],
        'Wood': ['식신', '상관'],
        'Fire': ['편재', '정재'],
        'Earth': ['편관', '정관'],
        'Metal': ['편인', '정인']
    }
}

# ------------------------------
# Utility Functions
# ------------------------------

def get_sexagenary_index(year_offset: int) -> int:
    """Return index in 60-year cycle from base year (1984=갑자)."""
    base_year = 1984
    diff = (year_offset - base_year) % 60
    return diff


def get_year_pillar(year: int):
    """Return Heavenly Stem + Earthly Branch for given year."""
    idx = get_sexagenary_index(year)
    return stems[idx % 10], branches[idx % 12]


def get_day_pillar(year: int, month: int, day: int):
    """Calculate day pillar from Julian Day using Swiss Ephemeris.
    Uses 1900-01-01 as a known base reference in the 60-day cycle.
    """
    jd = swe.julday(year, month, day)
    base_jd = swe.julday(1900, 1, 1)
    diff = int(jd - base_jd)
    idx = diff % 60
    return stems[idx % 10], branches[idx % 12]


def get_hour_pillar(day_stem: str, hour: int):
    """Return hour pillar based on day stem + hour segment.
    Each earthly branch covers 2 hours; 23:00-00:59 is 子.
    """
    hour_branch_index = int(((hour + 1) % 24) / 2)  # 0–11
    hour_branch = branches[hour_branch_index]

    # Hour stem cycle starts from day stem groups:
    # 甲己: 甲子, 乙庚: 丙子, 丙辛: 戊子, 丁壬: 庚子, 戊癸: 壬子
    day_stem_index = stems.index(day_stem)
    hour_stem_start = (day_stem_index // 2 * 2) % 10
    hour_stem = stems[(hour_stem_start + hour_branch_index) % 10]
    return hour_stem, hour_branch


def get_month_pillar(year_stem: str, lunar_month: int):
    """Compute month pillar from year stem + lunar month (1..12).
    Lunar month 1 corresponds to 寅 branch.
    """
    base_map = {
        '갑': 2, '을': 4, '병': 6, '정': 8, '무': 0,
        '기': 2, '경': 4, '신': 6, '임': 8, '계': 0
    }
    start_index = base_map[year_stem]
    month_stem = stems[(start_index + lunar_month - 1) % 10]
    month_branch = branches[(lunar_month + 1) % 12]  # 1→寅(2)
    return month_stem, month_branch


def get_ten_god(day_stem: str, target_stem: str) -> str:
    """Return Ten God name relative to Day Master (simplified)."""
    dm_elem = element_map[day_stem]
    tgt_elem = element_map[target_stem]
    group = ten_gods_relation[dm_elem][tgt_elem]
    # Parity-based variant (Yin/Yang): even index ~ Yang, odd ~ Yin
    yin_yang = (stems.index(day_stem) % 2, stems.index(target_stem) % 2)
    return group[0] if yin_yang[0] == yin_yang[1] else group[1]


# ------------------------------
# Main Function
# ------------------------------

def generate_saju_chart(birth_date: str, birth_time: str, location: str = "Seoul"):
    """
    Generate full Four Pillars chart.
    :param birth_date: 'YYYY-MM-DD'
    :param birth_time: 'HH:MM'
    :param location: City name (unused placeholder)
    :return: dict with day_master and pillars
    """
    y, m, d = map(int, birth_date.split('-'))
    hh, mm = map(int, birth_time.split(':'))

    # Convert to Lunar for month pillar
    cal = KoreanLunarCalendar()
    cal.setSolarDate(y, m, d)
    lunar_month = cal.lunarMonth

    # Year pillar
    year_stem, year_branch = get_year_pillar(y)

    # Month pillar
    month_stem, month_branch = get_month_pillar(year_stem, lunar_month)

    # Day pillar
    day_stem, day_branch = get_day_pillar(y, m, d)

    # Hour pillar
    hour_stem, hour_branch = get_hour_pillar(day_stem, hh)

    pillars = {
        "year": {"stem": year_stem, "branch": year_branch},
        "month": {"stem": month_stem, "branch": month_branch},
        "day": {"stem": day_stem, "branch": day_branch},
        "hour": {"stem": hour_stem, "branch": hour_branch},
    }

    for key in pillars:
        b = pillars[key]["branch"]
        s = pillars[key]["stem"]
        pillars[key]["hidden_stems"] = hidden_stems.get(b, [])
        pillars[key]["ten_god"] = get_ten_god(day_stem, s)

    return {
        "system": "Saju",
        "day_master": day_stem,
        "pillars": pillars
    }


def calculate_element_balance_and_tengods(chart: dict) -> dict:
    """
    Compute weighted Five-Elements (목화토금수) distribution and grouped Ten-Gods (비겁/식상/재성/관성/인성)
    from a full Saju chart returned by generate_saju_chart().

    Weighting rules (simple, tunable):
    - Visible pillar stems: weight = 1.0 each (year, month, day, hour)
    - Hidden stems inside branches: weight = 0.5 each
    - Day Master emphasis: +0.5 extra to the Day stem's element
    - Ten-Gods grouping counts 1 per pillar TG; Day pillar +0.5 emphasis
    Returns percentages normalized to 100 for both groups.
    """
    if not chart or "pillars" not in chart:
        return {"elements": {}, "ten_gods": {}}

    element_map_local = {
        '갑': 'Wood', '을': 'Wood',
        '병': 'Fire', '정': 'Fire',
        '무': 'Earth', '기': 'Earth',
        '경': 'Metal', '신': 'Metal',
        '임': 'Water', '계': 'Water'
    }

    pillars = chart["pillars"]

    # --- Elements accumulation with weights ---
    elem_scores = {"Wood": 0.0, "Fire": 0.0, "Earth": 0.0, "Metal": 0.0, "Water": 0.0}

    # Visible stems (weight 1.0) and hidden (weight 0.5)
    for pk in ("year", "month", "day", "hour"):
        p = pillars.get(pk) or {}
        stem = p.get("stem")
        if stem:
            e = element_map_local.get(stem)
            if e:
                elem_scores[e] += 1.0
        for hs in p.get("hidden_stems", []) or []:
            e = element_map_local.get(hs)
            if e:
                elem_scores[e] += 0.5

    # Day master extra emphasis
    day_master = chart.get("day_master")
    if day_master:
        e = element_map_local.get(day_master)
        if e:
            elem_scores[e] += 0.5

    elem_total = sum(elem_scores.values()) or 1.0
    elem_percent = {k: round(v / elem_total * 100.0, 1) for k, v in elem_scores.items()}

    # --- Ten-Gods grouping ---
    tg_group_map = {
        "비견": "비겁", "겁재": "비겁",
        "식신": "식상", "상관": "식상",
        "편재": "재성", "정재": "재성",
        "편관": "관성", "정관": "관성",
        "편인": "인성", "정인": "인성",
    }

    tg_scores = {"비겁": 0.0, "식상": 0.0, "재성": 0.0, "관성": 0.0, "인성": 0.0}
    for pk in ("year", "month", "day", "hour"):
        p = pillars.get(pk) or {}
        tg = p.get("ten_god")
        if not tg:
            continue
        grp = tg_group_map.get(tg)
        if not grp:
            continue
        # Emphasize day pillar TG a bit more
        tg_scores[grp] += 1.5 if pk == "day" else 1.0

    tg_total = sum(tg_scores.values()) or 1.0
    tg_percent = {k: round(v / tg_total * 100.0, 1) for k, v in tg_scores.items()}

    return {
        "elements": elem_percent,
        "ten_gods": tg_percent,
    }


def interpret_element_balance(balance: dict) -> dict:
    """
    Takes element percentage dict and returns human-style interpretation in Korean.
    Example input: {"Wood": 0.0, "Fire": 0.0, "Earth": 36.4, "Metal": 54.5, "Water": 9.1}
    """
    if not balance:
        return {"dominant_element": None, "dominant_value": 0.0, "interpretation": ""}

    elements_ko = {
        "Wood": "목(木)",
        "Fire": "화(火)",
        "Earth": "토(土)",
        "Metal": "금(金)",
        "Water": "수(水)",
    }

    strengths = sorted(balance.items(), key=lambda x: x[1], reverse=True)
    top_el, top_val = strengths[0]

    strong = [elements_ko[k] for k, v in balance.items() if v >= 35]
    weak = [elements_ko[k] for k, v in balance.items() if v <= 10]

    if strong and weak:
        desc = f"{'·'.join(strong)}의 기운이 강하고 {'·'.join(weak)}의 기운이 부족한 사주입니다."
    elif strong:
        desc = f"{'·'.join(strong)}의 기운이 매우 강한 사주입니다."
    elif weak:
        desc = f"{'·'.join(weak)}의 기운이 부족한 사주입니다."
    else:
        desc = "전체적으로 오행의 균형이 잘 잡힌 사주입니다."

    nuance_map = {
        "Wood": "창의력과 성장의 에너지가 강해 진취적이고 자립적인 성향입니다.",
        "Fire": "열정적이고 표현력이 풍부하며 추진력이 강합니다.",
        "Earth": "안정과 책임을 중시하며 신중하고 현실적인 성향입니다.",
        "Metal": "논리적이고 결단력이 뛰어나며 원칙을 중시합니다.",
        "Water": "직관과 감성이 풍부하며 유연하고 지혜로운 성향입니다.",
    }

    nuance = nuance_map.get(top_el, "")
    return {
        "dominant_element": elements_ko.get(top_el, top_el),
        "dominant_value": round(float(top_val), 1),
        "interpretation": (desc + " " + nuance).strip(),
    }

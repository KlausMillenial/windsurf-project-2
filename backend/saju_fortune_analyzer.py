from datetime import datetime
from saju_fortune import (
    generate_daeyun_chart,
    generate_seyun_chart,
    generate_wolun_chart,
    generate_iljin_calendar,
)
from saju_fortune_interpret import interpret_ganji_effect

# Five Elements relationships
ELEMENT_RELATIONS = {
    "Wood": {"creates": "Fire", "controls": "Earth"},
    "Fire": {"creates": "Earth", "controls": "Metal"},
    "Earth": {"creates": "Metal", "controls": "Water"},
    "Metal": {"creates": "Water", "controls": "Wood"},
    "Water": {"creates": "Wood", "controls": "Fire"},
}

# Element for each stem/branch
GANJI_ELEMENTS = {
    # Stems
    "갑": "Wood", "을": "Wood",
    "병": "Fire", "정": "Fire",
    "무": "Earth", "기": "Earth",
    "경": "Metal", "신": "Metal",
    "임": "Water", "계": "Water",
    # Branches (simplified dominant element)
    "자": "Water", "축": "Earth", "인": "Wood", "묘": "Wood",
    "진": "Earth", "사": "Fire", "오": "Fire", "미": "Earth",
    "신": "Metal", "유": "Metal", "술": "Earth", "해": "Water",
}


def relation_from_day_master(day_master_element: str, target_element: str) -> str:
    """Derive relation label from Day Master perspective.
    Returns one of: 비겁/식상/재성/관성/인성/Neutral (English equivalents in frontend/backend i18n)
    """
    rels = ELEMENT_RELATIONS
    dm = day_master_element
    e = target_element
    if dm == e:
        return "비겁"
    if rels[dm]["creates"] == e:
        return "식상"
    if rels[e]["creates"] == dm:
        return "인성"
    if rels[dm]["controls"] == e:
        return "재성"
    if rels[e]["controls"] == dm:
        return "관성"
    return "Neutral"


essential_stem = lambda ganji: ganji[0] if ganji else "무"


def analyze_fortune_flow(day_master_element: str, lang: str = "ko") -> dict:
    """Compute Daeyun/Seyun/Wolun/Ilun and attach relation + meaning per period."""
    year = datetime.utcnow().year
    month = datetime.utcnow().month

    # For demo: assume mid-age baseline for Daeyun; later, compute exact start from birth
    daeyun = generate_daeyun_chart(year - 30, "U")
    seyun = generate_seyun_chart(year)
    wolun = generate_wolun_chart(year)
    ilun = generate_iljin_calendar(year, month)

    out = {"daeyun": [], "seyun": [], "wolun": [], "ilun": []}

    def decorate(item):
        ganji = item.get("ganji")
        stem = essential_stem(ganji)
        element = GANJI_ELEMENTS.get(stem, "Earth")
        relation = relation_from_day_master(day_master_element, element)
        meaning = interpret_ganji_effect(ganji, lang)
        item.update({"relation": relation, "meaning": meaning})
        return item

    for d in daeyun:
        out["daeyun"].append(decorate(d))
    for y in seyun:
        out["seyun"].append(decorate(y))
    for w in wolun:
        out["wolun"].append(decorate(w))
    for i in ilun:
        out["ilun"].append(decorate(i))

    return out

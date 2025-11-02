import math

# Population distribution across strength classes (percent of population)
STRENGTH_DISTRIBUTION = {
    "극약": 5,
    "태약": 15,
    "신약": 20,
    "중화신약": 10,
    "중화신강": 25,
    "신강": 15,
    "태강": 7,
    "극왕": 3,
}

STRENGTH_LABELS = list(STRENGTH_DISTRIBUTION.keys())

# Map Korean stems to Five Elements
STEM_TO_ELEMENT = {
    '갑': 'Wood', '을': 'Wood',
    '병': 'Fire', '정': 'Fire',
    '무': 'Earth', '기': 'Earth',
    '경': 'Metal', '신': 'Metal',
    '임': 'Water', '계': 'Water',
}

# Support/control relationship for each element
SUPPORT_MAP = {
    "Wood": {"same": "Wood", "support": "Water", "control": "Metal"},
    "Fire": {"same": "Fire", "support": "Wood", "control": "Water"},
    "Earth": {"same": "Earth", "support": "Fire", "control": "Wood"},
    "Metal": {"same": "Metal", "support": "Earth", "control": "Fire"},
    "Water": {"same": "Water", "support": "Metal", "control": "Earth"},
}


def calculate_day_master_strength(chart: dict, balance: dict) -> dict:
    """
    Estimate Day Master's strength using element balance.
    Inputs:
      - chart: output from generate_saju_chart (needs day_master)
      - balance: output from calculate_element_balance_and_tengods (needs 'elements' percentages)
    Returns:
      dict with score (0-100), category (Korean), percentile, and population distribution.
    """
    elements = (balance or {}).get("elements", {})
    # Determine Day Master element from chart's day_master stem
    day_master_stem = (chart or {}).get("day_master")
    day_master_el = STEM_TO_ELEMENT.get(day_master_stem)
    if not day_master_el:
        # Fallback: try direct element field if present
        day_master_el = (chart or {}).get("day_stem_element")

    support = SUPPORT_MAP.get(day_master_el)
    if not support:
        return {
            "day_master": day_master_el,
            "score": 50.0,
            "category": "중화신약",
            "percentile": 50.0,
            "distribution": STRENGTH_DISTRIBUTION,
        }

    same_el = float(elements.get(support["same"], 0))
    support_el = float(elements.get(support["support"], 0))
    control_el = float(elements.get(support["control"], 0))

    # Core heuristic: supportive minus controlling, with same-element weight
    raw_score = same_el + support_el - control_el

    # Normalize to 0..100; use dynamic scale based on observed magnitudes
    denom = max(20.0, max(elements.values()) * 2 if elements else 20.0)
    normalized = max(0.0, min(100.0, (raw_score / denom) * 100.0))

    # Classify by thresholds
    if normalized < 15:
        category = "극약"
    elif normalized < 30:
        category = "태약"
    elif normalized < 45:
        category = "신약"
    elif normalized < 55:
        category = "중화신약"
    elif normalized < 65:
        category = "중화신강"
    elif normalized < 80:
        category = "신강"
    elif normalized < 90:
        category = "태강"
    else:
        category = "극왕"

    # Percentile: percentage of population at or stronger than this category (smaller is rarer/stronger)
    idx = STRENGTH_LABELS.index(category)
    percentile = sum(STRENGTH_DISTRIBUTION[k] for k in STRENGTH_LABELS[idx:])

    return {
        "day_master": day_master_el,
        "score": round(normalized, 1),
        "category": category,
        "percentile": round(float(percentile), 2),
        "distribution": STRENGTH_DISTRIBUTION,
    }

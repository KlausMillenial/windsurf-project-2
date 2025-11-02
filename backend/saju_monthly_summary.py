from statistics import mean

# Relation-based keywords
RELATION_TRENDS = {
    "비겁": {"ko": "자기확장", "en": "self-growth"},
    "식상": {"ko": "표현과 창의력", "en": "creativity and expression"},
    "재성": {"ko": "재물과 행동력", "en": "wealth and initiative"},
    "관성": {"ko": "책임과 도전", "en": "responsibility and discipline"},
    "인성": {"ko": "학습과 보호", "en": "learning and support"},
    "Neutral": {"ko": "조화와 균형", "en": "balance and stability"},
}

# Language templates
SUMMARY_TEMPLATES = {
    "ko": {
        "excellent": "이번 달은 {main}의 기운이 강하게 작용하며, 매우 길한 흐름입니다. 새로운 시작과 성장이 기대됩니다.",
        "good": "{main}의 기운이 중심이 되어 안정적이고 발전적인 한 달입니다.",
        "average": "에너지가 비교적 균형 잡혀 있으며, 평온한 시기입니다.",
        "challenging": "{main}의 기운이 과하거나 약하여 조심이 필요한 달입니다. 인내와 조화가 중요합니다.",
    },
    "en": {
        "excellent": "A very favorable month with strong {main} energy. Growth and new beginnings are likely.",
        "good": "This month centers on {main}, bringing stable progress and productivity.",
        "average": "Balanced energy prevails — a calm and steady period.",
        "challenging": "Energy is unbalanced. {main} influences call for patience and reflection.",
    },
}


def generate_monthly_summary(data: list, lang: str = "en") -> dict:
    """
    data: list of entries with keys: relation (str), score (number)
    Returns: { avg_score, main_relation, summary }
    """
    if not data:
        return {"avg_score": 0.0, "main_relation": "Neutral", "summary": ""}

    avg = mean(d.get("score", 0) for d in data if isinstance(d.get("score", None), (int, float)))
    relations = [d.get("relation", "Neutral") for d in data]
    # main relation = mode
    if relations:
        main_rel = max(set(relations), key=relations.count)
    else:
        main_rel = "Neutral"

    main_kw = RELATION_TRENDS.get(main_rel, RELATION_TRENDS["Neutral"]).get(lang, "energy")
    templates = SUMMARY_TEMPLATES.get(lang, SUMMARY_TEMPLATES["en"])

    if avg >= 80:
        txt = templates["excellent"].format(main=main_kw)
    elif avg >= 70:
        txt = templates["good"].format(main=main_kw)
    elif avg >= 55:
        txt = templates["average"].format(main=main_kw)
    else:
        txt = templates["challenging"].format(main=main_kw)

    return {"avg_score": round(avg, 1), "main_relation": main_rel, "summary": txt}

# Multilingual (seeded) fortune effects per Ganji (stem-branch)

FORTUNE_EFFECTS = {
    "ko": {
        "병신": "지적·창의적 기운이 강해지며, 명예와 표현운이 상승하는 시기입니다.",
        "기유": "현실적 판단력이 돋보이고 재물과 인맥이 확장됩니다.",
        "정해": "감정과 통찰이 깊어지지만, 내면적 고민이 따릅니다.",
    },
    "en": {
        "병신": "Enhanced creativity and intellect — good for recognition and self-expression.",
        "기유": "A period of practical success, expanding wealth and networks.",
        "정해": "Deep introspection and emotional growth; balance logic with feeling.",
    },
}


def interpret_ganji_effect(ganji: str, lang: str = "ko") -> str:
    lang_set = FORTUNE_EFFECTS.get(lang) or FORTUNE_EFFECTS.get("en", {})
    return lang_set.get(ganji, "No specific interpretation available yet.")

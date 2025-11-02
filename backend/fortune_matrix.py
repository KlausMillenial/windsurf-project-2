import itertools
from saju_strength import STEM_TO_ELEMENT

# 10 stems, 12 branches → 60 Ganji
STEMS = ["갑", "을", "병", "정", "무", "기", "경", "신", "임", "계"]
BRANCHES = ["자", "축", "인", "묘", "진", "사", "오", "미", "신", "유", "술", "해"]
GANJI_60 = [s + b for s, b in itertools.product(STEMS, BRANCHES)][:60]

ELEMENTS = {
    "갑": "Wood", "을": "Wood",
    "병": "Fire", "정": "Fire",
    "무": "Earth", "기": "Earth",
    "경": "Metal", "신": "Metal",
    "임": "Water", "계": "Water",
    # Branch dominant elements (simplified)
    "자": "Water", "축": "Earth", "인": "Wood", "묘": "Wood",
    "진": "Earth", "사": "Fire", "오": "Fire", "미": "Earth",
    "신": "Metal", "유": "Metal", "술": "Earth", "해": "Water",
}

ELEMENT_REL = {
    "Wood": {"creates": "Fire", "controls": "Earth"},
    "Fire": {"creates": "Earth", "controls": "Metal"},
    "Earth": {"creates": "Metal", "controls": "Water"},
    "Metal": {"creates": "Water", "controls": "Wood"},
    "Water": {"creates": "Wood", "controls": "Fire"},
}


def relation_type(day_master: str, target: str) -> str:
    rel = ELEMENT_REL
    if target == day_master:
        return "비겁"
    elif rel[day_master]["creates"] == target:
        return "식상"
    elif rel[target]["creates"] == day_master:
        return "인성"
    elif rel[day_master]["controls"] == target:
        return "재성"
    elif rel[target]["controls"] == day_master:
        return "관성"
    return "Neutral"


RELATION_TEXTS = {
    "ko": {
        "비겁": "자기확장과 협력의 시기입니다.",
        "식상": "표현력과 창의성이 빛나는 시기입니다.",
        "재성": "재물과 실행운이 강해지는 시기입니다.",
        "관성": "책임과 압박이 따르지만 사회적 성취가 있습니다.",
        "인성": "보호와 학습의 기운이 강합니다.",
        "Neutral": "조화로운 시기입니다.",
    },
    "en": {
        "비겁": "A time of self-expansion and collaboration.",
        "식상": "Creativity and expression are highlighted.",
        "재성": "Wealth and action energies are strong.",
        "관성": "Responsibilities increase but lead to recognition.",
        "인성": "Support and learning energies surround you.",
        "Neutral": "A balanced, neutral period.",
    },
    "ja": {
        "비겁": "自己拡大と協力の時期です。",
        "식상": "創造力と表現力が高まります。",
        "재성": "財運と行動力が強まる時期です。",
        "관성": "責任と社会的評価が増します。",
        "인성": "支援と学びの運が高まります。",
        "Neutral": "安定した時期です。",
    },
    "zh": {
        "비겁": "自我扩展与合作的时期。",
        "식상": "创造与表达力增强。",
        "재성": "财富与行动力旺盛。",
        "관성": "责任加重，但有社会认可。",
        "인성": "学习与支持运增强。",
        "Neutral": "平衡稳定的时期。",
    },
    "fr": {
        "비겁": "Période d’expansion personnelle et de coopération.",
        "식상": "Créativité et expression mises en avant.",
        "재성": "Richesse et dynamisme accrus.",
        "관성": "Responsabilités mais aussi reconnaissance.",
        "인성": "Protection, apprentissage et équilibre intérieur.",
        "Neutral": "Période stable et équilibrée.",
    },
    "es": {
        "비겁": "Etapa de cooperación y crecimiento personal.",
        "식상": "Creatividad y expresión elevadas.",
        "재성": "Energías de riqueza y acción fuertes.",
        "관성": "Responsabilidades aumentan, pero traen reconocimiento.",
        "인성": "Apoyo y aprendizaje rodean tu vida.",
        "Neutral": "Periodo equilibrado y neutral.",
    },
    "ru": {
        "비겁": "Период саморасширения и сотрудничества.",
        "식상": "Рост творчества и самовыражения.",
        "재성": "Финансы и действия приносят успех.",
        "관성": "Ответственность возрастает, но даёт признание.",
        "인성": "Время учёбы и внутреннего роста.",
        "Neutral": "Стабильный, уравновешенный период.",
    },
    "vi": {
        "비겁": "Thời kỳ mở rộng bản thân và hợp tác.",
        "식상": "Sáng tạo và biểu đạt được tăng cường.",
        "재성": "Tài lộc và hành động mạnh mẽ.",
        "관성": "Trách nhiệm tăng nhưng mang lại danh tiếng.",
        "인성": "Học tập và sự hỗ trợ xung quanh bạn.",
        "Neutral": "Giai đoạn cân bằng và ổn định.",
    },
}


def get_ganji_interpretations(day_master: str, lang: str = "ko") -> dict:
    """Return {ganji: {element, relation, meaning}} for all 60 ganji based on Day Master element or stem.
    day_master can be an element name (Wood/Fire/Earth/Metal/Water) or a stem (갑..계).
    """
    dm = day_master
    if dm in STEM_TO_ELEMENT:
        dm = STEM_TO_ELEMENT[dm]
    # Fallback to English if unsupported language
    rel_texts = RELATION_TEXTS.get(lang, RELATION_TEXTS.get("en", {}))
    results = {}
    for ganji in GANJI_60:
        stem = ganji[0]
        elem = ELEMENTS[stem]
        rel = relation_type(dm, elem)
        text = rel_texts.get(rel, "")
        results[ganji] = {"element": elem, "relation": rel, "meaning": text}
    return results

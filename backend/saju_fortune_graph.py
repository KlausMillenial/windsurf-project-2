from fortune_matrix import ELEMENT_REL

# Luck scoring by relation type (relative to Day Master)
RELATION_SCORE = {
    "비겁": 65,   # self-expansion
    "식상": 80,   # creation, productivity
    "재성": 85,   # wealth, action
    "관성": 60,   # responsibility, pressure
    "인성": 75,   # learning, protection
    "Neutral": 70,
}


def get_relation(day_master: str, target: str) -> str:
    rel = ELEMENT_REL
    dm = day_master
    e = target
    if e == dm:
        return "비겁"
    if rel[dm]["creates"] == e:
        return "식상"
    if rel[e]["creates"] == dm:
        return "인성"
    if rel[dm]["controls"] == e:
        return "재성"
    if rel[e]["controls"] == dm:
        return "관성"
    return "Neutral"


def harmony_score(day_master: str, element: str):
    rel = get_relation(day_master, element)
    return RELATION_SCORE.get(rel, 70), rel

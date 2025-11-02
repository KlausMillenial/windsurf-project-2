import json
import itertools
from fortune_matrix import ELEMENTS, relation_type, RELATION_TEXTS


def build_full_table(day_master: str = "Fire", lang_list=None, out_path: str = "backend/data/ganji_interpretations_fire.json"):
    if lang_list is None:
        lang_list = ["ko", "en", "ja", "zh", "fr", "es", "ru", "vi"]

    stems = ["갑", "을", "병", "정", "무", "기", "경", "신", "임", "계"]
    branches = ["자", "축", "인", "묘", "진", "사", "오", "미", "신", "유", "술", "해"]

    ganji_60 = [s + b for s, b in itertools.product(stems, branches)][:60]
    data = {}

    for ganji in ganji_60:
        element = ELEMENTS[ganji[0]]
        rel = relation_type(day_master, element)
        translations = {}
        for lang in lang_list:
            txts = RELATION_TEXTS.get(lang, RELATION_TEXTS["en"])
            translations[lang] = txts.get(rel, "")
        data[ganji] = {"element": element, "relation": rel, "translations": translations}

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # Default: build for Fire day master
    build_full_table()
    print("✅ ganji_interpretations_fire.json created in backend/data/")

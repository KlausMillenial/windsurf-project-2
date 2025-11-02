"""
신살(神煞) & 길성(吉星) detector for Four Pillars.
Uses simplified standard combinations used in many Korean Saju systems.
"""

# i18n dictionary for UI/star names
from i18n_data import I18N

# Multilingual meanings for key stars
STAR_MEANINGS_MULTI = {
    "천의성": {
        "ko": "타인을 돕는 인연과 봉사의 기운. 따뜻하고 인덕이 많습니다.",
        "en": "Symbol of compassion and service; brings kindness and supportive relationships.",
        "ja": "他人を助ける慈愛と奉仕の星。温かく人徳に恵まれます。",
        "zh": "代表慈悲與助人的能量，象徵善良與貴人緣。",
        "fr": "Symbole de compassion et de service, apporte bienveillance et relations favorables.",
        "es": "Símbolo de compasión y servicio; otorga bondad y apoyo de los demás.",
        "ru": "Звезда сострадания и помощи другим, приносит доброту и покровителей.",
        "de": "Symbol für Mitgefühl und Dienst, bringt Freundlichkeit und unterstützende Beziehungen.",
        "vi": "Biểu tượng của lòng nhân ái và sự phục vụ, mang lại lòng tốt và quý nhân giúp đỡ.",
    },
    "천문성": {
        "ko": "지적이고 감수성이 예민하며 예술적 재능이 있습니다.",
        "en": "Highly intellectual and sensitive; indicates artistic and literary talent.",
        "ja": "知的で感受性が高く、芸術的な才能を持ちます。",
        "zh": "聰明敏感，具備藝術與文學天分。",
        "fr": "Intellectuel et sensible, doté d’un talent artistique et littéraire.",
        "es": "Intelectual y sensible, con talento artístico y literario.",
        "ru": "Интеллектуальная и чувствительная натура с художественными способностями.",
        "de": "Intellektuell und sensibel, mit künstlerischem Talent.",
        "vi": "Trí tuệ, nhạy cảm và có năng khiếu nghệ thuật.",
    },
    "괴강살": {
        "ko": "강한 추진력과 리더십. 권위적이거나 완고한 면이 생길 수 있습니다.",
        "en": "Powerful leadership and drive; may become authoritative or inflexible.",
        "ja": "強い指導力と推進力を持ちますが、権威的・頑固になる傾向も。",
        "zh": "領導力強，推進力大，但可能過於剛強或專斷。",
        "fr": "Forte autorité et leadership, mais tendance à la rigidité.",
        "es": "Gran liderazgo y empuje, aunque puede volverse autoritario o terco.",
        "ru": "Сильное лидерство и решительность, но возможна излишняя жесткость.",
        "de": "Starke Führungsqualitäten, kann jedoch autoritär oder stur wirken.",
        "vi": "Lãnh đạo mạnh mẽ, có thể trở nên cứng rắn hoặc độc đoán.",
    },
    "현침살": {
        "ko": "예리한 통찰력과 표현력. 감정기복이나 예민함이 동반될 수 있습니다.",
        "en": "Sharp insight and expression, though may bring emotional sensitivity.",
        "ja": "鋭い洞察力と表現力を持ちますが、感情の起伏が激しくなることも。",
        "zh": "洞察力強，表達出色，但情緒起伏較大。",
        "fr": "Grande lucidité et expression vive, mais sensibilité émotionnelle.",
        "es": "Perspicacia y expresión aguda, aunque puede traer sensibilidad emocional.",
        "ru": "Проницательность и выразительность, но возможна эмоциональная нестабильность.",
        "de": "Scharfer Verstand und Ausdruck, jedoch emotional empfindlich.",
        "vi": "Nhạy bén và diễn đạt tốt, nhưng dễ nhạy cảm về cảm xúc.",
    },
    "홍염살": {
        "ko": "매력, 예술성, 사랑운이 강합니다. 외모와 감정 표현이 풍부합니다.",
        "en": "Charm, beauty, and romance; enhances attraction and artistic sense.",
        "ja": "魅力的で芸術的、恋愛運に恵まれます。",
        "zh": "充滿魅力與藝術氣質，戀愛運旺盛。",
        "fr": "Charme, beauté et romantisme; accentue le pouvoir d’attraction.",
        "es": "Encanto, arte y romance; aumenta el atractivo personal.",
        "ru": "Очарование, художественность и сильная романтичность.",
        "de": "Charme, Kunst und Romantik, steigert die Anziehungskraft.",
        "vi": "Hấp dẫn, lãng mạn và có năng khiếu nghệ thuật.",
    },
    "도화살": {
        "ko": "인간관계와 연애운이 활발하며 대중적 인기를 얻기 쉽습니다.",
        "en": "Brings popularity and strong social or romantic energy.",
        "ja": "社交的で人気者になりやすく、恋愛運も活発です。",
        "zh": "人緣佳，社交與戀愛運旺盛。",
        "fr": "Favorise la popularité et les relations sociales ou amoureuses.",
        "es": "Aumenta la popularidad y las relaciones sociales y amorosas.",
        "ru": "Популярность и активная социальная жизнь, яркое обаяние.",
        "de": "Beliebt und sozial aktiv, stärkt Liebesglück.",
        "vi": "Được yêu mến, dễ nổi bật trong các mối quan hệ xã hội và tình cảm.",
    },
    "정록": {
        "ko": "사회적 성취, 명예, 안정된 직업운을 의미합니다.",
        "en": "Represents honor, success, and a stable career path.",
        "ja": "名誉と成功、安定した職業運を示します。",
        "zh": "象徵榮譽與事業成功，職運穩定。",
        "fr": "Indique l’honneur, la réussite et la stabilité professionnelle.",
        "es": "Simboliza honor, éxito y estabilidad profesional.",
        "ru": "Указывает на честь, успех и стабильную карьеру.",
        "de": "Steht für Ehre, Erfolg und berufliche Stabilität.",
        "vi": "Thành công, danh dự và sự nghiệp ổn định.",
    },
    "역마살": {
        "ko": "움직임과 변화의 기운. 이주, 여행, 직업 전환이 잦습니다.",
        "en": "Energy of movement and change; frequent travel or relocations.",
        "ja": "変化と移動の星。転職や引越しが多い傾向があります。",
        "zh": "代表變動與旅行的能量，常有搬遷與改變。",
        "fr": "Énergie de mouvement et de changement, voyages fréquents.",
        "es": "Energía de cambio y movimiento; frecuentes viajes o mudanzas.",
        "ru": "Энергия перемен, частые поездки и смены окружения.",
        "de": "Symbol für Bewegung und Wandel, häufiges Reisen oder Umzüge.",
        "vi": "Năng lượng di chuyển và thay đổi, hay đi lại hoặc chuyển nghề.",
    },
    "양인살": {
        "ko": "강단 있고 추진력이 강하지만 때로는 고집이 강할 수 있습니다.",
        "en": "Courageous and forceful, though sometimes stubborn or intense.",
        "ja": "勇敢で行動力がありますが、頑固な一面も。",
        "zh": "剛毅果斷，但偶有固執。",
        "fr": "Courageux et énergique, parfois obstiné.",
        "es": "Valiente y decidido, aunque puede ser terco.",
        "ru": "Храбрый и решительный, но может быть упрямым.",
        "de": "Mutig und energisch, kann jedoch stur sein.",
        "vi": "Quả cảm, mạnh mẽ nhưng đôi khi bướng bỉnh.",
    },
    "화개살": {
        "ko": "예술, 철학, 종교적 감수성이 뛰어나며 고독한 기질이 있습니다.",
        "en": "Spiritual, artistic, and introspective; enjoys solitude and creativity.",
        "ja": "芸術や哲学、宗教的感受性が強く、孤独を好みます。",
        "zh": "具藝術、哲理與宗教氣質，喜歡獨處。",
        "fr": "Artiste, spirituel et réfléchi; apprécie la solitude créative.",
        "es": "Artístico y filosófico, disfruta de la soledad y la espiritualidad.",
        "ru": "Духовная и творческая натура, склонна к уединению.",
        "de": "Künstlerisch und spirituell, liebt kreative Einsamkeit.",
        "vi": "Nhạy cảm về nghệ thuật và tâm linh, thích sự tĩnh lặng.",
    },
}

def summarize_star_meanings_multilang(star_table: dict, lang: str = "ko") -> dict:
    """
    Collate unique stars across pillars and return translated meanings.
    """
    seen = set()
    summaries = []
    i18n = I18N.get(lang, I18N.get("en", {}))
    stars_names = (i18n.get("stars") or {})
    for p in star_table.get("stars_table", []):
        for s in p.get("stars", []):
            if s == "×" or s in seen:
                continue
            seen.add(s)
            meaning = STAR_MEANINGS_MULTI.get(s, {}).get(lang, "No translation available.")
            translated_name = stars_names.get(s, s)
            summaries.append({"star": translated_name, "meaning": meaning})
    return {"language": lang, "star_summaries": summaries}

# Heavenly stem-based stars (천간 중심)
STEM_STARS = {
    '갑': ['괴강살'],
    '을': ['현침살'],
    '병': ['홍염살'],
    '정': ['홍염살'],
    '무': ['괴강살'],
    '기': [],
    '경': ['정록'],
    '신': ['현침살'],
    '임': ['천의성'],
    '계': ['천문성'],
}

# Earthly branch-based stars (지지 중심)
BRANCH_STARS = {
    '자': ['도화살', '역마살'],
    '축': ['화개살'],
    '인': ['천문성', '역마살'],
    '묘': ['홍염살'],
    '진': ['괴강살'],
    '사': ['도화살'],
    '오': ['정록', '홍염살'],
    '미': ['화개살'],
    '신': ['천의성', '현침살', '역마살'],
    '유': ['정록', '홍염살', '도화살'],
    '술': ['화개살', '천문성', '괴강살', '양인살'],
    '해': ['천의성', '현침살'],
}


def get_stars_for_pillar(stem: str, branch: str):
    """Return list of 길성(吉星)/신살(神煞) associated with a pillar."""
    stars = []
    stars.extend(STEM_STARS.get(stem, []))
    stars.extend(BRANCH_STARS.get(branch, []))
    # Unique, preserve order roughly
    seen = set()
    ordered = []
    for s in stars:
        if s not in seen:
            seen.add(s)
            ordered.append(s)
    return ordered or ["×"]


def generate_stars_table(chart: dict):
    """
    Build full 4-column star table from chart data
    (output format similar to Forceteller's table)
    chart expects structure from generate_saju_chart()
    """
    pillars = chart["pillars"]
    order = ["hour", "day", "month", "year"]
    order_ko = {"hour": "생시", "day": "생일", "month": "생월", "year": "생년"}

    table = []
    for key in order:
        p = pillars[key]
        stem, branch = p["stem"], p["branch"]
        star_list = get_stars_for_pillar(stem, branch)
        table.append({
            "pillar": order_ko[key],
            "stem": stem,
            "branch": branch,
            "stars": star_list,
        })

    return {"stars_table": table}

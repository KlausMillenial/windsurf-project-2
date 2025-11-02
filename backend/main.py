from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime
from saju_engine import (
    generate_saju_chart,
    calculate_element_balance_and_tengods,
    interpret_element_balance,
)
from saju_pillars import compute_four_pillars
from solar_time import get_local_solar_time
from saju_utils import correct_solar_time
from calendar_lookup import get_ganji_for_date
from hour_pillar import compute_hour_ganji
from saju_stars import generate_stars_table, summarize_star_meanings_multilang
from saju_strength import calculate_day_master_strength
from saju_strength_texts import STRENGTH_INTERPRETATIONS
from saju_strength_advice import STRENGTH_ADVICE
from saju_fortune import (
    generate_daeyun_chart,
    generate_seyun_chart,
    generate_wolun_chart,
    generate_iljin_calendar,
)
from saju_fortune_interpret import interpret_ganji_effect
from saju_fortune_analyzer import analyze_fortune_flow
from fortune_translations import FORTUNE_RELATIONS_MULTI
from saju_strength import STEM_TO_ELEMENT
from fortune_matrix import get_ganji_interpretations
from fortune_matrix import ELEMENTS as FM_ELEMENTS
from saju_fortune_graph import harmony_score
from saju_monthly_summary import generate_monthly_summary
import os
import json

app = FastAPI(title="Cosmic Compass Saju API")

# CORS (adjust for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BirthData(BaseModel):
    birth_date: str
    birth_time: str
    location: str | None = None


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/saju/")
def saju_chart(data: BirthData):
    chart = generate_saju_chart(data.birth_date, data.birth_time, data.location or "Seoul")
    return chart


@app.post("/saju/full/")
def saju_full_chart(data: BirthData, lang: str = "ko"):
    # Parse datetime from birth_date and birth_time
    try:
      dt = datetime.fromisoformat(f"{data.birth_date}T{data.birth_time}")
    except Exception:
      dt = datetime.now()  # fallback

    # Apply location-based solar time correction if location provided
    latitude = None
    longitude = None
    if data.location:
      try:
        # Prefer precise correction with coordinates
        solar_dt, lat, lon = correct_solar_time(data.birth_date, data.birth_time, data.location)
        dt = solar_dt
        latitude, longitude = lat, lon
      except Exception:
        try:
          # Fallback to simple local solar time if available
          dt = get_local_solar_time(dt, data.location)
        except Exception:
          pass

    # Prefer ultra-fast SQLite lookup for Y/M/D and compute hour from solar time
    def split_gj(gj: str):
        return {"stem": (gj[0] if gj else ""), "branch": (gj[1] if gj else "")}
    pillars_db = get_ganji_for_date(dt)
    if pillars_db:
        pillars = {
            "year": split_gj(pillars_db.get("year", "")),
            "month": split_gj(pillars_db.get("month", "")),
            "day": split_gj(pillars_db.get("day", "")),
            "hour": split_gj(compute_hour_ganji(dt)),
        }
    else:
        pillars = compute_four_pillars(dt)

    chart = generate_saju_chart(data.birth_date, data.birth_time, data.location or "Seoul")
    day_master = chart.get("day_master") if isinstance(chart, dict) else None

    # Return minimal structure as requested
    return {
        "chart": {
            "system": "Saju",
            "day_master": day_master,
            "pillars": pillars,
        },
        "pillars": pillars,
        "stars": {},
        "star_summaries": {},
        "strength_index": {},
    }


@app.get("/saju/full")
def saju_full_get(birth_date: str, birth_time: str, location: str = "Seoul"):
    """Return pillars computed from local solar time using location (GET variant)."""
    try:
        solar_dt, lat, lon = correct_solar_time(birth_date, birth_time, location)
    except Exception:
        # Fallback to naive datetime
        solar_dt = datetime.fromisoformat(f"{birth_date}T{birth_time}")
        lat, lon = None, None
    # Prefer DB lookup for Y/M/D and compute hour from solar time
    def split_gj(gj: str):
        return {"stem": (gj[0] if gj else ""), "branch": (gj[1] if gj else "")}
    pillars_db = get_ganji_for_date(solar_dt)
    if pillars_db:
        pillars = {
            "year": split_gj(pillars_db.get("year", "")),
            "month": split_gj(pillars_db.get("month", "")),
            "day": split_gj(pillars_db.get("day", "")),
            "hour": split_gj(compute_hour_ganji(solar_dt)),
        }
    else:
        pillars = compute_four_pillars(solar_dt)
    return {
        "birth": solar_dt.isoformat(),
        "latitude": lat,
        "longitude": lon,
        "pillars": pillars,
    }


@app.post("/saju/stars/")
def saju_stars(data: BirthData):
    chart = generate_saju_chart(data.birth_date, data.birth_time, data.location or "Seoul")
    stars = generate_stars_table(chart)
    return {"chart": chart, "stars": stars}


@app.post("/saju/fortune/")
def saju_fortune(data: BirthData, lang: str = "ko"):
    # Basic fortune flows. Future: use exact birth to compute start of Daeyun.
    try:
        birth_year = int(data.birth_date.split("-")[0]) if isinstance(data.birth_date, str) else datetime.fromisoformat(data.birth_date).year
    except Exception:
        birth_year = datetime.utcnow().year
    current_year = datetime.utcnow().year
    current_month = datetime.utcnow().month

    daeyun = generate_daeyun_chart(birth_year, gender="U")
    seyun = generate_seyun_chart(current_year)
    wolun = generate_wolun_chart(current_year)
    iljin = generate_iljin_calendar(current_year, current_month)

    # Add simple interpretations where available
    for d in daeyun:
        d["meaning"] = interpret_ganji_effect(d["ganji"], lang)
    for y in seyun:
        y["meaning"] = interpret_ganji_effect(y["ganji"], lang)

    return {
        "daeyun": daeyun,
        "seyun": seyun,
        "wolun": wolun,
        "iljin": iljin,
    }


@app.post("/saju/fortune/full/")
def saju_fortune_full(data: BirthData, lang: str = "ko"):
    # Use generated chart to derive Day Master element
    chart = generate_saju_chart(data.birth_date, data.birth_time, data.location or "Seoul")
    dm_stem = chart.get("day_master")
    day_master_element = STEM_TO_ELEMENT.get(dm_stem)
    if not day_master_element:
        # fallback Earth if unknown
        day_master_element = "Earth"

    flow = analyze_fortune_flow(day_master_element, lang)
    rel_map = FORTUNE_RELATIONS_MULTI.get(lang, FORTUNE_RELATIONS_MULTI.get("en", {}))

    # Attach localized relation_text
    for key in ("daeyun", "seyun", "wolun", "ilun"):
        for item in flow.get(key, []):
            ganji = item.get("ganji", "")
            # Prefer meanings from generated JSON if available
            base_rel = (item.get("relation") or "").split()[0]
            # Compute element from stem
            element = FM_ELEMENTS.get(ganji[:1])
            if element:
                score, rel = harmony_score(day_master_element, element)
                item["element"] = element
                item["relation"] = rel
                item["score"] = score
            # localized relation text
            item["relation_text"] = rel_map.get(item.get("relation") or base_rel, rel_map.get("Neutral", ""))
            # Try to override meaning from GANJI JSON cache
            global _GANJI_JSON_CACHE
            if _GANJI_JSON_CACHE is None:
                default_path = os.environ.get("GANJI_JSON_PATH", "backend/data/ganji_interpretations_fire.json")
                _GANJI_JSON_CACHE = _load_ganji_json(default_path)
            entry = _GANJI_JSON_CACHE.get(ganji, {})
            if entry:
                translations = entry.get("translations", {})
                new_meaning = translations.get(lang) or translations.get("en")
                if new_meaning:
                    item["meaning"] = new_meaning

    return flow


@app.get("/saju/ganji-table/")
def ganji_table(lang: str = "ko", day_master: str = "Fire"):
    """
    Return the 60-ganji matrix of element/relation/meaning for a given Day Master.
    day_master can be a stem (e.g. '신') or an element (Metal/Fire/...)
    """
    return get_ganji_interpretations(day_master, lang)


# -----------------------------
# Generated Ganji JSON lookup
# -----------------------------
_GANJI_JSON_CACHE = None

def _load_ganji_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


@app.get("/saju/ganji-meaning/")
def ganji_meaning(ganji: str, lang: str = "en"):
    """
    Serve a single ganji's localized interpretation from a prebuilt JSON file.
    Build it with backend/build_ganji_interpretations.py
    """
    global _GANJI_JSON_CACHE
    if _GANJI_JSON_CACHE is None:
        default_path = os.environ.get("GANJI_JSON_PATH", "backend/data/ganji_interpretations_fire.json")
        _GANJI_JSON_CACHE = _load_ganji_json(default_path)
    entry = _GANJI_JSON_CACHE.get(ganji, {})
    translations = entry.get("translations", {})
    return {
        "ganji": ganji,
        "element": entry.get("element"),
        "relation": entry.get("relation"),
        "meaning": translations.get(lang) or translations.get("en") or "",
    }


@app.get("/saju/fortune/monthly/")
def get_monthly_fortune(year: int = datetime.utcnow().year, day_master: str = "Fire", lang: str = "en"):
    wolun = generate_wolun_chart(year)
    global _GANJI_JSON_CACHE
    if _GANJI_JSON_CACHE is None:
        default_path = os.environ.get("GANJI_JSON_PATH", "backend/data/ganji_interpretations_fire.json")
        _GANJI_JSON_CACHE = _load_ganji_json(default_path)
    enriched = []
    for w in wolun:
        ganji = w.get("ganji")
        entry = _GANJI_JSON_CACHE.get(ganji, {})
        element = entry.get("element") or FM_ELEMENTS.get(ganji[:1])
        score, rel = harmony_score(day_master, element) if element else (70, "Neutral")
        translations = entry.get("translations", {})
        meaning = translations.get(lang) or translations.get("en") or ""
        enriched.append({
            "month": w.get("month"),
            "ganji": ganji,
            "element": element,
            "relation": rel,
            "score": score,
            "meaning": meaning,
        })
    summary = generate_monthly_summary(enriched, lang)
    return {"year": year, "lang": lang, "data": enriched, "summary": summary}


@app.get("/saju/fortune/daily/")
def get_daily_fortune(year: int = datetime.utcnow().year, month: int = datetime.utcnow().month, day_master: str = "Fire", lang: str = "en"):
    iljin = generate_iljin_calendar(year, month)
    global _GANJI_JSON_CACHE
    if _GANJI_JSON_CACHE is None:
        default_path = os.environ.get("GANJI_JSON_PATH", "backend/data/ganji_interpretations_fire.json")
        _GANJI_JSON_CACHE = _load_ganji_json(default_path)
    enriched = []
    for d in iljin:
        ganji = d.get("ganji")
        entry = _GANJI_JSON_CACHE.get(ganji, {})
        element = entry.get("element") or FM_ELEMENTS.get(ganji[:1])
        score, rel = harmony_score(day_master, element) if element else (70, "Neutral")
        translations = entry.get("translations", {})
        meaning = translations.get(lang) or translations.get("en") or ""
        enriched.append({
            "date": d.get("date"),
            "ganji": ganji,
            "element": element,
            "relation": rel,
            "score": score,
            "meaning": meaning,
        })
    return {"year": year, "month": month, "lang": lang, "data": enriched}


@app.get("/saju/fortune/full")
def fortune_full(day_master: str = "Fire", lang: str = "en"):
    """Return Daeyun/Seyun enriched with element, relation, score, and localized meanings, plus summary."""
    now = datetime.utcnow()
    birth_year = now.year - 30
    daeyun = generate_daeyun_chart(birth_year, "U")
    seyun = generate_seyun_chart(now.year)

    # ensure ganji json cache loaded
    global _GANJI_JSON_CACHE
    if _GANJI_JSON_CACHE is None:
        default_path = os.environ.get("GANJI_JSON_PATH", "backend/data/ganji_interpretations_fire.json")
        _GANJI_JSON_CACHE = _load_ganji_json(default_path)

    def enrich(chart):
        enriched = []
        for item in chart:
            ganji = item.get("ganji")
            stem = ganji[:1] if ganji else ""
            element = FM_ELEMENTS.get(stem)
            score, rel = harmony_score(day_master, element) if element else (70, "Neutral")
            entry = _GANJI_JSON_CACHE.get(ganji, {})
            translations = entry.get("translations", {})
            meaning = translations.get(lang) or translations.get("en") or item.get("meaning")
            enriched.append({ **item, "element": element, "relation": rel, "score": score, "meaning": meaning })
        return enriched

    daeyun_en = enrich(daeyun)
    seyun_en = enrich(seyun)

    # summary over daeyun
    scores = [d.get("score", 70) for d in daeyun_en]
    avg_score = round(sum(scores) / len(scores), 1) if scores else 70.0
    best = max(daeyun_en, key=lambda x: x.get("score", 0)) if daeyun_en else None
    worst = min(daeyun_en, key=lambda x: x.get("score", 100)) if daeyun_en else None

    if avg_score > 80:
        trend_text = { "en": "Your fortune trend is highly favorable. Expect strong harmony and creative success.",
                       "ko": "운의 흐름이 매우 좋습니다. 조화롭고 창조적인 시기입니다." }.get(lang, "Your fortune trend is highly favorable. Expect strong harmony and creative success.")
    elif avg_score < 65:
        trend_text = { "en": "This period emphasizes challenges and responsibility. Growth comes through discipline.",
                       "ko": "책임과 도전의 시기로, 꾸준함을 통해 성장합니다." }.get(lang, "This period emphasizes challenges and responsibility. Growth comes through discipline.")
    else:
        trend_text = { "en": "A balanced decade with steady development and self-growth.",
                       "ko": "균형 잡힌 흐름으로 꾸준한 발전이 기대됩니다." }.get(lang, "A balanced decade with steady development and self-growth.")

    return {
        "day_master": day_master,
        "lang": lang,
        "timestamp": now.isoformat(),
        "fortune_flow": { "daeyun": daeyun_en, "seyun": seyun_en },
        "summary": { "avg_score": avg_score, "best_period": best, "worst_period": worst, "trend_summary": trend_text }
    }

# Run with: uvicorn backend.main:app --reload

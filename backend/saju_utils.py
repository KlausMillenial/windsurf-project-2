from datetime import datetime, timedelta
from geopy.geocoders import Nominatim
import pytz


def correct_solar_time(birth_date: str, birth_time: str, location_name: str):
    """
    Convert civil birth time → local solar time (used for accurate Hour Pillar)
    Returns (solar_dt, lat, lon).
    """
    geolocator = Nominatim(user_agent="cosmic_compass")
    loc = geolocator.geocode(location_name)
    if not loc:
        raise ValueError(f"Location not found: {location_name}")

    longitude = float(loc.longitude)
    latitude = float(loc.latitude)

    # Determine timezone from country code
    country_code = (loc.raw.get("address") or {}).get("country_code")
    if not country_code:
        # Fallback: treat input as naive local time without tz information
        local_dt = datetime.fromisoformat(f"{birth_date}T{birth_time}")
    else:
        tz_name = pytz.country_timezones(country_code)[0]
        tz = pytz.timezone(tz_name)
        local_dt = datetime.fromisoformat(f"{birth_date}T{birth_time}")
        if local_dt.tzinfo is None:
            local_dt = tz.localize(local_dt)
        else:
            local_dt = local_dt.astimezone(tz)

    # Reference meridian for Korean/Chinese standard = 120°E; 1° = 4 minutes
    correction_minutes = (longitude - 120) * 4
    solar_dt = local_dt + timedelta(minutes=correction_minutes)

    return solar_dt, latitude, longitude

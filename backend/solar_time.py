from datetime import datetime, timedelta
from geopy.geocoders import Nominatim
import pytz

def get_local_solar_time(birth_datetime: datetime, location_name: str) -> datetime:
    """
    Convert civil birth datetime to local solar time using longitude correction.
    Reference: 120°E (Korean standard meridian). 1° longitude = 4 minutes.
    Returns timezone-aware datetime object.
    """
    geolocator = Nominatim(user_agent="cosmic-compass")
    loc = geolocator.geocode(location_name)
    if not loc:
        raise ValueError(f"Location not found: {location_name}")

    longitude = loc.longitude
    # Determine timezone from country code
    country_code = loc.raw.get("address", {}).get("country_code")
    if not country_code:
        raise ValueError(f"Could not determine country for location: {location_name}")

    # Pick the first timezone for the country (sufficient for most use cases)
    tz_name = pytz.country_timezones(country_code)[0]
    tz = pytz.timezone(tz_name)

    # Convert birth datetime to the location’s timezone
    if birth_datetime.tzinfo is None:
        birth_datetime = tz.localize(birth_datetime)
    else:
        birth_datetime = birth_datetime.astimezone(tz)

    # Longitude correction: 120°E as reference; 1° = 4 minutes
    correction = timedelta(minutes=(longitude - 120) * 4)
    solar_time = birth_datetime + correction
    return solar_time

# Example usage
if __name__ == "__main__":
    dt = datetime(1992, 9, 22, 19, 50)  # naive datetime
    solar = get_local_solar_time(dt, "Seoul")
    print("Solar time:", solar.isoformat())

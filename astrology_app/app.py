from flask import Flask, render_template, request, jsonify
from datetime import datetime
import pytz
from geopy.geocoders import Nominatim
import swisseph as swe
import json
import os

app = Flask(__name__)

# Initialize Swiss Ephemeris
swe.set_ephe_path(os.path.join(os.path.dirname(__file__), 'ephe'))

# Dictionary to store interpretations
with open('interpretations.json', 'r') as f:
    interpretations = json.load(f)

class AstrologyCalculator:
    def __init__(self, birth_date, birth_place, birth_time):
        self.birth_date = birth_date
        self.birth_place = birth_place
        self.birth_time = birth_time
        self.lat, self.lon = self._get_coordinates()
        self.utc_datetime = self._get_utc_datetime()

    def _get_coordinates(self):
        geolocator = Nominatim(user_agent="astrology_app")
        location = geolocator.geocode(self.birth_place)
        return location.latitude, location.longitude

    def _get_utc_datetime(self):
        local = pytz.timezone("UTC")  # We'll handle timezone conversion later
        naive = datetime.strptime(f"{self.birth_date} {self.birth_time}", "%Y-%m-%d %H:%M")
        local_dt = local.localize(naive, is_dst=None)
        return local_dt.astimezone(pytz.utc)

    def calculate_western(self):
        # Calculate Western astrology chart
        jd = swe.julday(self.utc_datetime.year, self.utc_datetime.month, self.utc_datetime.day, 
                        self.utc_datetime.hour + self.utc_datetime.minute/60.0)
        
        # Get sun sign
        sun = swe.calc_ut(jd, swe.SUN)[0][0]
        sun_sign = (int(sun / 30) % 12) + 1
        
        # Get moon sign
        moon = swe.calc_ut(jd, swe.MOON)[0][0]
        moon_sign = (int(moon / 30) % 12) + 1
        
        # Get ascendant
        cusps, ascmc = swe.houses(jd, self.lat, self.lon)
        asc_sign = (int(ascmc[0] / 30) % 12) + 1
        
        return {
            'sun_sign': interpretations['western']['signs'][sun_sign-1],
            'moon_sign': interpretations['western']['signs'][moon_sign-1],
            'ascendant': interpretations['western']['signs'][asc_sign-1],
            'interpretation': interpretations['western']['interpretations'][sun_sign-1]
        }

    def calculate_saju(self):
        # Saju (Four Pillars) calculation
        year = self.utc_datetime.year
        month = self.utc_datetime.month
        day = self.utc_datetime.day
        hour = self.utc_datetime.hour
        
        # Simplified Saju calculation (in a real app, this would be more complex)
        heavenly_stems = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
        earthly_branches = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']
        
        # Year Pillar
        year_stem = (year - 4) % 10
        year_branch = (year - 4) % 12
        
        # Month Pillar (simplified)
        month_stem = (year_stem + 1) * 2 + month - 1
        month_branch = (month + 1) % 12
        
        # Day Pillar (simplified)
        day_stem = (year + month + day) % 10
        day_branch = (day + 7) % 12
        
        # Hour Pillar (simplified)
        hour_stem = (day_stem + (hour // 2)) % 10
        hour_branch = (hour // 2) % 12
        
        return {
            'year_pillar': f"{heavenly_stems[year_stem]}{earthly_branches[year_branch]}",
            'month_pillar': f"{heavenly_stems[month_stem]}{earthly_branches[month_branch]}",
            'day_pillar': f"{heavenly_stems[day_stem]}{earthly_branches[day_branch]}",
            'hour_pillar': f"{heavenly_stems[hour_stem]}{earthly_branches[hour_branch]}",
            'interpretation': interpretations['saju']['interpretations'][year_stem % 5]
        }

    def calculate_ziwei(self):
        # Simplified Zi Wei Dou Shu calculation
        # In a real app, this would be much more complex
        year = self.utc_datetime.year
        month = self.utc_datetime.month
        day = self.utc_datetime.day
        hour = self.utc_datetime.hour
        
        # Simplified palace calculation
        palaces = ['命宮', '父母', '福德', '田宅', '官祿', '僕役', '遷移', '疾厄', 
                  '財帛', '子女', '夫妻', '兄弟']
        
        # Simplified star positions (in reality, this is much more complex)
        main_star = (year + month + day) % 12
        lucky_star = (year + month + day + hour) % 12
        
        return {
            'main_palace': palaces[main_star],
            'lucky_star': f"天機星 in {palaces[lucky_star]}",
            'interpretation': interpretations['ziwei']['interpretations'][main_star % 3]
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    try:
        data = request.get_json()
        birth_date = data['birth_date']
        birth_place = data['birth_place']
        birth_time = data['birth_time']
        
        calculator = AstrologyCalculator(birth_date, birth_place, birth_time)
        
        return jsonify({
            'western': calculator.calculate_western(),
            'saju': calculator.calculate_saju(),
            'ziwei': calculator.calculate_ziwei()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True)
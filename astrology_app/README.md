# Cosmic Insights - Multi-System Astrology App

A comprehensive astrology application that provides insights from three different astrological systems: Western Astrology, Saju (Four Pillars of Destiny), and Zi Wei Dou Shu (Purple Star Astrology).

## Features

- **Western Astrology**: Get your Sun sign, Moon sign, and Ascendant with detailed interpretations.
- **Saju (Four Pillars)**: Discover your Four Pillars of Destiny (Year, Month, Day, Hour) with meanings.
- **Zi Wei Dou Shu**: Explore your Purple Star Astrology chart with main palace and lucky star positions.
- **Responsive Design**: Works on desktop, tablet, and mobile devices.
- **Beautiful UI**: Modern, clean interface with smooth animations.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/cosmic-insights.git
   cd cosmic-insights
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use `venv\Scripts\activate`
   ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Download the Swiss Ephemeris files:
   - Create a directory named `ephe` in the project root
   - Download the required ephemeris files from [Astrodienst](https://www.astro.com/ftp/swisseph/ephe/) and place them in the `ephe` directory
   - Minimum required files: `seas_18.se1`, `semo_18.se1`, `sepl_18.se1`

## Running the Application

1. Start the Flask development server:
   ```bash
   python app.py
   ```

2. Open your web browser and navigate to:
   ```
   http://127.0.0.1:5000/
   ```

## Usage

1. Enter your birth date, time, and place in the form.
2. Click "Calculate My Chart" to see your astrological profile.
3. View your results across all three astrological systems.
4. Click "Start Over" to enter new information.

## Project Structure

```
cosmic-insights/
├── app.py                # Main Flask application
├── requirements.txt      # Python dependencies
├── interpretations.json  # Astrological interpretations
├── static/               # Static files (CSS, JS, images)
│   ├── css/
│   │   └── style.css    # Custom styles
│   └── js/
│       └── script.js    # Client-side JavaScript
├── templates/
│   └── index.html       # Main HTML template
└── ephe/                # Swiss Ephemeris files (to be added)
```

## Technologies Used

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Bootstrap 5
- **Astrology Calculations**:
  - Swiss Ephemeris (for Western Astrology)
  - Custom implementations for Saju and Zi Wei Dou Shu

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

This application is for entertainment purposes only. The astrological interpretations provided are not intended to be taken as professional advice.

import logging
import os
from datetime import datetime
from urllib.parse import quote

import requests
from flask import Flask, jsonify, redirect, render_template, request, url_for

from led_numbers import append_units, render_number

app = Flask(__name__)


def degrees_to_compass(degrees):
    """Convert wind direction in degrees to 16-point compass direction."""
    if degrees is None:
        return "N/A"

    # 16-point compass directions
    directions = [
        "N", "NNE", "NE", "ENE",
        "E", "ESE", "SE", "SSE",
        "S", "SSW", "SW", "WSW",
        "W", "WNW", "NW", "NNW"
    ]

    # Each direction covers 22.5 degrees (360/16)
    # Add 11.25 to shift the ranges so North is centered at 0
    index = int((degrees + 11.25) / 22.5) % 16
    return directions[index]


def format_hour(time_string):
    """Format ISO datetime string to friendly hour format like '3pm', '4pm'."""
    if not time_string:
        return ""

    # Parse the ISO datetime string
    dt = datetime.fromisoformat(time_string.replace('Z', '+00:00'))

    # Format as 12-hour time with am/pm
    hour = dt.hour
    if hour == 0:
        return "12am"
    elif hour < 12:
        return f"{hour}am"
    elif hour == 12:
        return "12pm"
    else:
        return f"{hour - 12}pm"


def format_date(date_string):
    """Format date string to friendly format like 'Thursday, Feb 12'."""
    if not date_string:
        return ""

    # Parse the date string (format: YYYY-MM-DD)
    dt = datetime.fromisoformat(date_string)

    # Format as "Thursday, Feb 12"
    return dt.strftime("%A, %b %d")


# Register LED number filters for Jinja2 templates
app.jinja_env.filters["render_number"] = render_number
app.jinja_env.filters["append_units"] = append_units
app.jinja_env.filters["degrees_to_compass"] = degrees_to_compass
app.jinja_env.filters["format_hour"] = format_hour
app.jinja_env.filters["format_date"] = format_date

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# WMO Weather interpretation codes (WW)
# Source: https://open-meteo.com/en/docs#weather_variable_documentation
WMO_WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Drizzle: Light intensity",
    53: "Drizzle: Moderate intensity",
    55: "Drizzle: Dense intensity",
    56: "Freezing Drizzle: Light intensity",
    57: "Freezing Drizzle: Dense intensity",
    61: "Rain: Slight intensity",
    63: "Rain: Moderate intensity",
    65: "Rain: Heavy intensity",
    66: "Freezing Rain: Light intensity",
    67: "Freezing Rain: Heavy intensity",
    71: "Snow fall: Slight intensity",
    73: "Snow fall: Moderate intensity",
    75: "Snow fall: Heavy intensity",
    77: "Snow grains",
    80: "Rain showers: Slight",
    81: "Rain showers: Moderate",
    82: "Rain showers: Violent",
    85: "Snow showers: Slight",
    86: "Snow showers: Heavy",
    95: "Thunderstorm: Slight or moderate",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def fetch_weather_data(latitude, longitude):
    """Fetch current weather and forecast from Open Meteo API."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,weather_code,wind_speed_10m,wind_direction_10m,is_day",
        "hourly": "temperature_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,wind_speed_10m,wind_direction_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,apparent_temperature_max,apparent_temperature_min,precipitation_probability_max,precipitation_sum,uv_index_max,sunrise,sunset,wind_speed_10m_max",
        "timezone": "auto",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "forecast_days": 7,
        "forecast_hours": 12,
    }
    response = requests.get(url, params=params, timeout=10)
    logger.info(f"Weather data: {response.json()}")
    response.raise_for_status()
    return response.json()


def fetch_location_data(latitude, longitude):
    """Fetch location information from LocationIQ API."""
    api_key = os.environ.get("LOCATIONIQ_API_KEY")
    if not api_key:
        logger.warning("LOCATIONIQ_API_KEY not set, skipping location lookup")
        return None

    url = "https://us1.locationiq.com/v1/reverse"
    params = {"key": api_key, "lat": latitude, "lon": longitude, "format": "json"}
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        logger.info(f"Location data: {data}")

        # Extract city, region/state, and country from the response
        address = data.get("address", {})
        location_data = {
            "city": address.get("city")
            or address.get("town")
            or address.get("village")
            or address.get("hamlet"),
            "region": address.get("state"),
            "country": address.get("country"),
        }
        return location_data
    except requests.RequestException as e:
        logger.error(f"Failed to fetch location data: {str(e)}", exc_info=True)
        return None


@app.route("/")
def index():
    """Root route that requests user location."""
    return render_template("index.html")


@app.route("/weather")
def weather():
    """Display weather data for given coordinates."""
    latitude = request.args.get("lat")
    longitude = request.args.get("lon")
    raw = request.args.get("raw")

    if not latitude or not longitude:
        return redirect(url_for("no_location"))

    try:
        latitude = float(latitude)
        longitude = float(longitude)
        weather_data = fetch_weather_data(latitude, longitude)
        location_data = fetch_location_data(latitude, longitude)

        # Add human-readable weather description to the current weather data
        weather_data["current"]["weather_description"] = WMO_WEATHER_CODES.get(
            weather_data["current"]["weather_code"], "Unknown"
        )

        # Add weather descriptions to hourly forecast
        weather_data["hourly"]["weather_description"] = [
            WMO_WEATHER_CODES.get(code, "Unknown")
            for code in weather_data["hourly"]["weather_code"]
        ]

        # Add weather descriptions to daily forecast
        weather_data["daily"]["weather_description"] = [
            WMO_WEATHER_CODES.get(code, "Unknown")
            for code in weather_data["daily"]["weather_code"]
        ]
        if raw:
            return jsonify({"weather": weather_data, "location": location_data})
        else:
            return render_template(
                "weather.html", weather=weather_data, location=location_data
            )
    except ValueError as e:
        error_msg = f"Invalid coordinates: {str(e)}"
        logger.error(f"ValueError in weather route - {error_msg}", exc_info=True)
        return redirect(url_for("error", message=quote(error_msg)))
    except requests.RequestException as e:
        error_msg = f"Failed to fetch weather data: {str(e)}"
        logger.error(f"RequestException in weather route - {error_msg}", exc_info=True)
        return redirect(url_for("error", message=quote(error_msg)))
    except KeyError as e:
        error_msg = f"Unexpected API response format: missing {str(e)}"
        logger.error(f"KeyError in weather route - {error_msg}", exc_info=True)
        return redirect(url_for("error", message=quote(error_msg)))
    except Exception as e:
        error_msg = f"An unexpected error occurred: {str(e)}"
        logger.error(
            f"Unexpected exception in weather route - {error_msg}", exc_info=True
        )
        return redirect(url_for("error", message=quote(error_msg)))


@app.route("/no-location")
def no_location():
    """Display page when location access is denied."""
    return render_template("no_location.html")


@app.route("/error")
def error():
    """Display error page when API call fails."""
    error_message = request.args.get("message", "An unknown error occurred.")
    return render_template("error.html", error_message=error_message)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

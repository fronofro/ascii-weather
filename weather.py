#!/usr/bin/env python3
"""
ASCII Weather Display
A terminal weather app with ASCII art visualization
"""

import argparse
import json
import urllib.request
import urllib.parse
from datetime import datetime

# Weather condition codes mapped to ASCII art
# Based on WMO Weather interpretation codes
WEATHER_ART = {
    "clear": r"""
       \   /
        .-.
     ― (   ) ―
        `-'
       /   \
    """,
    "partly_cloudy": r"""
       \  /
     _ /"".-.
       \_(   ).
       /(___(__)
    """,
    "cloudy": r"""

        .--.
     .-(    ).
    (___.__)__)

    """,
    "fog": r"""

     _ - _ - _
      _ - _ -
     _ - _ - _

    """,
    "drizzle": r"""
        .--.
     .-(    ).
    (___.__)__)
      ' ' ' '
     ' ' ' '
    """,
    "rain": r"""
        .--.
     .-(    ).
    (___.__)__)
     ‚'‚'‚'‚'
     ‚'‚'‚'‚'
    """,
    "heavy_rain": r"""
        .--.
     .-(    ).
    (___.__)__)
    ‚'‚'‚'‚'‚'‚'
    ‚'‚'‚'‚'‚'‚'
    """,
    "snow": r"""
        .--.
     .-(    ).
    (___.__)__)
      * * * *
     * * * *
    """,
    "heavy_snow": r"""
        .--.
     .-(    ).
    (___.__)__)
     * * * * *
    * * * * * *
    """,
    "thunderstorm": r"""
        .--.
     .-(    ).
    (___.__)__)
      ⚡'⚡'⚡
     ‚'‚'‚'‚'
    """,
    "unknown": r"""

        ??
       ????
        ??

    """,
}

# WMO Weather interpretation codes to our categories
WMO_CODES = {
    0: ("clear", "Clear sky"),
    1: ("clear", "Mainly clear"),
    2: ("partly_cloudy", "Partly cloudy"),
    3: ("cloudy", "Overcast"),
    45: ("fog", "Fog"),
    48: ("fog", "Depositing rime fog"),
    51: ("drizzle", "Light drizzle"),
    53: ("drizzle", "Moderate drizzle"),
    55: ("drizzle", "Dense drizzle"),
    56: ("drizzle", "Light freezing drizzle"),
    57: ("drizzle", "Dense freezing drizzle"),
    61: ("rain", "Slight rain"),
    63: ("rain", "Moderate rain"),
    65: ("heavy_rain", "Heavy rain"),
    66: ("rain", "Light freezing rain"),
    67: ("heavy_rain", "Heavy freezing rain"),
    71: ("snow", "Slight snow"),
    73: ("snow", "Moderate snow"),
    75: ("heavy_snow", "Heavy snow"),
    77: ("snow", "Snow grains"),
    80: ("rain", "Slight rain showers"),
    81: ("rain", "Moderate rain showers"),
    82: ("heavy_rain", "Violent rain showers"),
    85: ("snow", "Slight snow showers"),
    86: ("heavy_snow", "Heavy snow showers"),
    95: ("thunderstorm", "Thunderstorm"),
    96: ("thunderstorm", "Thunderstorm with slight hail"),
    99: ("thunderstorm", "Thunderstorm with heavy hail"),
}


def get_location_coords(location: str) -> tuple[float, float, str]:
    """Get coordinates for a location using Open-Meteo Geocoding API."""
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={urllib.parse.quote(location)}&count=1"

    with urllib.request.urlopen(url, timeout=10) as response:
        data = json.loads(response.read().decode())

    if "results" not in data or len(data["results"]) == 0:
        raise ValueError(f"Location '{location}' not found")

    result = data["results"][0]
    name = f"{result['name']}, {result.get('admin1', '')}, {result.get('country', '')}"
    return result["latitude"], result["longitude"], name


def get_weather(lat: float, lon: float) -> dict:
    """Fetch weather data from Open-Meteo API."""
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "timezone": "auto",
        "forecast_days": 3,
    }

    query = urllib.parse.urlencode(params)
    url = f"https://api.open-meteo.com/v1/forecast?{query}"

    with urllib.request.urlopen(url, timeout=10) as response:
        return json.loads(response.read().decode())


def get_weather_info(code: int) -> tuple[str, str]:
    """Get weather art key and description from WMO code."""
    return WMO_CODES.get(code, ("unknown", "Unknown"))


def draw_box(content_lines: list[str], title: str = "", width: int = 50) -> str:
    """Draw a terminal box around content using box-drawing characters."""
    # Box drawing characters
    TL, TR, BL, BR = "╔", "╗", "╚", "╝"
    H, V = "═", "║"

    # Ensure minimum width
    max_content = max(len(line) for line in content_lines) if content_lines else 0
    width = max(width, max_content + 4, len(title) + 4)

    lines = []

    # Top border with title
    if title:
        title_padded = f" {title} "
        left_pad = (width - 2 - len(title_padded)) // 2
        right_pad = width - 2 - len(title_padded) - left_pad
        lines.append(TL + H * left_pad + title_padded + H * right_pad + TR)
    else:
        lines.append(TL + H * (width - 2) + TR)

    # Content
    for line in content_lines:
        padding = width - 4 - len(line)
        lines.append(f"{V} {line}{' ' * padding} {V}")

    # Bottom border
    lines.append(BL + H * (width - 2) + BR)

    return "\n".join(lines)


def format_weather_display(weather_data: dict, location_name: str) -> str:
    """Format weather data into a nice terminal display."""
    current = weather_data["current"]
    daily = weather_data["daily"]

    # Get current weather info
    weather_code = current["weather_code"]
    art_key, description = get_weather_info(weather_code)
    art = WEATHER_ART.get(art_key, WEATHER_ART["unknown"])

    # Current conditions
    temp = current["temperature_2m"]
    humidity = current["relative_humidity_2m"]
    wind = current["wind_speed_10m"]

    # Build the display
    output_lines = []

    # ASCII art (centered)
    art_lines = [line for line in art.strip().split("\n")]

    # Current weather section
    current_content = []
    current_content.append("")
    for art_line in art_lines:
        current_content.append(f"    {art_line}")
    current_content.append("")
    current_content.append(f"  {description}")
    current_content.append("")
    current_content.append(f"  Temperature:  {temp:.1f}°F")
    current_content.append(f"  Humidity:     {humidity}%")
    current_content.append(f"  Wind Speed:   {wind:.1f} mph")
    current_content.append("")

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    title = f"{location_name} - {now}"

    output_lines.append(draw_box(current_content, title, width=52))
    output_lines.append("")

    # Forecast section
    forecast_content = []
    forecast_content.append("")

    for i in range(min(3, len(daily["time"]))):
        date = daily["time"][i]
        code = daily["weather_code"][i]
        high = daily["temperature_2m_max"][i]
        low = daily["temperature_2m_min"][i]
        _, desc = get_weather_info(code)

        # Format date nicely
        dt = datetime.strptime(date, "%Y-%m-%d")
        if i == 0:
            day_name = "Today"
        elif i == 1:
            day_name = "Tomorrow"
        else:
            day_name = dt.strftime("%A")

        forecast_content.append(f"  {day_name:12} {desc:20} {low:.0f}°F - {high:.0f}°F")

    forecast_content.append("")

    output_lines.append(draw_box(forecast_content, "3-Day Forecast", width=52))

    return "\n".join(output_lines)


def main():
    parser = argparse.ArgumentParser(
        description="Display weather with ASCII art in your terminal"
    )
    parser.add_argument(
        "location",
        nargs="?",
        default="Seattle",
        help="Location to get weather for (default: Seattle)",
    )
    parser.add_argument(
        "--celsius", "-c",
        action="store_true",
        help="Display temperature in Celsius",
    )

    args = parser.parse_args()

    try:
        print(f"\nFetching weather for {args.location}...\n")

        # Get coordinates
        lat, lon, name = get_location_coords(args.location)

        # Get weather
        weather = get_weather(lat, lon)

        # If celsius requested, modify the API call
        if args.celsius:
            params = {
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min",
                "temperature_unit": "celsius",
                "wind_speed_unit": "kmh",
                "timezone": "auto",
                "forecast_days": 3,
            }
            query = urllib.parse.urlencode(params)
            url = f"https://api.open-meteo.com/v1/forecast?{query}"
            with urllib.request.urlopen(url, timeout=10) as response:
                weather = json.loads(response.read().decode())

        # Display
        display = format_weather_display(weather, name)

        # Adjust units in display if celsius
        if args.celsius:
            display = display.replace("°F", "°C").replace("mph", "km/h")

        print(display)
        print()

    except urllib.error.URLError as e:
        print(f"Error: Could not connect to weather service: {e}")
        return 1
    except ValueError as e:
        print(f"Error: {e}")
        return 1
    except Exception as e:
        print(f"Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())

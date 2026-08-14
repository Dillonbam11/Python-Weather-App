
# ============================================================
# Weather App
# Copyright © 2026 Dillon Boam
# Made by Dillon Boam
# GitHub: DillonBoam11
# All rights reserved.
# ============================================================


APP_AUTHOR = "Dillon Boam"
APP_GITHUB = "DillonBoam11"
APP_COPYRIGHT = "© 2026 Dillon Boam"



import tkinter as tk
from tkinter import messagebox
import requests
from datetime import datetime


# =========================
# WEATHER API FUNCTIONS
# =========================

def get_coordinates(city):
    """Convert a city name into latitude and longitude."""

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()

    if "results" not in data:
        return None

    result = data["results"][0]

    return {
        "name": result["name"],
        "country": result.get("country", ""),
        "latitude": result["latitude"],
        "longitude": result["longitude"]
    }


def get_weather(latitude, longitude):
    """Get current weather and a 7-day forecast."""

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,

        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "is_day,"
            "precipitation,"
            "weather_code,"
            "cloud_cover,"
            "pressure_msl,"
            "wind_speed_10m,"
            "wind_direction_10m"
        ),

        "daily": (
            "weather_code,"
            "temperature_2m_max,"
            "temperature_2m_min,"
            "precipitation_probability_max,"
            "sunrise,"
            "sunset"
        ),

        "timezone": "auto",
        "forecast_days": 7
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    return response.json()


# =========================
# WEATHER CODE TRANSLATOR
# =========================

def weather_description(code):

    descriptions = {
        0: ("Clear sky", "☀️"),

        1: ("Mainly clear", "🌤️"),
        2: ("Partly cloudy", "⛅"),
        3: ("Overcast", "☁️"),

        45: ("Fog", "🌫️"),
        48: ("Depositing rime fog", "🌫️"),

        51: ("Light drizzle", "🌦️"),
        53: ("Moderate drizzle", "🌦️"),
        55: ("Dense drizzle", "🌧️"),

        56: ("Light freezing drizzle", "🌧️"),
        57: ("Dense freezing drizzle", "🌧️"),

        61: ("Slight rain", "🌦️"),
        63: ("Moderate rain", "🌧️"),
        65: ("Heavy rain", "🌧️"),

        66: ("Light freezing rain", "🌧️"),
        67: ("Heavy freezing rain", "🌧️"),

        71: ("Slight snow", "🌨️"),
        73: ("Moderate snow", "🌨️"),
        75: ("Heavy snow", "❄️"),

        77: ("Snow grains", "❄️"),

        80: ("Slight rain showers", "🌦️"),
        81: ("Moderate rain showers", "🌧️"),
        82: ("Violent rain showers", "⛈️"),

        85: ("Slight snow showers", "🌨️"),
        86: ("Heavy snow showers", "❄️"),

        95: ("Thunderstorm", "⛈️"),
        96: ("Thunderstorm with hail", "⛈️"),
        99: ("Thunderstorm with heavy hail", "⛈️")
    }

    return descriptions.get(code, ("Unknown", "❓"))


# =========================
# WIND DIRECTION
# =========================

def wind_direction(degrees):
    """Convert degrees into N, NE, E etc."""

    directions = [
        "N", "NE", "E", "SE",
        "S", "SW", "W", "NW"
    ]

    index = round(degrees / 45) % 8

    return directions[index]


# =========================
# MAIN WEATHER FUNCTION
# =========================

def search_weather():

    city = city_entry.get().strip()

    if not city:
        messagebox.showwarning(
            "Missing city",
            "Please enter a city."
        )
        return

    status_label.config(
        text="Loading weather..."
    )

    root.update()

    try:

        location = get_coordinates(city)

        if location is None:

            messagebox.showerror(
                "City not found",
                f"Couldn't find '{city}'."
            )

            status_label.config(text="")
            return

        weather = get_weather(
            location["latitude"],
            location["longitude"]
        )

        display_weather(
            location,
            weather
        )

        status_label.config(
            text="Weather updated successfully"
        )

    except requests.exceptions.RequestException:

        messagebox.showerror(
            "Connection error",
            "Could not connect to the weather service.\n\n"
            "Check your internet connection and try again."
        )

        status_label.config(
            text="Connection error"
        )

    except Exception as error:

        messagebox.showerror(
            "Error",
            f"Something went wrong:\n\n{error}"
        )

        status_label.config(
            text="Error"
        )


# =========================
# DISPLAY WEATHER
# =========================

def display_weather(location, weather):

    current = weather["current"]
    daily = weather["daily"]

    # Location
    location_label.config(
        text=f"{location['name']}, {location['country']}"
    )

    # Current weather
    description, icon = weather_description(
        current["weather_code"]
    )

    icon_label.config(
        text=icon
    )

    temperature_label.config(
        text=f"{round(current['temperature_2m'])}°C"
    )

    description_label.config(
        text=description
    )

    feels_label.config(
        text=f"Feels like {round(current['apparent_temperature'])}°C"
    )

    # =========================
    # WEATHER DETAILS
    # =========================

    humidity_value.config(
        text=f"{current['relative_humidity_2m']}%"
    )

    wind_value.config(
        text=(
            f"{round(current['wind_speed_10m'])} km/h "
            f"{wind_direction(current['wind_direction_10m'])}"
        )
    )

    rain_value.config(
        text=f"{current['precipitation']} mm"
    )

    cloud_value.config(
        text=f"{current['cloud_cover']}%"
    )

    pressure_value.config(
        text=f"{round(current['pressure_msl'])} hPa"
    )

    # =========================
    # SUNRISE / SUNSET
    # =========================

    sunrise = datetime.fromisoformat(
        daily["sunrise"][0]
    ).strftime("%H:%M")

    sunset = datetime.fromisoformat(
        daily["sunset"][0]
    ).strftime("%H:%M")

    sunrise_value.config(
        text=sunrise
    )

    sunset_value.config(
        text=sunset
    )

    # =========================
    # 7-DAY FORECAST
    # =========================

    create_forecast(daily)


# =========================
# 7-DAY FORECAST
# =========================

def create_forecast(daily):

    # Remove old forecast widgets
    for widget in forecast_frame.winfo_children():
        widget.destroy()

    days = daily["time"]

    # Highest temperature for each day
    highs = daily["temperature_2m_max"]

    # Lowest temperature for each day
    lows = daily["temperature_2m_min"]

    # Weather conditions
    codes = daily["weather_code"]

    # Chance of precipitation
    rain = daily["precipitation_probability_max"]

    # Create each day
    for i in range(7):

        date = datetime.fromisoformat(
            days[i]
        )

        day_name = date.strftime("%a")

        description, icon = weather_description(
            codes[i]
        )

        # =========================
        # FORECAST CARD
        # =========================

        card = tk.Frame(
            forecast_frame,
            bg="#202020",
            padx=12,
            pady=10
        )

        card.grid(
            row=0,
            column=i,
            padx=5,
            sticky="nsew"
        )

        # =========================
        # DAY
        # =========================

        day_label = tk.Label(
            card,
            text=day_name,
            font=("Arial", 12, "bold"),
            bg="#202020",
            fg="white"
        )

        day_label.pack()

        # ------------------------------------------------------------
        # AUTHOR: Dillon Boam
        # GitHub: DillonBoam11
        # Copyright © 2026 Dillon Boam
        # ------------------------------------------------------------

        # =========================
        # WEATHER ICON
        # =========================

        icon_widget = tk.Label(
            card,
            text=icon,
            font=("Arial", 26),
            bg="#202020",
            fg="white"
        )

        icon_widget.pack()

        # =========================
        # HIGH TEMPERATURE
        # =========================

        high_label = tk.Label(
            card,
            text=f"High {round(highs[i])}°C",
            font=("Arial", 13, "bold"),
            bg="#202020",
            fg="white"
        )

        high_label.pack(
            pady=(5, 0)
        )

        # =========================
        # LOW TEMPERATURE
        # =========================

        low_label = tk.Label(
            card,
            text=f"Low {round(lows[i])}°C",
            font=("Arial", 11),
            bg="#202020",
            fg="#aaaaaa"
        )

        low_label.pack()

        # =========================
        # RAIN CHANCE
        # =========================

        rain_label = tk.Label(
            card,
            text=f"🌧 {rain[i]}%",
            font=("Arial", 9),
            bg="#202020",
            fg="#aaaaaa"
        )

        rain_label.pack(
            pady=(5, 0)
        )


# =========================
# ENTER KEY SUPPORT
# =========================

def enter_pressed(event):
    search_weather()


# =========================
# GUI
# =========================

root = tk.Tk()

root.title("Weather App")

root.geometry(
    "1000x1000"
)

root.minsize(
    850,
    650
)

root.configure(
    bg="#101010"
)


# =========================
# TITLE
# =========================

title_label = tk.Label(
    root,
    text="Weather",
    font=("Arial", 32, "bold"),
    bg="#101010",
    fg="white"
)

title_label.pack(
    pady=(20, 5)
)


subtitle_label = tk.Label(
    root,
    text="Check the weather anywhere in the world",
    font=("Arial", 11),
    bg="#101010",
    fg="#aaaaaa"
)

subtitle_label.pack()


# =========================
# SEARCH BAR
# =========================

search_frame = tk.Frame(
    root,
    bg="#101010"
)

search_frame.pack(
    pady=20
)


city_entry = tk.Entry(
    search_frame,
    width=30,
    font=("Arial", 14),
    bg="#202020",
    fg="white",
    insertbackground="white",
    relief="flat"
)

city_entry.grid(
    row=0,
    column=0,
    padx=5,
    ipady=8
)

city_entry.bind(
    "<Return>",
    enter_pressed
)


search_button = tk.Button(
    search_frame,
    text="Search",
    font=("Arial", 12, "bold"),
    bg="#ffffff",
    fg="#101010",
    relief="flat",
    padx=20,
    pady=8,
    command=search_weather
)

search_button.grid(
    row=0,
    column=1,
    padx=5
)


# =========================
# LOCATION
# =========================

location_label = tk.Label(
    root,
    text="Search for a city",
    font=("Arial", 20, "bold"),
    bg="#101010",
    fg="white"
)

location_label.pack()


# =========================
# CURRENT WEATHER
# =========================

current_frame = tk.Frame(
    root,
    bg="#181818",
    padx=30,
    pady=20
)

current_frame.pack(
    pady=15,
    padx=30,
    fill="x"
)


icon_label = tk.Label(
    current_frame,
    text="🌤️",
    font=("Arial", 55),
    bg="#181818",
    fg="white"
)

icon_label.grid(
    row=0,
    column=0,
    rowspan=3,
    padx=30
)


temperature_label = tk.Label(
    current_frame,
    text="--°C",
    font=("Arial", 42, "bold"),
    bg="#181818",
    fg="white"
)

temperature_label.grid(
    row=0,
    column=1,
    sticky="w"
)


description_label = tk.Label(
    current_frame,
    text="No weather loaded",
    font=("Arial", 16),
    bg="#181818",
    fg="white"
)

description_label.grid(
    row=1,
    column=1,
    sticky="w"
)


feels_label = tk.Label(
    current_frame,
    text="Feels like --°C",
    font=("Arial", 11),
    bg="#181818",
    fg="#aaaaaa"
)

feels_label.grid(
    row=2,
    column=1,
    sticky="w"
)


# =========================
# DETAILS
# =========================

details_frame = tk.Frame(
    root,
    bg="#101010"
)

details_frame.pack(
    padx=30,
    pady=5,
    fill="x"
)


def create_detail(parent, title, row, column):

    frame = tk.Frame(
        parent,
        bg="#181818",
        padx=15,
        pady=12
    )

    frame.grid(
        row=row,
        column=column,
        padx=5,
        pady=5,
        sticky="nsew"
    )

    title_widget = tk.Label(
        frame,
        text=title,
        font=("Arial", 10),
        bg="#181818",
        fg="#888888"
    )

    title_widget.pack()

    value_widget = tk.Label(
        frame,
        text="--",
        font=("Arial", 14, "bold"),
        bg="#181818",
        fg="white"
    )

    value_widget.pack(
        pady=(4, 0)
    )

    return value_widget


humidity_value = create_detail(
    details_frame,
    "Humidity",
    0,
    0
)

wind_value = create_detail(
    details_frame,
    "Wind",
    0,
    1
)

rain_value = create_detail(
    details_frame,
    "Precipitation",
    0,
    2
)

cloud_value = create_detail(
    details_frame,
    "Cloud cover",
    0,
    3
)

pressure_value = create_detail(
    details_frame,
    "Pressure",
    0,
    4
)

sunrise_value = create_detail(
    details_frame,
    "Sunrise",
    1,
    1
)

sunset_value = create_detail(
    details_frame,
    "Sunset",
    1,
    3
)


# Make columns expand
for column in range(5):

    details_frame.columnconfigure(
        column,
        weight=1
    )


# =========================
# FORECAST TITLE
# =========================

forecast_title = tk.Label(
    root,
    text="7-Day Forecast",
    font=("Arial", 18, "bold"),
    bg="#101010",
    fg="white"
)

forecast_title.pack(
    pady=(15, 5)
)


# =========================
# FORECAST
# =========================

forecast_frame = tk.Frame(
    root,
    bg="#101010"
)

forecast_frame.pack(
    padx=20,
    fill="x"
)


for i in range(7):

    forecast_frame.columnconfigure(
        i,
        weight=1
    )


# =========================
# STATUS
# =========================

status_label = tk.Label(
    root,
    text="",
    font=("Arial", 9),
    bg="#101010",
    fg="#777777"
)

status_label.pack(
    pady=10
)


# =========================
# START APP
# =========================

city_entry.focus()

root.mainloop()
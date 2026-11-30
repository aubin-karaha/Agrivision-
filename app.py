import os
import time
from collections import defaultdict
from datetime import datetime, timezone
import requests
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

KEY = os.getenv("RAPIDAPI_KEY")
HOST = os.getenv("WEATHER_HOST")
GEO_URL = os.getenv("GEO_URL")
FORECAST_URL = os.getenv("FORECAST_URL")

TTL = 600
cache = {}

def fetch(url, params):
    key = (url, tuple(sorted(params.items())))
    hit = cache.get(key)
    if hit and time.time() - hit[0] < TTL:
        return hit[1]
    res = requests.get(
        url,
        params=params,
        headers={
            "X-RapidAPI-Key": KEY, "X-RapidAPI-HOST": HOST},
            timeout=10,
    )
    res.raise_for_status()
    data = res.json()
    cache[key] = (time.time(), data)
    return data


def advice(rain, chance, gust, temp):
    if rain >= 4 and chance >= 80:
        return "It's going to rain heavily: Delay Spraying and Harvest!", True
    if gust >= 50:
        return "High Wind: Crop damage risk, do not spray!", True
    elif gust >= 20:
        return "It is windy: Delay Spraying!", True
    if temp >= 35:
        return "Very hot: Water the crops early!", True
    if rain < 1 and chance < 30:
        return "No rain expected: Good day for spraying!", False
    return "Normal conditions", False


def daily(data):
    tz = data["city"]["timezone"]
    groups = defaultdict(list)
    for e in data["list"]:
        #The weather API's timezone is UTC, shift the timezone respectively to each city's local day
        day = datetime.fromtimestamp(e["dt"] + tz, timezone.utc).strftime("%Y-%m-%d")
        groups[day].append(e)


    days = []
    for date, items in groups.items():
        temps = [e["main"]["temp"] - 273.15 for e in items]
        rain = sum(e.get("rain", {}).get("3h", 0) for e in items)
        chance = max(e["pop"] for e in items) * 100
        gust = max(e["wind"].get("gust", e["wind"]["speed"]) for e in items) * 3.6
        text, alert = advice(rain, chance, gust, max(temps))
        
        days.append({
            "date": date,
            "rain_chance": round(chance),
            "rain_mm": round(rain, 1),
            "min": round(min(temps), 1),
            "max": round(max(temps), 1),
            "wind": round(gust),
            "advice": text,
            "alert": alert,
        })
    return days

def get_days(city):
    geo = fetch(GEO_URL, {"city": city, "lang": "EN"})
    if "coord" not in geo:
        return None, []
    params = {"latitude": geo["coord"]["lat"], "longitude": geo["coord"]["lon"], "lang": "EN"}
    data = fetch(FORECAST_URL, params)
    return data["city"]["name"], daily(data)


@app.errorhandler(requests.RequestException)
def api_down(err):
    code = err.response.status_code if err.response is not None else 503
    msgs = {400: "Location not found.", 404: "Location not found.", 429: "API limit reached, try again later."}
    return jsonify(error=msgs.get(code, "Weather API is down.")), 502


@app.errorhandler(KeyError)
def bad_data(err):
    return jsonify(error="Unexpected response from weather service."), 502


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/forecast")
def forecast():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify(error="Enter a city name."), 400
    name, days = get_days(city)
    if not days:
        return jsonify(error=f"City '{city}' not found."), 404
    return jsonify(city=name, days=days)

if __name__ == "__main__":
    app.run(debug=True)

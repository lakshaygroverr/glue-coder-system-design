# A tiny weather app that glues two free APIs together (no key, no sign-up).
# 1) geocoding API: city name -> latitude/longitude   2) forecast API: latitude/longitude -> weather
#   python3 weather.py Toronto
import sys, requests

city = sys.argv[1]
place = requests.get("https://geocoding-api.open-meteo.com/v1/search",
                     params={"name": city, "count": 1}).json()["results"][0]
now = requests.get("https://api.open-meteo.com/v1/forecast", params={
    "latitude": place["latitude"], "longitude": place["longitude"],
    "current": "temperature_2m,wind_speed_10m"}).json()["current"]
print(f"{place['name']}, {place['country']}: {now['temperature_2m']} C, wind {now['wind_speed_10m']} km/h")

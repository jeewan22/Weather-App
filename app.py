
from flask import Flask, render_template, request
import requests

app = Flask(__name__, template_folder="templates")

@app.route("/", methods=["GET", "POST"])
def home():
    weather = None
    error = None

    if request.method == "POST":
        city = request.form.get("city", "").strip()

        if not city:
            error = "Please enter a city name."
        else:
            try:
                geo_url = "https://geocoding-api.open-meteo.com/v1/search"
                geo_response = requests.get(
                    geo_url,
                    params={"name": city, "count": 1, "language": "en"},
                    timeout=10
                )
                geo_response.raise_for_status()
                locations = geo_response.json().get("results", [])

                if not locations:
                    error = "City not found. Try another city."
                else:
                    place = locations[0]

                    weather_url = "https://api.open-meteo.com/v1/forecast"
                    response = requests.get(
                        weather_url,
                        params={
                            "latitude": place["latitude"],
                            "longitude": place["longitude"],
                            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                            "timezone": "auto"
                        },
                        timeout=10
                    )
                    response.raise_for_status()

                    current = response.json()["current"]

                    weather = {
                        "city": place["name"],
                        "country": place.get("country", ""),
                        "temperature": current["temperature_2m"],
                        "feels_like": current["apparent_temperature"],
                        "humidity": current["relative_humidity_2m"],
                        "wind": current["wind_speed_10m"],
                        "condition": current["weather_code"]
                    }

            except requests.RequestException:
                error = "Weather service unavailable. Please try again."

    return render_template(
        "index.html",
        weather=weather,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)

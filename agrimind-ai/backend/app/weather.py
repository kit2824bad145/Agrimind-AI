import httpx
GEO = "https://geocoding-api.open-meteo.com/v1/search"; FC = "https://api.open-meteo.com/v1/forecast"
CODES = {0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast", 45: "Fog", 48: "Fog", 51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle", 61: "Light rain", 63: "Rain", 65: "Heavy rain",
         71: "Light snow", 73: "Snow", 75: "Heavy snow", 80: "Rain showers", 81: "Rain showers", 82: "Violent showers", 95: "Thunderstorm", 96: "Thunderstorm with hail", 99: "Thunderstorm with hail"}

def fetch(city):
    try:
        with httpx.Client(timeout=12) as c:
            g = c.get(GEO, params={"name": city, "count": 1}).json()
            if not g.get("results"): raise ValueError(f"Could not find a place named '{city}'. Try the district or nearest town.")
            r = g["results"][0]
            w = c.get(FC, params={"latitude": r["latitude"], "longitude": r["longitude"], "timezone": "auto", "forecast_days": 7,
                "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,weather_code",
                "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,precipitation_probability_max,wind_speed_10m_max"}).json()
    except httpx.HTTPError: raise ConnectionError("Weather service unreachable. Check your internet connection.")
    return parse(r, w)

def parse(place, w):
    cur, d = w["current"], w["daily"]
    days = [{"date": d["time"][i], "tmax": d["temperature_2m_max"][i], "tmin": d["temperature_2m_min"][i], "rain_mm": d["precipitation_sum"][i] or 0, "rain_prob": d["precipitation_probability_max"][i] or 0,
             "wind": d["wind_speed_10m_max"][i] or 0} for i in range(len(d["time"]))]
    out = {"place": f"{place['name']}, {place.get('admin1', '')}, {place.get('country', '')}".replace(", ,", ","), "lat": place["latitude"], "lon": place["longitude"],
           "current": {"temp": cur["temperature_2m"], "humidity": cur["relative_humidity_2m"], "rain_mm": cur["precipitation"], "wind": cur["wind_speed_10m"], "summary": CODES.get(cur["weather_code"], "—")}, "daily": days}
    out["alerts"], out["advice"] = advise(out); return out

def advise(o):
    a, adv, cur, ds = [], [], o["current"], o["daily"]
    heavy = [x for x in ds[:3] if x["rain_mm"] >= 50]; rainy = [x for x in ds[:2] if x["rain_prob"] >= 60]
    if heavy: a.append({"level": "high", "text": f"Heavy rain ({heavy[0]['rain_mm']:.0f} mm) expected on {heavy[0]['date']}. Clear drains to avoid waterlogging."}); adv.append("Postpone fertiliser application and irrigation before heavy rain; harvest ready crops early.")
    if rainy and not heavy: adv.append("Rain likely in the next 2 days: delay pesticide/fertiliser spraying (it will wash off) and skip irrigation.")
    hot = [x for x in ds[:5] if x["tmax"] >= 38]
    if hot: a.append({"level": "high", "text": f"Heat stress risk: up to {max(x['tmax'] for x in hot):.0f} °C forecast."}); adv.append("Irrigate early morning or evening, apply mulch, and avoid spraying in midday heat.")
    cold = [x for x in ds[:5] if x["tmin"] <= 8]
    if cold: a.append({"level": "high", "text": f"Cold/frost risk: night minimum {min(x['tmin'] for x in cold):.0f} °C."}); adv.append("Protect nurseries and young plants with covers; light irrigation in the evening reduces frost damage.")
    windy = [x for x in ds[:3] if x["wind"] >= 40]
    if windy: a.append({"level": "medium", "text": f"Strong winds up to {max(x['wind'] for x in windy):.0f} km/h forecast."}); adv.append("Stake tall crops (banana, maize, tomato) and avoid spraying on windy days.")
    if cur["humidity"] >= 85 and 18 <= cur["temp"] <= 30: a.append({"level": "medium", "text": "High humidity with moderate temperature favours fungal diseases (blight, blast, mildew)."}); adv.append("Scout fields every 2–3 days for leaf spots; improve spacing/ventilation and consider preventive spray as advised locally.")
    if sum(x["rain_mm"] for x in ds) < 5 and max(x["tmax"] for x in ds) >= 32: a.append({"level": "medium", "text": "Dry spell: almost no rain in the next 7 days."}); adv.append("Plan irrigation for the week; use mulching and drip irrigation to save water.")
    if not a: a.append({"level": "low", "text": "No severe weather expected in the next few days."})
    if not adv: adv.append("Conditions are suitable for normal field operations. Follow your regular irrigation and crop-care schedule.")
    return a, adv

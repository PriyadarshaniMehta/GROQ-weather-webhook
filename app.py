import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

@app.route("/", methods=["GET"])
def home():
    return "GROQ + Weather Webhook is running!"

@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True, force=True)
    user_message = data.get("queryResult", {}).get("queryText", "")

    # WEATHER HANDLER
    if "weather" in user_message.lower() or "temperature" in user_message.lower():
        try:
            url = "https://api.open-meteo.com/v1/forecast?latitude=28.625&longitude=77.25&current_weather=true"
            weather_json = requests.get(url).json()

            current = weather_json.get("current_weather", {})
            temp = current.get("temperature")
            wind = current.get("windspeed")

            reply = f"The current temperature is {temp}°C with wind speed {wind} km/h."
            return jsonify({"fulfillmentText": reply})

        except Exception as e:
            return jsonify({"fulfillmentText": f"Weather API error: {str(e)}"})

    #  GENERAL CHAT USING GROQ
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-70b-versatile",
                "messages": [
                    {"role": "system", "content": "You are a helpful and intelligent AI assistant."},
                    {"role": "user", "content": user_message}
                ]
            }
        ).json()

        reply = response["choices"][0]["message"]["content"]
        return jsonify({"fulfillmentText": reply})

    except Exception as e:
        return jsonify({"fulfillmentText": f"GROQ error: {str(e)}"})

    #  FALLBACK
    return jsonify({"fulfillmentText": "I'm here to help!"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

from flask import Flask, request, jsonify
import datetime
import requests

app = Flask(__name__)

# ------------------------------------------
#  MANUAL KEY SYSTEM (NO JSON FILE REQUIRED)
# ------------------------------------------
USER_KEYS = [
    {
        "key": "shati_free_key",
        "limit": 500,
        "used": 0,
        "expiry_date": "2025-12-31"
    },
    {
        "key": "shati_premium_1",
        "limit": 5000,
        "used": 0,
        "expiry_date": "2026-01-01"
    }
]

# ------------------------------------------
#  TRUECALLER FETCH
# ------------------------------------------
def fetch_truecaller(number):
    url = f"https://www.truecaller.com/api/search?q={number}&region=IN"
    headers = {"User-Agent": "Mozilla/5.0"}

    try:
        r = requests.get(url, headers=headers)
        data = r.json()
        info = data.get("data", [{}])[0]

        return {
            "developer": "@Shatirowner",
            "name": info.get("name"),
            "number": number,
            "email": info.get("internetAddresses", [{}])[0].get("id"),
            "city": info.get("addresses", [{}])[0].get("city"),
            "image": info.get("image"),
            "isSpam": info.get("isSpam", False)
        }
    except Exception as e:
        return {"developer": "@Shatirowner", "error": str(e)}


# ------------------------------------------
#  DAILY RESET (IN-MEMORY)
# ------------------------------------------
LAST_RESET = None

def daily_reset():
    global LAST_RESET
    today = datetime.date.today()

    if LAST_RESET != today:
        for key in USER_KEYS:
            key["used"] = 0
        LAST_RESET = today


# ------------------------------------------
#  TRUECALLER API ROUTE
# ------------------------------------------
@app.route("/truecaller", methods=["GET"])
def truecaller_api():
    daily_reset()

    user_key = request.args.get("key")
    number = request.args.get("number")

    if not user_key or not number:
        return jsonify({"developer": "@Shatirowner", "error": "Missing key or number"}), 400

    # Find key
    acc = next((k for k in USER_KEYS if k["key"] == user_key), None)

    if not acc:
        return jsonify({
            "developer": "@Shatirowner",
            "error": "Invalid API Key",
            "message": "DM @Shatirmind for a valid key"
        }), 403

    # Expiry check
    if acc["expiry_date"] != "never":
        if datetime.date.today() > datetime.date.fromisoformat(acc["expiry_date"]):
            return jsonify({
                "developer": "@Shatirowner",
                "error": "Key Expired",
                "message": "Contact developer to renew"
            }), 403

    # Limit check
    if acc["used"] >= acc["limit"]:
        return jsonify({
            "developer": "@Shatirowner",
            "error": "Daily Limit Finished",
            "message": "Contact developer to upgrade limit"
        }), 429

    acc["used"] += 1
    return jsonify(fetch_truecaller(number))


# ------------------------------------------
#  HOME PAGE
# ------------------------------------------
@app.route("/")
def home():
    return jsonify({
        "developer": "@Shatirowner",
        "status": "API Live",
        "use": "/truecaller?key=YOURKEY&number=NUMBER"
    })


if __name__ == "__main__":
    app.run(debug=True)

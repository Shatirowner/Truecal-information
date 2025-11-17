from flask import Flask, request, jsonify
import json
import datetime
import random
import string
import os

app = Flask(__name__)


# -------------------------
#  LOAD / SAVE KEY SYSTEM
# -------------------------
def load_keys():
    try:
        with open("keys.json", "r") as f:
            return json.load(f).get("keys", [])
    except:
        return []


def save_keys(keys):
    with open("keys.json", "w") as f:
        json.dump({"keys": keys}, f, indent=4)


# -------------------------
#  GENERATE RANDOM KEY
# -------------------------
def generate_key(length=20):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


# -------------------------
#  DAILY RESET SYSTEM
# -------------------------
def daily_reset(keys):
    today = datetime.date.today().isoformat()
    last_reset_file = "last_reset.txt"

    if not os.path.exists(last_reset_file):
        open(last_reset_file, "w").write(today)
        return keys

    last_reset = open(last_reset_file).read().strip()

    if last_reset != today:
        for k in keys:
            k["used"] = 0
        open(last_reset_file, "w").write(today)

    return keys


# -------------------------
#  TRUECALLER API FETCH
# -------------------------
def fetch_truecaller(number):
    url = f"https://www.truecaller.com/api/search?q={number}&region=IN"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.truecaller.com/"
    }

    try:
        import requests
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


# -------------------------
#  TRUECALLER ROUTE
# -------------------------
@app.route("/truecaller", methods=["GET"])
def truecaller_api():
    keys = load_keys()
    keys = daily_reset(keys)

    user_key = request.args.get("key")
    number = request.args.get("number")

    if not user_key or not number:
        return jsonify({"developer": "@Shatirowner", "error": "Missing parameters"}), 400

    acc = next((k for k in keys if k["key"] == user_key), None)

    if not acc:
        return jsonify({
            "developer": "@Shatirowner",
            "error": "Invalid API Key",
            "message": "DM @Shatirmind for new key"
        }), 403

    # EXPIRY CHECK
    if acc["expiry_date"] != "never":
        if datetime.date.today() > datetime.date.fromisoformat(acc["expiry_date"]):
            return jsonify({
                "developer": "@Shatirowner",
                "error": "Key Expired",
                "message": "Contact developer to renew"
            }), 403

    # LIMIT CHECK
    if acc["used"] >= acc["limit"]:
        return jsonify({
            "developer": "@Shatirowner",
            "error": "Request Limit Finished",
            "message": "Contact developer to increase limit"
        }), 429

    acc["used"] += 1
    save_keys(keys)

    result = fetch_truecaller(number)
    return jsonify(result)


# -------------------------
#  ADMIN KEY GENERATOR
# -------------------------
@app.route("/create_key", methods=["GET"])
def create_key():
    admin = request.args.get("admin")

    # Change this admin password 🔐
    if admin != "shati_admin_123":
        return jsonify({"error": "Unauthorized"}), 403

    limit = int(request.args.get("limit", 500))
    expiry = request.args.get("expiry", "2025-12-31")

    new_key = generate_key()

    keys = load_keys()
    keys.append({
        "key": new_key,
        "limit": limit,
        "used": 0,
        "expiry_date": expiry
    })
    save_keys(keys)

    return jsonify({
        "message": "Key Created Successfully!",
        "key": new_key,
        "limit": limit,
        "expiry_date": expiry
    })


# -------------------------
#  HOME ROUTE
# -------------------------
@app.route("/")
def home():
    return jsonify({
        "developer": "@Shatirowner",
        "status": "API Running",
        "routes": {
            "/truecaller?key=KEY&number=NUM": "Lookup Number",
            "/create_key?admin=XXX&limit=&expiry=": "Create new key"
        }
    })


if __name__ == "__main__":
    app.run(debug=True)

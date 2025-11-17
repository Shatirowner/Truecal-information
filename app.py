from flask import Flask, request, jsonify
import requests
import re

app = Flask(__name__)

# -----------------------------
# 🔐 MULTI USER KEY SYSTEM
# -----------------------------
VALID_KEYS = [
    "key_shatirowner_1",
    "30daysdemo",
    "premium_user_123"
]


# -----------------------------
# 🔎 TRUECALLER TOKENLESS SCRAPER
# -----------------------------
def scrape_truecaller(number):
    try:
        url = f"https://www.truecaller.com/search/in/{number}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }

        html = requests.get(url, headers=headers, timeout=10).text

        # Extract data using regex
        name = re.search(r'"name":"(.*?)"', html)
        name = name.group(1) if name else None

        image = re.search(r'"profilePhoto":"(.*?)"', html)
        image = image.group(1) if image else None

        city = re.search(r'"city":"(.*?)"', html)
        city = city.group(1) if city else None

        email = re.search(r'"email":"(.*?)"', html)
        email = email.group(1) if email else None

        spam = '"spamType"' in html

        return {
            "developer": "@Shatirowner",
            "number": number,
            "name": name,
            "city": city,
            "email": email,
            "image": image,
            "isSpam": spam
        }

    except Exception as e:
        return {"developer": "@Shatirowner", "error": str(e)}


# -----------------------------
# 🌐 API ROUTE
# -----------------------------
@app.route("/lookup", methods=["GET"])
def lookup_api():

    # CHECK KEY
    user_key = request.args.get("key")
    if user_key not in VALID_KEYS:
        return jsonify({
            "developer": "@Shatirowner",
            "error": "Invalid or Missing API Key",
            "message": "DM @Shatirmind for API KEY"
        }), 403

    # CHECK NUMBER
    number = request.args.get("number")
    if not number:
        return jsonify({
            "developer": "@Shatirowner",
            "error": "Missing number parameter"
        }), 400

    # Fetch result
    data = scrape_truecaller(number)
    return jsonify(data)


# -----------------------------
# 🔥 LOCAL TEST RUN
# -----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

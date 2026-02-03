from flask import Flask, request, jsonify
from eps_api import fetch_tracking

app = Flask(__name__)

@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "running"})

@app.route("/track", methods=["POST"])
def track():
    data = request.get_json()

    if not data or "awb" not in data:
        return jsonify({"error": "awb is required"}), 400

    return jsonify(fetch_tracking(data["awb"]))

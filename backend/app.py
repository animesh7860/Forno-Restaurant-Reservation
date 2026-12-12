import os
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timezone

import certifi
from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
PORT = int(os.getenv("PORT", 4000))
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")
ADMIN_KEY = os.getenv("ADMIN_KEY", "")

GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
NOTIFY_EMAIL = os.getenv("NOTIFY_EMAIL", GMAIL_ADDRESS)

if not MONGODB_URI:
    raise RuntimeError("MONGODB_URI is not set. Check your .env file.")

app = Flask(__name__)
CORS(app, origins=[FRONTEND_ORIGIN] if FRONTEND_ORIGIN != "*" else "*")

client = MongoClient(MONGODB_URI, tlsCAFile=certifi.where())
db = client.get_default_database()
reservations = db["reservations"]

VALID_STATUSES = {"pending", "confirmed", "cancelled"}


def serialize(doc):
    doc = dict(doc)
    doc["_id"] = str(doc["_id"])
    return doc


def send_notification_email(reservation):
    if not GMAIL_ADDRESS or not GMAIL_APP_PASSWORD:
        print("Email not configured — skipping notification (set GMAIL_ADDRESS / GMAIL_APP_PASSWORD in .env)")
        return

    subject = f"New reservation — {reservation['name']} ({reservation['date']} {reservation['time']})"
    body = (
        f"New reservation request for Forno:\n\n"
        f"Name: {reservation['name']}\n"
        f"Phone: {reservation['phone']}\n"
        f"Date: {reservation['date']}\n"
        f"Time: {reservation['time']}\n"
        f"Guests: {reservation['guests']}\n"
        f"Table: {reservation['table']}\n"
        f"Notes: {reservation.get('notes') or '—'}\n"
    )

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = GMAIL_ADDRESS
    msg["To"] = NOTIFY_EMAIL

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_ADDRESS, [NOTIFY_EMAIL], msg.as_string())
        print(f"Notification email sent to {NOTIFY_EMAIL}")
    except Exception as e:
        print(f"Failed to send notification email: {e}")


@app.get("/api/health")
def health():
    try:
        client.admin.command("ping")
        db_state = "connected"
    except Exception:
        db_state = "disconnected"
    return jsonify({"status": "ok", "dbState": db_state})


@app.post("/api/reservations")
def create_reservation():
    data = request.get_json(silent=True) or {}

    name = data.get("name")
    phone = data.get("phone")
    date = data.get("date")
    time = data.get("time")
    guests = data.get("guests")
    table = data.get("table")
    notes = data.get("notes", "")

    if not all([name, phone, date, time, guests, table]):
        return jsonify({"success": False, "message": "Missing required fields."}), 400

    try:
        guests = int(guests)
    except (TypeError, ValueError):
        return jsonify({"success": False, "message": "Guests must be a number."}), 400

    if guests < 1 or guests > 20:
        return jsonify({"success": False, "message": "Guests must be between 1 and 20."}), 400

    now = datetime.now(timezone.utc)
    doc = {
        "name": name.strip(),
        "phone": phone.strip(),
        "date": date,
        "time": time,
        "guests": guests,
        "table": table,
        "notes": notes,
        "status": "pending",
        "createdAt": now,
        "updatedAt": now,
    }

    try:
        result = reservations.insert_one(doc)
        doc["_id"] = result.inserted_id
        send_notification_email(doc)
        return jsonify({"success": True, "reservation": serialize(doc)}), 201
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {e}"}), 500


@app.get("/api/reservations")
def list_reservations():
    key = request.args.get("key", "")
    if key != ADMIN_KEY:
        return jsonify({"success": False, "message": "Unauthorized."}), 401

    try:
        docs = list(reservations.find().sort("createdAt", -1))
        docs = [serialize(d) for d in docs]
        return jsonify({"success": True, "count": len(docs), "reservations": docs})
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {e}"}), 500


@app.patch("/api/reservations/<res_id>")
def update_reservation(res_id):
    key = request.args.get("key", "")
    if key != ADMIN_KEY:
        return jsonify({"success": False, "message": "Unauthorized."}), 401

    data = request.get_json(silent=True) or {}
    status = data.get("status")

    if status not in VALID_STATUSES:
        return jsonify({"success": False, "message": "Invalid status."}), 400

    try:
        oid = ObjectId(res_id)
    except Exception:
        return jsonify({"success": False, "message": "Invalid reservation id."}), 400

    try:
        result = reservations.find_one_and_update(
            {"_id": oid},
            {"$set": {"status": status, "updatedAt": datetime.now(timezone.utc)}},
            return_document=True,
        )
        if not result:
            return jsonify({"success": False, "message": "Reservation not found."}), 404
        return jsonify({"success": True, "reservation": serialize(result)})
    except Exception as e:
        return jsonify({"success": False, "message": f"Server error: {e}"}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT, debug=True)
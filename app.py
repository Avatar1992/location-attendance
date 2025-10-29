# app.py
from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime
from math import radians, cos, sin, asin, sqrt
from config import OFFICE_LAT, OFFICE_LON, ALLOWED_RADIUS_METERS, DATABASE

app = Flask(__name__, template_folder="templates")

def haversine(lat1, lon1, lat2, lon2):
    # Haversine formula - returns distance in meters
    R = 6371000  # Earth radius in meters
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c

def save_attendance(employee_id, timestamp, lat, lon, distance_meters, status):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
        INSERT INTO attendance (employee_id, timestamp, lat, lon, distance_meters, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (employee_id, timestamp, lat, lon, distance_meters, status))
    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html", office_lat=OFFICE_LAT, office_lon=OFFICE_LON, radius=ALLOWED_RADIUS_METERS)

@app.route("/api/attendance", methods=["POST"])
def mark_attendance():
    data = request.get_json(force=True)
    employee_id = data.get("employee_id")
    lat = data.get("lat")
    lon = data.get("lon")

    if not employee_id or lat is None or lon is None:
        return jsonify({"error": "employee_id, lat and lon required"}), 400

    try:
        lat = float(lat)
        lon = float(lon)
    except ValueError:
        return jsonify({"error": "lat/lon must be numeric"}), 400

    distance_m = haversine(OFFICE_LAT, OFFICE_LON, lat, lon)
    timestamp = datetime.utcnow().isoformat() + "Z"

    if distance_m <= ALLOWED_RADIUS_METERS:
        status = "present"
        msg = "Attendance marked: Within allowed location."
    else:
        status = "outside"
        msg = f"Outside allowed radius ({int(distance_m)} m). Attendance NOT allowed."

    save_attendance(employee_id, timestamp, lat, lon, distance_m, status)

    return jsonify({
        "employee_id": employee_id,
        "timestamp": timestamp,
        "distance_meters": distance_m,
        "status": status,
        "message": msg
    }), 200 if status == "present" else 403

@app.route("/api/attendances/<employee_id>", methods=["GET"])
def get_attendances(employee_id):
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('SELECT id, employee_id, timestamp, lat, lon, distance_meters, status FROM attendance WHERE employee_id = ? ORDER BY id DESC', (employee_id,))
    rows = c.fetchall()
    conn.close()
    result = [
        {
            "id": r[0],
            "employee_id": r[1],
            "timestamp": r[2],
            "lat": r[3],
            "lon": r[4],
            "distance_meters": r[5],
            "status": r[6]
        } for r in rows
    ]
    return jsonify(result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)


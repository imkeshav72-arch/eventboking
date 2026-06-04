from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3, os, json
from datetime import datetime

app = Flask(__name__)
CORS(app)
DB = os.getenv("DB_PATH", "events.db")

def get_db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row; return c

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL, category TEXT, description TEXT,
            date TEXT, time TEXT, venue TEXT, city TEXT,
            price REAL, total_seats INTEGER, booked_seats INTEGER DEFAULT 0,
            image_emoji TEXT, organizer TEXT
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER, customer_name TEXT, customer_email TEXT,
            customer_phone TEXT, seats INTEGER, total REAL,
            status TEXT DEFAULT 'confirmed', created TEXT
        );
        """)
        count = db.execute("SELECT COUNT(*) as c FROM events").fetchone()["c"]
        if count == 0:
            events = [
                ("Tech Summit 2025","Tech","Annual technology conference with industry leaders","2025-08-15","10:00 AM","Convention Center","San Francisco",299,500,120,"💻","TechWorld Inc"),
                ("Jazz Night Live","Music","An evening of smooth jazz with top artists","2025-07-20","7:00 PM","Blue Moon Hall","New York",75,200,80,"🎷","Jazz Society"),
                ("Startup Pitch Battle","Business","Watch startups compete for $100K funding","2025-08-01","2:00 PM","Innovation Hub","Austin",50,300,145,"🚀","StartupX"),
                ("Modern Art Exhibition","Art","Featuring works from 30 contemporary artists","2025-07-25","9:00 AM","City Art Museum","Chicago",25,150,60,"🎨","Art Foundation"),
                ("Yoga & Wellness Retreat","Health","Full-day wellness experience with certified coaches","2025-08-10","8:00 AM","Green Park Resort","Los Angeles",120,80,35,"🧘","WellLife"),
                ("Food Festival 2025","Food","100+ vendors, live cooking demos, tastings","2025-09-05","11:00 AM","Riverside Park","Miami",30,2000,890,"🍜","Foodie Events"),
                ("Comedy Night","Entertainment","Stand-up comedy with 5 headlining comedians","2025-07-18","8:30 PM","Laugh Factory","Las Vegas",60,250,199,"😂","Funny Bones"),
                ("Marathon City Run","Sports","Annual 5K, 10K and half-marathon event","2025-08-22","6:00 AM","City Stadium","Boston",45,1000,432,"🏃","RunCity"),
            ]
            db.executemany("INSERT INTO events(title,category,description,date,time,venue,city,price,total_seats,booked_seats,image_emoji,organizer) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", events)
        db.commit()

init_db()

@app.route("/api/events")
def list_events():
    cat = request.args.get("category","")
    search = request.args.get("search","").lower()
    with get_db() as db:
        rows = db.execute("SELECT * FROM events ORDER BY date ASC").fetchall()
    data = [dict(r) for r in rows]
    if cat and cat != "All": data = [e for e in data if e["category"]==cat]
    if search: data = [e for e in data if search in e["title"].lower() or search in e["city"].lower()]
    for e in data:
        e["available_seats"] = e["total_seats"] - e["booked_seats"]
        e["sold_out"] = e["available_seats"] <= 0
    return jsonify({"success":True,"data":data})

@app.route("/api/events/<int:eid>")
def get_event(eid):
    with get_db() as db:
        row = db.execute("SELECT * FROM events WHERE id=?", (eid,)).fetchone()
    if not row: return jsonify({"success":False,"error":"Not found"}),404
    e = dict(row)
    e["available_seats"] = e["total_seats"] - e["booked_seats"]
    return jsonify({"success":True,"data":e})

@app.route("/api/bookings", methods=["POST"])
def book():
    b = request.get_json(silent=True) or {}
    for f in ["event_id","customer_name","customer_email","customer_phone","seats"]:
        if not b.get(f): return jsonify({"success":False,"error":f"{f} required"}),400
    with get_db() as db:
        event = db.execute("SELECT * FROM events WHERE id=?", (b["event_id"],)).fetchone()
        if not event: return jsonify({"success":False,"error":"Event not found"}),404
        avail = event["total_seats"] - event["booked_seats"]
        if b["seats"] > avail: return jsonify({"success":False,"error":f"Only {avail} seats available"}),400
        total = event["price"] * b["seats"]
        db.execute("INSERT INTO bookings(event_id,customer_name,customer_email,customer_phone,seats,total,status,created) VALUES(?,?,?,?,?,?,?,?)",
            (b["event_id"],b["customer_name"],b["customer_email"],b["customer_phone"],b["seats"],total,"confirmed",datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        db.execute("UPDATE events SET booked_seats=booked_seats+? WHERE id=?", (b["seats"],b["event_id"]))
        db.commit()
        bid = db.execute("SELECT last_insert_rowid() as id").fetchone()["id"]
    return jsonify({"success":True,"data":{"booking_id":bid,"total":total,"status":"confirmed","event":event["title"]}}),201

@app.route("/api/categories")
def categories():
    with get_db() as db:
        rows = db.execute("SELECT DISTINCT category FROM events").fetchall()
    return jsonify({"success":True,"data":["All"]+[r["category"] for r in rows]})

@app.route("/api/health")
def health(): return jsonify({"status":"ok"})

if __name__ == "__main__":
    print("🎫 Event Booking API on http://localhost:5000")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT",5000)), debug=True)


from flask import Flask, request, redirect, url_for, render_template_string
import mysql.connector
from mysql.connector import Error
import uuid

app = Flask(__name__)

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="rpds@2006#123",
        database="SmartBusDB"
    )

PAGE = """
<!DOCTYPE html>
<html>
<head>
<title>SmartBus Reservation System</title>
<style>
body{font-family:Arial;background:#eef2f7;margin:0;color:#182235}
header{background:#123b67;color:white;padding:22px;text-align:center}
main{max-width:1000px;margin:25px auto;padding:15px}
.card{background:white;padding:20px;margin:15px 0;border-radius:12px;
box-shadow:0 3px 12px #ccd2dc}
input,button{padding:10px;margin:5px;border:1px solid #bbb;border-radius:5px}
button{background:#1769aa;color:white;cursor:pointer}
table{width:100%;border-collapse:collapse}
td,th{padding:10px;border-bottom:1px solid #ddd;text-align:left}
.notice{padding:12px;background:#e2f6e8;border-radius:6px}
.small{color:#667085}
</style>
</head>
<body>
<header><h1>SmartBus</h1>
<p>Bus Reservation & Seat Integrity System</p></header>
<main>
{% if message %}<div class="notice">{{ message }}</div>{% endif %}
<div class="card">
<h2>Find a bus</h2>
<form method="get">
<input name="source" placeholder="From (e.g. Mumbai)" value="{{source}}">
<input name="destination" placeholder="To (e.g. Pune)" value="{{destination}}">
<button>Search trips</button>
</form>
</div>
<div class="card">
<h2>Available trips</h2>
{% if trips %}
<table><tr><th>Route</th><th>Date</th><th>Departure</th><th>Fare</th><th>Seats</th></tr>
{% for t in trips %}
<tr><td>{{t[2]}} → {{t[3]}}</td><td>{{t[4]}}</td>
<td>{{t[5]}}</td><td>₹{{t[6]}}</td><td>{{t[7]}}</td></tr>
{% endfor %}</table>
{% else %}<p>No matching trips found.</p>{% endif %}
</div>
<div class="card">
<h2>Book a seat</h2>
<form method="post" action="/book">
<input name="name" placeholder="Passenger name" required>
<input name="phone" placeholder="Phone number" required>
<input name="trip_id" type="number" placeholder="Trip ID" required min="1">
<input name="seat" type="number" placeholder="Seat number (1–40)" required min="1" max="40">
<button type="submit">Book seat</button>
</form>
<p class="small">Choose a trip ID from the trip list below. Seat numbers are 1–40.</p>
</div>
<div class="card">
<h2>Booking records</h2>
<table><tr><th>PNR</th><th>Passenger</th><th>Trip</th><th>Seat</th><th>Status</th><th>Action</th></tr>
{% for b in bookings %}
<tr><td>{{b[0]}}</td><td>{{b[1]}}</td><td>{{b[2]}} → {{b[3]}} ({{b[4]}})</td>
<td>{{b[5]}}</td><td>{{b[6]}}</td>
<td>{% if b[6]=='CONFIRMED' %}
<form method="post" action="/cancel">
<input type="hidden" name="pnr" value="{{b[0]}}">
<button>Cancel</button></form>{% endif %}</td></tr>
{% endfor %}</table>
</div>
<div class="card">
<h2>Admin: Database report</h2>
<p>Total bookings: {{total}} | Confirmed: {{confirmed}} | Cancelled: {{cancelled}}</p>
<p>Seat integrity: a unique database key prevents two active bookings for the same seat and trip.</p>
</div>
</main></body></html>
"""

@app.route("/")
def home():
    message = request.args.get("message", "")
    source = request.args.get("source", "").strip()
    destination = request.args.get("destination", "").strip()
    conn = None
    try:
        conn = get_db()
        cur = conn.cursor()
        query = """
        SELECT t.trip_id, b.bus_name, t.source, t.destination,
               t.travel_date, t.departure_time, t.fare,
               b.total_seats - (
                 SELECT COUNT(*) FROM bookings bk
                 WHERE bk.trip_id=t.trip_id AND bk.status='CONFIRMED'
               ) AS available
        FROM trips t JOIN buses b ON t.bus_id=b.bus_id
        WHERE (%s='' OR t.source LIKE %s)
          AND (%s='' OR t.destination LIKE %s)
        ORDER BY t.travel_date
        """
        cur.execute(query, (source, f"%{source}%", destination, f"%{destination}%"))
        trips = cur.fetchall()
        cur.execute("""
        SELECT bk.pnr, bk.passenger_name, t.source, t.destination,
               t.travel_date, bk.seat_number, bk.status
        FROM bookings bk JOIN trips t ON bk.trip_id=t.trip_id
        ORDER BY bk.booked_at DESC
        """)
        bookings = cur.fetchall()
        cur.execute("SELECT COUNT(*), SUM(status='CONFIRMED'), SUM(status='CANCELLED') FROM bookings")
        total, confirmed, cancelled = cur.fetchone()
        return render_template_string(
    PAGE,
    trips=trips,
    bookings=bookings,
    message=message,
    src=source,
    destination=destination,
    total=total or 0,
    confirmed=confirmed or 0,
    cancelled=cancelled or 0
)
    except Error as e:
        return f"MySQL error: {e}<br>Check your password and database setup."
    finally:
        if conn and conn.is_connected():
            conn.close()

@app.route("/book", methods=["POST"])
def book():
    conn = None
    try:
        name = request.form["name"].strip()
        phone = request.form["phone"].strip()
        trip_id = int(request.form["trip_id"])
        seat = int(request.form["seat"])
        if not name or not phone or seat < 1:
            return redirect(url_for("home", message="Enter valid passenger details."))
        conn = get_db()
        conn.start_transaction()
        cur = conn.cursor()
        cur.execute("""
            SELECT b.total_seats FROM trips t
            JOIN buses b ON b.bus_id=t.bus_id
            WHERE t.trip_id=%s FOR UPDATE
        """, (trip_id,))
        trip = cur.fetchone()
        if not trip:
            conn.rollback()
            return redirect(url_for("home", message="Trip ID not found."))
        if seat > trip[0]:
            conn.rollback()
            return redirect(url_for("home", message="Invalid seat number."))
        cur.execute("""
            SELECT booking_id FROM bookings
            WHERE trip_id=%s AND seat_number=%s AND status='CONFIRMED'
        """, (trip_id, seat))
        if cur.fetchone():
            conn.rollback()
            return redirect(url_for("home", message="Seat already booked! Choose another."))
        pnr = uuid.uuid4().hex[:10].upper()
        cur.execute("""
            INSERT INTO bookings
            (passenger_name, phone, trip_id, seat_number, pnr, status)
            VALUES (%s,%s,%s,%s,%s,'CONFIRMED')
        """, (name, phone, trip_id, seat, pnr))
        conn.commit()
        return redirect(url_for("home", message=f"Booking confirmed! Your PNR is {pnr}"))
    except (Error, ValueError) as e:
        if conn:
            conn.rollback()
        return redirect(url_for("home", message=f"Booking failed: {e}"))
    finally:
        if conn and conn.is_connected():
            conn.close()

@app.route("/cancel", methods=["POST"])
def cancel():
    conn = None
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            UPDATE bookings SET status='CANCELLED'
            WHERE pnr=%s AND status='CONFIRMED'
        """, (request.form["pnr"],))
        conn.commit()
        msg = "Booking cancelled." if cur.rowcount else "Booking not found or already cancelled."
        return redirect(url_for("home", message=msg))
    except Error as e:
        return redirect(url_for("home", message=f"Cancellation failed: {e}"))
    finally:
        if conn and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    app.run(debug=True)

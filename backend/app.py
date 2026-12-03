from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import mysql.connector
import hashlib
import datetime
import math

app = Flask(__name__)
CORS(app)

# -----------------------------
# Database connection
# -----------------------------
def get_db_connection():
    try:
        return mysql.connector.connect(
            host='localhost',           # MySQL host
            user='root',                # MySQL username
            password='root2007',   # MySQL password
            database='tourist_safety'   # Database name
        )
    except mysql.connector.Error as e:
        print(f"Database connection error: {e}")
        raise

# -----------------------------
# Initialize database
# -----------------------------
def init_db():
    try:
        conn = get_db_connection()
        c = conn.cursor()

        # Tourists table
        c.execute('''CREATE TABLE IF NOT EXISTS tourists (
                        id VARCHAR(32) PRIMARY KEY,
                        name VARCHAR(100),
                        passport VARCHAR(50),
                        phone VARCHAR(20),
                        emergency_contact VARCHAR(100),
                        itinerary TEXT,
                        safety_score INT,
                        current_lat DOUBLE,
                        current_lng DOUBLE,
                        status VARCHAR(20),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )''')

        # Incidents table
        c.execute('''CREATE TABLE IF NOT EXISTS incidents (
                        id VARCHAR(32) PRIMARY KEY,
                        tourist_id VARCHAR(32),
                        type VARCHAR(50),
                        location VARCHAR(100),
                        description TEXT,
                        status VARCHAR(20),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (tourist_id) REFERENCES tourists(id)
                    )''')

        # Geo zones table
        c.execute('''CREATE TABLE IF NOT EXISTS geo_zones (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100),
                        lat DOUBLE,
                        lng DOUBLE,
                        radius DOUBLE,
                        risk_level VARCHAR(20),
                        UNIQUE KEY unique_zone (name, lat, lng)
                    )''')

        conn.commit()
    except mysql.connector.Error as e:
        print(f"Database initialization error: {e}")
        raise
    finally:
        if conn:
            conn.close()

# -----------------------------
# Helper functions
# -----------------------------
def generate_tourist_id(passport, name):
    data = f"{passport}{name}{datetime.datetime.now().isoformat()}"
    return hashlib.sha256(data.encode()).hexdigest()[:16]

def calculate_safety_score(itinerary):
    base_score = 85
    risk_areas = ['remote', 'forest', 'mountain', 'border']
    for area in risk_areas:
        if area in itinerary.lower():
            base_score -= 10
    return max(base_score, 30)

def haversine_distance(lat1, lng1, lat2, lng2):
    R = 6371000  # Earth's radius in meters
    lat1_rad = math.radians(lat1)
    lat2_rad = math.radians(lat2)
    delta_lat = math.radians(lat2 - lat1)
    delta_lng = math.radians(lng2 - lng1)
    
    a = (math.sin(delta_lat/2)**2 + 
         math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lng/2)**2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def check_geofence(lat, lng):
    try:
        conn = get_db_connection()
        c = conn.cursor(dictionary=True)
        c.execute("SELECT name, lat, lng, radius, risk_level FROM geo_zones")
        zones = c.fetchall()
        
        alerts = []
        for zone in zones:
            distance = haversine_distance(lat, lng, zone['lat'], zone['lng'])
            if distance <= zone['radius']:
                alerts.append({
                    'zone': zone['name'],
                    'risk_level': zone['risk_level'],
                    'message': f'Entering {zone["risk_level"]} risk zone: {zone["name"]}'
                })
        return alerts
    except mysql.connector.Error as e:
        print(f"Geofence check error: {e}")
        return []
    finally:
        if 'conn' in locals():
            conn.close()

# -----------------------------
# Routes
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/register', methods=['POST'])
def register_tourist():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400
            
        required_fields = ['passport', 'name', 'phone', 'emergency_contact', 'itinerary']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        tourist_id = generate_tourist_id(data['passport'], data['name'])
        safety_score = calculate_safety_score(data['itinerary'])

        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO tourists 
                     (id, name, passport, phone, emergency_contact, itinerary, safety_score, current_lat, current_lng, status) 
                     VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
                  (tourist_id, data['name'], data['passport'], data['phone'],
                   data['emergency_contact'], data['itinerary'], safety_score,
                   0, 0, 'active'))
        conn.commit()

        return jsonify({
            'tourist_id': tourist_id,
            'safety_score': safety_score,
            'status': 'registered'
        })
    except mysql.connector.Error as e:
        return jsonify({'error': 'Database error'}), 500
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/location', methods=['POST'])
def update_location():
    try:
        data = request.json
        if not data or 'lat' not in data or 'lng' not in data or 'tourist_id' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
            
        lat, lng = data['lat'], data['lng']
        tourist_id = data['tourist_id']

        alerts = check_geofence(lat, lng)

        conn = get_db_connection()
        c = conn.cursor()
        c.execute("UPDATE tourists SET current_lat=%s, current_lng=%s WHERE id=%s",
                  (lat, lng, tourist_id))
        conn.commit()

        return jsonify({'status': 'location_updated', 'alerts': alerts})
    except mysql.connector.Error as e:
        return jsonify({'error': 'Database error'}), 500
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/panic', methods=['POST'])
def panic_button():
    try:
        data = request.json
        if not data or 'tourist_id' not in data or 'lat' not in data or 'lng' not in data:
            return jsonify({'error': 'Missing required fields'}), 400
            
        incident_id = hashlib.sha256(f"{data['tourist_id']}{datetime.datetime.now().isoformat()}".encode()).hexdigest()[:12]

        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''INSERT INTO incidents (id, tourist_id, type, location, description, status) 
                     VALUES (%s, %s, %s, %s, %s, %s)''',
                  (incident_id, data['tourist_id'], 'panic',
                   f"{data['lat']},{data['lng']}", data.get('message', 'Emergency'),
                   'active'))
        conn.commit()

        return jsonify({'incident_id': incident_id, 'status': 'emergency_dispatched', 'message': 'Help is on the way!'})
    except mysql.connector.Error as e:
        return jsonify({'error': 'Database error'}), 500
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/dashboard/tourists')
def get_tourists():
    try:
        conn = get_db_connection()
        c = conn.cursor(dictionary=True)
        c.execute("SELECT * FROM tourists")
        tourists = c.fetchall()
        return jsonify(tourists)
    except mysql.connector.Error as e:
        return jsonify({'error': 'Database error'}), 500
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/dashboard/incidents')
def get_incidents():
    try:
        conn = get_db_connection()
        c = conn.cursor(dictionary=True)
        c.execute("SELECT * FROM incidents WHERE status='active'")
        incidents = c.fetchall()
        return jsonify(incidents)
    except mysql.connector.Error as e:
        return jsonify({'error': 'Database error'}), 500
    finally:
        if 'conn' in locals():
            conn.close()

@app.route('/api/init-zones')
def init_zones():
    try:
        conn = get_db_connection()
        c = conn.cursor()

        zones = [
            ('Border Area', 25.5, 91.5, 5000, 'high'),
            ('Dense Forest', 25.3, 91.3, 3000, 'medium'),
            ('Mountain Pass', 25.7, 91.7, 2000, 'high')
        ]

        for zone in zones:
            c.execute("INSERT IGNORE INTO geo_zones (name, lat, lng, radius, risk_level) VALUES (%s,%s,%s,%s,%s)", zone)

        conn.commit()
        return jsonify({'status': 'zones_initialized'})
    except mysql.connector.Error as e:
        return jsonify({'error': 'Database error'}), 500
    finally:
        if 'conn' in locals():
            conn.close()

# -----------------------------
# Run the app
# -----------------------------
if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)  # Hardcoded debug mode and port

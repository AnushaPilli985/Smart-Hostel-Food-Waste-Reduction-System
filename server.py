import json
import mysql.connector
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "Root",
    "database": "hostel_food"
}

def init_db():
    try:
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )
        c = conn.cursor()
        c.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        conn.commit()
        conn.close()
        
        conn = mysql.connector.connect(**DB_CONFIG)
        c = conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                sid VARCHAR(50) NOT NULL,
                name VARCHAR(100) NOT NULL,
                meal VARCHAR(50) NOT NULL,
                opinion TEXT NOT NULL,
                date VARCHAR(20) NOT NULL
            )
        """)
        conn.commit()
        conn.close()
    except mysql.connector.Error as err:
        print(f"Database error: {err}")

def load_data():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        c = conn.cursor(dictionary=True)
        c.execute("SELECT id, sid, name, meal, opinion, date FROM feedback ORDER BY id DESC")
        rows = c.fetchall()
        conn.close()
        return rows
    except mysql.connector.Error as err:
        print(f"Database error: {err}")
        return []

def save_record(sid, name, meal, opinion, date):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        c = conn.cursor()
        c.execute(
            "INSERT INTO feedback (sid, name, meal, opinion, date) VALUES (%s,%s,%s,%s,%s)",
            (sid, name, meal, opinion, date)
        )
        conn.commit()
        conn.close()
    except mysql.connector.Error as err:
        print(f"Database error: {err}")

def delete_record(record_id):
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        c = conn.cursor()
        c.execute("DELETE FROM feedback WHERE id = %s", (record_id,))
        conn.commit()
        conn.close()
    except mysql.connector.Error as err:
        print(f"Database error: {err}")

init_db()

class Server(BaseHTTPRequestHandler):

    def send_html(self, filename):
        with open(filename, "rb") as f:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(f.read())

    def send_json(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            self.send_html("index.html")

        elif path == "/student":
            self.send_html("student.html")

        elif path == "/admin":
            self.send_html("admin.html")

        elif path == "/admin/data":
            self.send_json(load_data())

    def do_POST(self):
        path = urlparse(self.path).path

        if path == "/submit":
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            save_record(data["sid"], data["name"], data["meal"], data["opinion"], data["date"])
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Saved")

        elif path == "/delete":
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            delete_record(data["id"])
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Deleted")

server = HTTPServer(("localhost", 8000), Server)
print("Server running at http://localhost:8000")
server.serve_forever()

# check_project.py - automatic checks for the whole project.
# Run with:  python check_project.py
# It only reads data and removes anything it creates while testing.
import base64
import os
import sqlite3
import sys

import cv2
import numpy as np

import config

results = []


def check(name, passed, detail=""):
    results.append(bool(passed))
    line = ("PASS  " if passed else "FAIL  ") + name
    if detail:
        line += "  (" + detail + ")"
    print(line)


def warn(name, detail=""):
    print("WARN  " + name + "  (" + detail + ")")


def open_db():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


print("=== 1. Project files ===")
needed = [
    "app.py", "config.py", "requirements.txt", "database/database.py",
    "recognition/face_detection.py", "recognition/face_encoding.py", "recognition/face_recognition.py",
    "routes/auth_routes.py", "routes/student_routes.py", "routes/face_routes.py",
    "routes/attendance_routes.py", "routes/report_routes.py", "utils/helpers.py", "utils/stats.py",
    "templates/base.html", "templates/login.html", "templates/dashboard.html",
    "templates/register_student.html", "templates/capture_face.html", "templates/take_attendance.html",
    "templates/students.html", "templates/edit_student.html", "templates/student_detail.html",
    "templates/attendance.html", "templates/reports.html", "templates/settings.html",
    "static/css/style.css",
]
bad = [f for f in needed
       if not os.path.exists(os.path.join(config.BASE_DIR, f))
       or os.path.getsize(os.path.join(config.BASE_DIR, f)) == 0]
check("All project files exist and are not empty", not bad, ", ".join(bad))

print("\n=== 2. Face models ===")
try:
    cv2.FaceDetectorYN.create(os.path.join(config.MODELS_DIR, "face_detection_yunet_2023mar.onnx"), "", (320, 320))
    cv2.FaceRecognizerSF.create(os.path.join(config.MODELS_DIR, "face_recognition_sface_2021dec.onnx"), "")
    check("YuNet and SFace models load", True)
except Exception as e:
    check("YuNet and SFace models load", False, str(e))

print("\n=== 3. Database rules ===")
conn = open_db()
tables = [r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")]
check("Tables students, attendance, admins exist", all(t in tables for t in ("students", "attendance", "admins")))
hashes = [r["password_hash"] for r in conn.execute("SELECT password_hash FROM admins")]
check("An admin exists and passwords are stored hashed", len(hashes) > 0 and all("$" in h for h in hashes))

students = conn.execute("SELECT id, roll_no, face_data_path FROM students").fetchall()
no_face = [s["roll_no"] for s in students
           if not s["face_data_path"] or not os.path.exists(os.path.join(config.BASE_DIR, s["face_data_path"]))]
if no_face:
    warn("Some students have no face data yet", ", ".join(no_face))
else:
    print("INFO  every student has face data")

if students:
    first = students[0]
    insert_att = ("INSERT INTO attendance (student_id, date, time, status) "
                  "VALUES (?, '1999-01-01', '00:00:00', 'Present')")
    try:
        conn.execute(insert_att, (first["id"],))
        try:
            conn.execute(insert_att, (first["id"],))
            check("Duplicate attendance on the same day is blocked", False, "second insert was accepted")
        except sqlite3.IntegrityError:
            check("Duplicate attendance on the same day is blocked", True)
    finally:
        conn.execute("DELETE FROM attendance WHERE date = '1999-01-01'")
        conn.commit()
    try:
        conn.execute("INSERT INTO students (roll_no, name, enrollment_no, branch, semester, section) "
                     "VALUES (?, 'Temp', 'TEMP-ENR-XYZ', 'CSE', '3', 'A')", (first["roll_no"],))
        check("Duplicate roll number is blocked", False, "second student was accepted")
        conn.execute("DELETE FROM students WHERE enrollment_no = 'TEMP-ENR-XYZ'")
        conn.commit()
    except sqlite3.IntegrityError:
        check("Duplicate roll number is blocked", True)
else:
    print("SKIP  duplicate tests need at least one registered student")
conn.close()

print("\n=== 4. Web pages and rules ===")
from app import app  # importing the app also prepares the database

app.config["TESTING"] = True
client = app.test_client()

for url in ["/dashboard", "/students", "/register-student", "/take-attendance",
            "/attendance", "/reports", "/settings"]:
    r = client.get(url)
    check("Logged out: " + url + " redirects to login",
          r.status_code == 302 and "/login" in r.headers.get("Location", ""))

check("Login page opens", client.get("/login").status_code == 200)
r = client.post("/login", data={"username": "nobody", "password": "wrong-password"})
check("Wrong password is rejected", b"Invalid username or password" in r.data)
r = client.post("/login", data={"username": "", "password": ""})
check("Empty login form is rejected", b"Please enter both" in r.data)

# Pretend to be a logged-in teacher
with client.session_transaction() as sess:
    sess["admin_id"] = 1
    sess["username"] = "tester"

pages = ["/dashboard", "/students", "/students?q=a", "/register-student", "/take-attendance",
         "/attendance", "/reports?view=daily", "/reports?view=monthly",
         "/reports?view=student", "/reports?view=export", "/settings"]
conn = open_db()
first = conn.execute("SELECT id FROM students ORDER BY id LIMIT 1").fetchone()
conn.close()
if first:
    sid = str(first["id"])
    pages += ["/students/" + sid, "/students/" + sid + "/edit", "/capture-face/" + sid]
for url in pages:
    r = client.get(url)
    check("Logged in: " + url + " opens", r.status_code == 200, "status " + str(r.status_code))

for kind in ("csv", "pdf"):
    r = client.get("/reports/export/" + kind)
    note = "file created" if r.status_code == 200 else "no records to export"
    check(kind.upper() + " export works", r.status_code in (200, 302), note)

r = client.post("/register-student", data={})
check("Empty registration form is rejected", b"Please fill in all fields" in r.data)

conn = open_db()
before = conn.execute("SELECT COUNT(*) AS c FROM attendance").fetchone()["c"]
conn.close()
ok, buffer = cv2.imencode(".jpg", np.zeros((480, 640, 3), dtype=np.uint8))
blank = "data:image/jpeg;base64," + base64.b64encode(buffer.tobytes()).decode()
data = client.post("/api/recognize", json={"image": blank}).get_json() or {}
conn = open_db()
after = conn.execute("SELECT COUNT(*) AS c FROM attendance").fetchone()["c"]
conn.close()
check("A frame with no face marks no attendance", data.get("status") == "no_face" and after == before,
      "status " + str(data.get("status")))
data = client.post("/api/recognize", json={"image": "not-an-image"}).get_json() or {}
check("A broken camera frame is handled safely", data.get("status") == "error", "status " + str(data.get("status")))

passed = sum(results)
print("\nResult: " + str(passed) + " of " + str(len(results)) + " checks passed.")
sys.exit(0 if passed == len(results) else 1)

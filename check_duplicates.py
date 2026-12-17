# check_duplicates.py - lists students and finds the same face saved under different names
import itertools
import os

import numpy as np

import config
from database.database import get_connection
from recognition.face_recognition import load_known_faces, MATCH_THRESHOLD

conn = get_connection()
students = conn.execute("SELECT id, roll_no, name, face_data_path FROM students ORDER BY id").fetchall()
conn.close()

print("Students:")
for s in students:
    ok = bool(s["face_data_path"]) and os.path.exists(os.path.join(config.BASE_DIR, s["face_data_path"]))
    print(f"  id {s['id']}  {s['roll_no']}  {s['name']}  ->  " + ("face saved" if ok else "NO FACE DATA (cannot be recognized)"))

known = load_known_faces()
print()
found = False
for a, b in itertools.combinations(known, 2):
    score = float(np.max(a["matrix"] @ b["matrix"].T))
    if score >= MATCH_THRESHOLD:
        found = True
        print(f"SAME FACE (score {score:.2f}): {a['roll_no']} {a['name']}  and  {b['roll_no']} {b['name']}")
print("No duplicate faces found." if not found else "Delete the extra student(s) from the Students page.")

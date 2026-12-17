# AI-Based Smart Attendance Management System Using Face Recognition

A web application that marks student attendance automatically by recognizing faces through a webcam.
Built as a B.Tech CSE 3rd Semester minor project with Python, Flask, OpenCV and SQLite.

## Features
- Teacher/admin login with hashed passwords
- Student registration with validation (unique roll number and enrollment number)
- Webcam face capture (10 samples per student) with a live face rectangle and status messages
- Automatic face recognition and attendance marking (date and time saved)
- Duplicate attendance on the same day is blocked
- Unknown faces and multiple faces are rejected safely
- Dashboard: total students, today's present and absent, attendance percentage, recent attendance
- Student management: search, add, edit, delete, individual attendance report
- Attendance records with filters (date, roll number, name)
- Reports: daily, monthly, student percentage; export to CSV and PDF
- Settings page to change the password

## Technology Stack
| Part | Technology |
|---|---|
| Backend | Python, Flask |
| Face detection | OpenCV YuNet |
| Face recognition | OpenCV SFace (128-number embeddings, cosine similarity) |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript, Bootstrap 5 |
| PDF export | ReportLab |

## How It Works
1. The browser opens the webcam and sends a frame to the Flask server every fraction of a second.
2. YuNet detects the face. If there is no face or more than one face, the frame is rejected.
3. SFace converts the face into 128 numbers (an embedding).
4. The embedding is compared with every registered student using cosine similarity.
5. If the best score is above the threshold in 3 frames in a row, the student is confirmed.
6. Attendance is saved as Present with the date and time, once per student per day.

## Project Structure
```
AI.2.attendence/
  app.py                  Flask entry point
  config.py               paths and settings
  check_project.py        automatic checks
  requirements.txt
  database/               database.py, attendance.db
  recognition/            face_detection.py, face_encoding.py, face_recognition.py
  routes/                 auth, student, face, attendance, report routes
  templates/              HTML pages
  static/                 css, js, images
  utils/                  helpers.py, stats.py
  models/                 YuNet and SFace .onnx files
  face_data/              saved face embeddings (one folder per student)
```

## Setup on Windows (VS Code)
1. Install Python (3.12 recommended; this project was tested on 3.14.7) and tick "Add python.exe to PATH".
2. Open the project folder in VS Code and open a terminal (Terminal > New Terminal).
3. Create and activate a virtual environment (run one command at a time):
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```
If PowerShell blocks scripts, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.
4. Install the packages:
```powershell
pip install -r requirements.txt
```
5. Download the two face models into the `models` folder:
```powershell
Invoke-WebRequest -Uri "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx" -OutFile "models\face_detection_yunet_2023mar.onnx"
Invoke-WebRequest -Uri "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx" -OutFile "models\face_recognition_sface_2021dec.onnx"
```
6. Create the database and the teacher account (you will choose a username and password):
```powershell
python -m database.database
```
7. Start the application:
```powershell
python app.py
```
8. Open http://127.0.0.1:5000 in Google Chrome and allow camera access when asked.

## How to Use
1. Log in as the teacher.
2. Register Student: fill in the details, then capture the face (10 samples).
3. Take Attendance: students stand in front of the camera one at a time.
4. Check the Dashboard, Attendance Records and Reports. Export CSV or PDF from Reports > Export.

## Automatic Checks
```powershell
python check_project.py
```

## Troubleshooting
- Strange page or "Not Found" on a page that should exist: an old server may still be running. Close extra terminals.
- Camera unavailable: allow camera permission in Chrome and close other apps that use the webcam.
- A student is not recognized: re-capture the face in good light, or lower MATCH_THRESHOLD in recognition/face_recognition.py.
- A wrong student is recognized: raise MATCH_THRESHOLD and re-capture faces in good light.

## Security Notes
- Passwords are stored as hashes. No passwords are written in the code.
- All pages except login require a logged-in teacher.
- Database queries use parameters to prevent SQL injection.
- Only face embeddings are stored, not photos.

## Limitations and Future Scope
- No liveness detection: a photo of a registered student held to the camera may be accepted.
- Works best in good lighting with one student at a time.
- Future work: blink or head-movement liveness check, multiple classes and subjects, email or SMS alerts, mobile app, cloud database.

## Author
Name: [Your Name]
Roll No: [Your Roll No]
College: [Your College]
Guide: [Guide Name]

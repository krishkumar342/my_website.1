# config.py - central settings, so paths are not repeated everywhere
import os
import secrets

# Folder where this file lives (the project root)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

DB_PATH = os.path.join(BASE_DIR, "database", "attendance.db")
FACE_DATA_DIR = os.path.join(BASE_DIR, "face_data")
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Secret key signs login sessions. Read from an environment variable if set,
# otherwise generate a random one (you stay logged in until the server restarts).
SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
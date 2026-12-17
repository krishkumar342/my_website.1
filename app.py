# app.py - the main file that starts the Flask application
from flask import Flask, render_template, redirect, url_for, session

import config
from database.database import init_db
from routes.auth_routes import auth_bp
from routes.student_routes import student_bp
from routes.face_routes import face_bp
from routes.attendance_routes import attendance_bp
from routes.report_routes import report_bp
from utils.helpers import login_required
from utils.stats import get_dashboard_stats

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY

# Make sure the database and tables exist every time the app starts
ok, message = init_db()
print(message)

# Register route groups (blueprints)
app.register_blueprint(auth_bp)
app.register_blueprint(student_bp)
app.register_blueprint(face_bp)
app.register_blueprint(attendance_bp)
app.register_blueprint(report_bp)


@app.route("/")
def index():
    if session.get("admin_id"):
        return redirect(url_for("dashboard"))
    return redirect(url_for("auth.login"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", stats=get_dashboard_stats())


if __name__ == "__main__":
    app.run(debug=True)

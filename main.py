import os
import uuid
import base64

from flask import (
    Flask, render_template,
    request, redirect,
    url_for, session, abort,
    send_from_directory
)

from geo_overlay import geo_overlay

# ----------------------------------------
# CATALYST TEMP STORAGE PATH
# ----------------------------------------
BASE_DIR = "/tmp"   # Catalyst writable path
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads/DAV")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ----------------------------------------
# APP CONFIG
# ----------------------------------------
app = Flask(__name__)
app.secret_key = "KGK_SECRET_KEY"
app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024

# ----------------------------------------
# IN-MEMORY DATABASE
# ----------------------------------------
users_db = {
    "admin": {
        "id": 1,
        "name": "Administrator",
        "username": "admin",
        "password": "admin123",
        "role": "Admin",
        "status": "Active"
    }
}

cases_db = {}
tokens_db = {}

# ----------------------------------------
# LOGIN
# ----------------------------------------
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = users_db.get(username)

        if user and user["password"] == password:
            session["user"] = username
            return redirect(url_for("dashboard"))

    return render_template("login.html")

# ----------------------------------------
# DASHBOARD
# ----------------------------------------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("dashboard.html")

# ----------------------------------------
# CREATE DAV CASE
# ----------------------------------------
@app.route("/create_case_dav", methods=["GET", "POST"])
def create_case_dav():

    link = None

    if request.method == "POST":

        case_id = request.form["case_id"]
        token = str(uuid.uuid4())

        cases_db[case_id] = {
            "case_id": case_id,
            "candidate_name": request.form["candidate_name"],
            "client_name": request.form["client_name"],
            "address": request.form["address"],
            "token": token
        }

        tokens_db[token] = case_id

        # ---- CATALYST PUBLIC URL ----
        BASE_URL = request.host_url.rstrip("/")
        link = f"{BASE_URL}/dav_login/{token}"

    return render_template(
        "create_case_dav.html",
        link=link
    )

# ----------------------------------------
# DAV LOGIN
# ----------------------------------------
@app.route("/dav_login/<token>", methods=["GET", "POST"])
def dav_login(token):

    if token not in tokens_db:
        abort(404)

    case_id = tokens_db[token]
    case = cases_db[case_id]

    if request.method == "POST":

        if (
            request.form["username"] == case_id and
            request.form["password"] == "KGK-DAV"
        ):
            session["dav_user"] = case_id
            return redirect(url_for("dav_capture"))

    return render_template(
        "dav_candidate_login.html",
        case=case
    )

# ----------------------------------------
# DAV CAPTURE
# ----------------------------------------
@app.route("/dav_capture")
def dav_capture():

    if "dav_user" not in session:
        return redirect(url_for("login"))

    case_id = session["dav_user"]
    case = cases_db[case_id]

    return render_template(
        "dav_candidate_capture.html",
        case=case
    )

# ----------------------------------------
# SUBMIT DAV
# ----------------------------------------
@app.route("/submit_dav", methods=["POST"])
def submit_dav():

    case_id = session["dav_user"]
    case = cases_db[case_id]

    lat = request.form.get("lat")
    lon = request.form.get("lon")
    address = request.form.get("address")

    folder = f"{case_id}_{case['candidate_name']}".replace(" ", "_")
    path = os.path.join(UPLOAD_FOLDER, folder)
    os.makedirs(path, exist_ok=True)

    photos = request.form.getlist("photos[]")

    if len(photos) < 3:
        return "Minimum 3 photos required"

    for i, p in enumerate(photos, 1):

        header, encoded = p.split(",")
        data = base64.b64decode(encoded)

        file_path = os.path.join(path, f"photo_{i}.png")

        with open(file_path, "wb") as f:
            f.write(data)

        geo_overlay(
            file_path,
            float(lat),
            float(lon),
            case_id,
            address
        )

    session.clear()

    return "DAV Submitted Successfully"

# ----------------------------------------
# FILE SERVE
# ----------------------------------------
@app.route('/uploads/DAV/<folder>/<file>')
def uploaded_file(folder, file):
    return send_from_directory(
        os.path.join(UPLOAD_FOLDER, folder),
        file
    )

# ----------------------------------------
# CATALYST ENTRY HANDLER
# ----------------------------------------
def handler(request, response):
    return app(request.environ, response)
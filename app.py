from flask import Flask, request, render_template, redirect, url_for, session
import os
import csv
import time
from datetime import datetime

app = Flask(__name__)
app.secret_key = "SUPER_SECRET_KEY"  # Für Sessions

# Fester NFC-Key (wie ein physischer Schlüssel)
VALID_KEY = os.environ["PUKI_KEY"]

UPLOAD_FOLDER = "uploaded_images"
CSV_FILE = "uploads.csv"


@app.route("/")
def index():
    auth_key = request.args.get("auth")
    if auth_key == VALID_KEY:
        session["logged_in"] = True
        return redirect(url_for("upload_form"))
    return "Ungültiger Login-Key", 403


@app.route("/upload_form")
def upload_form():
    if not session.get("logged_in"):
        return redirect(url_for("index"))
    return render_template("upload_form.html")


@app.route("/upload", methods=["POST"])
def upload():
    if not session.get("logged_in"):
        return redirect(url_for("index"))

    if "photo" not in request.files:
        return "Kein Foto hochgeladen", 400

    file = request.files["photo"]
    gps = request.form.get("gps", "")
    ip_address = request.remote_addr
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Ordner erstellen, falls nicht vorhanden
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    filename = f"{int(time.time())}_{file.filename}"
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    # CSV erstellen oder anhängen
    file_exists = os.path.isfile(CSV_FILE)
    with open(CSV_FILE, mode="a", newline="") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["timestamp", "ip_address", "image_path", "gps_coordinates"])
        print(gps)
        writer.writerow([timestamp, ip_address, file_path, gps])

    return "Upload erfolgreich!"


if __name__ == "__main__":
    app.run(debug=True)

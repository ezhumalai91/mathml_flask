import sys
from datetime import datetime, timedelta
import os

from flask import Flask, render_template, request, redirect, url_for, flash
import cv2
from PIL import Image
from pix2tex.cli import LatexOCR
from latex2mathml.converter import convert as latex_to_mathml

# -------------------------
# Validity check (1 month)
# -------------------------
START_DATE = datetime(2025, 8, 16)   # today
VALIDITY_DAYS = 30
EXPIRY_DATE = START_DATE + timedelta(days=VALIDITY_DAYS)

if datetime.now() > EXPIRY_DATE:
    sys.exit(f"⛔ Script expired! Valid only until {EXPIRY_DATE.strftime('%Y-%m-%d')}.")

# -------------------------
# Flask setup
# -------------------------
app = Flask(__name__)
app.secret_key = "mathml_secret"
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Load OCR model once
ocr_model = LatexOCR()

def extract_equation(image_path):
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise ValueError("Could not read image.")
    pil_img = Image.fromarray(img)

    # One-shot OCR for whole image
    latex = ocr_model(pil_img)
    mathml = latex_to_mathml(latex)

    return latex, mathml

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "file" not in request.files:
            flash("No file uploaded!")
            return redirect(url_for("index"))

        file = request.files["file"]
        if file.filename == "":
            flash("No file selected!")
            return redirect(url_for("index"))

        # Save file
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
        file.save(filepath)

        try:
            latex, mathml = extract_equation(filepath)
            return render_template("index.html", latex=latex, mathml=mathml)
        except Exception as e:
            flash(str(e))
            return redirect(url_for("index"))

    return render_template("index.html", latex=None, mathml=None)

if __name__ == "__main__":
    app.run(debug=True)

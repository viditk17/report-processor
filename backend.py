from flask import Flask, request, send_file, render_template
import pandas as pd
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FILE = "processed_output.xlsx"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/process", methods=["POST"])
def process_file():
    file = request.files["file"]
    filename = secure_filename(file.filename)
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)

    # Load CSV
    df = pd.read_csv(filepath)
    df.columns = df.columns.str.strip()

    # Apply Conditions
    condition = (
        (df["CN_PKG"] == df["SCAN_NO_OF_BOX"]) &
        (df["BAR_LOAD_BRANCH_CODE"] == df["STICKER_PRINT"]) &
        (df["FOC_CN_PKG"] > 0)
    )

    mistake_df = df[condition].copy()

    # Write Excel Output
    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="ORIGINAL", index=False)
        mistake_df.to_excel(writer, sheet_name="MISTAKE", index=False)

    return send_file(OUTPUT_FILE, as_attachment=True)

# ⭐ IMPORTANT: These 2 lines MUST NOT be indented
if __name__ == "__main__":
    app.run(debug=True)

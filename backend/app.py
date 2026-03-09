from pathlib import Path

from flask import Flask, jsonify, request
from flask_cors import CORS

from rename_naukri_pdfs import rename_pdfs

app = Flask(__name__)

# Allow common local origins; include "null" for file:// testing.
CORS(
    app,
    resources={r"/*": {"origins": ["http://localhost:8000", "http://localhost:5000", "null"]}},
)

SOURCE_DIR = Path("app")  # folder where uploaded PDFs are stored
# Save renamed PDFs to the requested absolute folder.
OUTPUT_DIR = Path(r"C:\Users\SwathiPotula\Downloads\output_pdfs")


@app.post("/upload")
def upload():
    files = request.files.getlist("files")
    for f in files:
        if f.filename.lower().endswith(".pdf"):
            # Ensure source directory exists before saving files.
            SOURCE_DIR.mkdir(parents=True, exist_ok=True)
            f.save(SOURCE_DIR / f.filename)
    return jsonify({"status": "ok"})


@app.post("/rename-naukri-pdfs")
def run_rename():
    rename_pdfs(SOURCE_DIR, OUTPUT_DIR)
    return jsonify({"status": "done"})


if __name__ == "__main__":
    app.run(port=5000, debug=True)


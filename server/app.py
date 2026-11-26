
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    abort,
    url_for
)

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from PIL import Image, UnidentifiedImageError
from io import BytesIO

# ==========================================
# FLASK SERVER CONFIGURATION
# ==========================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent

UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"

UPLOAD_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)

# Maximum upload size: 5 MB
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


# ==========================================
# HOMEPAGE - SCREENSHOT GALLERY
# ==========================================

@app.route("/")
def index():

    screenshots = sorted(
        [
            file.name
            for file in UPLOAD_FOLDER.glob("*.png")
        ],
        reverse=True
    )

    return render_template(
        "index.html",
        screenshots=screenshots
    )


# ==========================================
# RECEIVE SCREENSHOTS
# ==========================================

@app.route("/upload", methods=["POST"])
def upload():

    screenshot = request.files.get("screenshot")

    if screenshot is None:
        abort(400, "No screenshot provided")

    data = screenshot.read()

    if not data:
        abort(400, "Empty screenshot")

    # Validate PNG image
    try:
        with Image.open(BytesIO(data)) as image:

            if image.format != "PNG":
                abort(400, "Only PNG images are allowed")

            image.verify()

    except (UnidentifiedImageError, OSError, ValueError):
        abort(400, "Invalid image file")

    # Generate unique filename
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    filename = (
        f"screenshot_{timestamp}_"
        f"{uuid4().hex[:8]}.png"
    )

    filepath = UPLOAD_FOLDER / filename

    # Save screenshot
    filepath.write_bytes(data)

    print("[SERVER] Screenshot received:", filename)

    return redirect(url_for("index"), code=303)


# ==========================================
# START FLASK SERVER
# ==========================================

if __name__ == "__main__":

    print("[SERVER] Starting Flask server...")
    print("[SERVER] Screenshot gallery available at:")
    print("http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )

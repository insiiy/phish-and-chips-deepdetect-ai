from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
import json
import uuid

app = Flask(__name__)

UPLOAD_FOLDER = Path("private_uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {".json"}

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

def allowed_file(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS

@app.route('/api/v1/models/upload', methods=['POST'])
def upload_model():

    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']

    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    # FIX 1: Check the allowed file extension.
    if not allowed_file(file.filename):
        return jsonify({"error": "File type not allowed"}), 400

    # FIX 2: Read and validate the file as JSON.
    try:
        data = json.loads(file.read())

        # FIX 3: Validate the expected model structure.
        if not isinstance(data, dict):
            return jsonify({"error": "Invalid model format"}), 400

        if "model_name" not in data:
            return jsonify({"error": "Missing model name"}), 400

    except (ValueError, UnicodeDecodeError):
        return jsonify({"error": "Invalid JSON file"}), 400

    # FIX 4: Generate a random server-side filename.
    safe_name = secure_filename(str(uuid.uuid4()) + ".json")

    # FIX 5: Store outside the public web directory.
    destination = UPLOAD_FOLDER / safe_name

    destination.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    return jsonify({
        "message": "Model uploaded successfully",
        "filename": safe_name
    }), 201

if __name__ == '__main__':
    app.run(debug=False)

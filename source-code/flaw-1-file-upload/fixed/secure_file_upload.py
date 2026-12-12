import os
import struct
import uuid
from pathlib import Path

from flask import Flask, jsonify, request
from safetensors.numpy import load_file
from werkzeug.utils import secure_filename

app = Flask(__name__)

# DEFENSE 1: Enforce maximum payload size (e.g., 10 MB) to prevent DoS
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024
UPLOAD_FOLDER = Path("private_uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)


def is_valid_safetensors_magic(file_stream) -> bool:
    """ DEFENSE 2: Magic-number / Structural Header Validation. Safetensors files start with an 8-byte unsigned little-endian integer (N) representing the size of the JSON header, followed immediately by '{'. """
    header_size_bytes = file_stream.read(8)
    if len(header_size_bytes) < 8:
        return False

    header_size = struct.unpack("<Q", header_size_bytes)[0]

    # Sanity check: header shouldn't exceed 10MB or be 0
    if header_size == 0 or header_size > 10 * 1024 * 1024:
        return False

    first_char = file_stream.read(1)
    file_stream.seek(0)  # Reset stream pointer for subsequent reading

    return first_char == b"{"


@app.route("/api/v1/models/upload", methods=["POST"])
def upload_model_secure():
    if "model_file" not in request.files:
        return jsonify({"error": "No model_file part in request"}), 400

    file = request.files["model_file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    # DEFENSE 3: Validate file signature/magic bytes regardless of file extension
    # Even if the user uploads 'my_model.custom' or 'weights.bin', its binary structure must match.
    if not is_valid_safetensors_magic(file.stream):
        return jsonify(
            {"error": "Invalid file signature. File is not a valid Safetensors model."}
        ), 415

    # DEFENSE 4: Neutralize filename & prevent Path Traversal using UUIDs
    original_name = secure_filename(file.filename)
    safe_filename = f"{uuid.uuid4().hex}_{original_name}"
    filepath = os.path.join(UPLOAD_FOLDER, safe_filename)

    file.save(filepath)

    # DEFENSE 5: Use a data-only deserialization format (safetensors)
    # Unlike pickle.load(), safetensors only parses raw tensor buffers and JSON metadata.
    # It contains no opcodes and cannot execute arbitrary Python functions.
    tensors = load_file(filepath)

    # Optional: Validate expected model layer keys for DeepDetectAI
    if "detector.weight" not in tensors:
        os.remove(filepath)
        return jsonify(
            {"error": "Model schema mismatch: missing 'detector.weight'"}
        ), 400

    return jsonify(
        {
            "status": "success",
            "message": "Model verified and safely loaded.",
            "stored_as": safe_filename,
            "loaded_layers": list(tensors.keys()),
        }
    ), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=6001, debug=False)

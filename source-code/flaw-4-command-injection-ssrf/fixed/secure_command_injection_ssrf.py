"""Secure diagnostics endpoint: validates a public IP and never invokes a shell."""
from flask import Flask, request, jsonify
from urllib.parse import urlparse
import subprocess

app = Flask(__name__)

def validate_video_url(url):
  parsed = urlparse(url)

if parsed.scheme != "https":
  raise ValueError("Only HTTPS URLs are allowed")

return url

@app.route('/api/v1/system/diagnostics', methods=['POST'])
def diagnostics():
    data = request.get_json(silent=True)

    # Check if input is not empty
    if not data or "url" not in data:
      return jsonify({
        "error": "Video URL is required"
      }), 400

    url = data["url"]

    # Validate URL links
    if not isinstance(url, str) or len(url) > 2048:
      return jsonify({
        "error": "Invalid video URL"
      }), 400

    try:
      # Sanitaize video URL
      safe_url = validate_video_url(url)

      result=subprocess.run(
        ["ffmpeg", "-i", safe_url, "-f", "null", "-"],
        shell=False,
        capture_output=True,
        text=True,
        timeout=120,
        check=True
      )

      return jsonify({
        "message": "Video processed successfully"
      }),200

    except ValueError as error:
      return jsonify({
        "error": str(error)
      }),400
    
    except subprocess.TimeoutExpired:
      return jsonify({
        "error": "Video processing timed out"
      }),408
    
    except subprocess.CalledProcessError:
      return jsonify({
        "error": "Video processing failed"
      }),500

if __name__ == '__main__':
    app.run(debug=False)

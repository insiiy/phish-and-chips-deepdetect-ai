"""Secure diagnostics endpoint: validates a public IP and never invokes a shell."""
from flask import Flask, request, jsonify
import ipaddress
import subprocess

app = Flask(__name__)

@app.route('/api/v1/system/diagnostics', methods=['POST'])
def diagnostics():
    data = request.get_json(silent=True) or {}
    hostname = data.get('hostname', '')

    # FIX 1: Accept only a literal IP address; reject shell metacharacters and hostnames.
    if not isinstance(hostname, str):
        return jsonify({"error": "Invalid IP address"}), 400
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    # FIX 2: Prevent diagnostics against private, loopback and link-local destinations.
    if not address.is_global:
        return jsonify({"error": "Destination not allowed"}), 403

    try:
        # FIX 3: Pass a fixed argument list. shell=False prevents shell interpretation.
        result = subprocess.run(
            ["ping", "-c", "1", str(address)],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False,
        )
        return jsonify({
            "message": "Diagnostic completed",
            "success": result.returncode == 0,
        }), 200
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Diagnostic timeout"}), 504
    except OSError:
        app.logger.exception("Diagnostic command failed")
        return jsonify({"error": "Diagnostic unavailable"}), 500

if __name__ == '__main__':
    app.run(debug=False)

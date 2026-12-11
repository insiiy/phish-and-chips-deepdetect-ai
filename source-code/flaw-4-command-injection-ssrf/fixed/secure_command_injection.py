from flask import Flask, request, jsonify
import subprocess
import ipaddress

app = Flask(__name__)

@app.route('/api/v1/system/diagnostics', methods=['POST'])
def diagnostics():

    hostname = request.json.get('hostname', '')

    # FIX 1: Validate input using an IP address parser.
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        return jsonify({"error": "Invalid IP address"}), 400

    # FIX 2: Restrict diagnostics to approved public addresses.
    if not address.is_global:
        return jsonify({"error": "Destination not allowed"}), 403

    try:
        # FIX 3: Use an argument list instead of shell commands.
        # shell=False prevents shell interpretation.
        result = subprocess.run(
            ["ping", "-c", "1", str(address)],
            capture_output=True,
            text=True,
            timeout=5,
            shell=False,
            check=False
        )

        return jsonify({
            "message": "Diagnostic completed",
            "success": result.returncode == 0
        }), 200

    except subprocess.TimeoutExpired:
        return jsonify({"error": "Diagnostic timeout"}), 504

if __name__ == '__main__':
    app.run(debug=False)

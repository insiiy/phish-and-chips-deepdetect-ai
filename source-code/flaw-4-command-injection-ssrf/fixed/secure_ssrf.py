from flask import Flask, request, jsonify
from urllib.parse import urlparse
import requests
import ipaddress
import socket

app = Flask(__name__)

# FIX 1: Only allow trusted domains.
ALLOWED_HOSTS = {
    "media.example.com",
    "cdn.example.com"
}

def validate_url(url):

    parsed = urlparse(url)

    # FIX 2: Require HTTPS.
    if parsed.scheme != "https":
        return False

    # FIX 3: Check the hostname against the allowlist.
    hostname = (parsed.hostname or "").lower()

    if hostname not in ALLOWED_HOSTS:
        return False

    # FIX 4: Resolve and check all destination IP addresses.
    try:
        addresses = socket.getaddrinfo(
            hostname, 443, type=socket.SOCK_STREAM
        )

        for address in addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

    except (OSError, ValueError):
        return False

    return True


@app.route('/api/v1/media/fetch', methods=['POST'])
def fetch_media():

    url = request.json.get('url', '')

    if not validate_url(url):
        return jsonify({"error": "URL not allowed"}), 403

    try:
        # FIX 5: Disable redirects and apply a timeout.
        response = requests.get(
            url,
            timeout=(3, 5),
            allow_redirects=False,
            stream=True
        )

        if response.status_code in (301, 302, 303, 307, 308):
            return jsonify({"error": "Redirect not allowed"}), 403

        response.raise_for_status()

        return jsonify({
            "message": "External resource fetched successfully"
        }), 200

    except requests.RequestException:
        return jsonify({"error": "Unable to fetch resource"}), 502

if __name__ == '__main__':
    app.run(debug=False)

"""Secure media fetch endpoint. The request URL is validated against an exact host allow-list. DNS answers are checked and the HTTPS connection is pinned to one validated public IP address, so a second DNS lookup cannot redirect the connection to an internal address. """
from flask import Flask, request, jsonify
from urllib.parse import urlsplit
import http.client
import ipaddress
import socket
import ssl

app = Flask(__name__)

ALLOWED_HOSTS = {"media.example.com", "cdn.example.com"}
MAX_RESPONSE_BYTES = 2 * 1024 * 1024


def validate_and_resolve_url(url):
    """Return (hostname, request_target, public_ip) or None."""
    if not isinstance(url, str) or not url or len(url) > 2048:
        return None

    try:
        parsed = urlsplit(url)
        hostname = (parsed.hostname or "").lower().rstrip(".")
        port = parsed.port
    except ValueError:
        return None

    # Require a plain HTTPS URL on the standard port, with no user-info or fragment.
    if parsed.scheme.lower() != "https" or port not in (None, 443):
        return None
    if parsed.username is not None or parsed.password is not None or parsed.fragment:
        return None
    if hostname not in ALLOWED_HOSTS:
        return None

    # Build only the origin-relative request target; never pass the submitted URL to an HTTP client.
    path = parsed.path or "/"
    if not path.startswith("/") or "\\r" in path or "\\n" in path:
        return None
    target = path
    if parsed.query:
        target += "?" + parsed.query

    try:
        answers = socket.getaddrinfo(hostname, 443, type=socket.SOCK_STREAM)
        public_ips = []
        for answer in answers:
            ip = ipaddress.ip_address(answer[4][0])
            # Reject the hostname if ANY returned address is non-public.
            if not ip.is_global:
                return None
            public_ips.append(str(ip))
        if not public_ips:
            return None
    except (OSError, ValueError):
        return None

    # Pin the connection to a validated address to prevent DNS rebinding.
    return hostname, target, public_ips[0]


class PinnedHTTPSConnection(http.client.HTTPSConnection):
    """HTTPS connection that connects to a validated IP but verifies host TLS identity."""
    def __init__(self, hostname, ip_address, timeout=5):
        super().__init__(hostname, port=443, timeout=timeout, context=ssl.create_default_context())
        self.pinned_ip_address = ip_address

    def connect(self):
        raw_socket = socket.create_connection(
            (self.pinned_ip_address, self.port), timeout=self.timeout
        )
        self.sock = self._context.wrap_socket(raw_socket, server_hostname=self.host)


@app.route('/api/v1/media/fetch', methods=['POST'])
def fetch_media():
    data = request.get_json(silent=True) or {}
    url = data.get('url')
    validated = validate_and_resolve_url(url)
    if validated is None:
        return jsonify({"error": "URL not allowed"}), 403

    hostname, target, pinned_ip = validated
    connection = None
    try:
        connection = PinnedHTTPSConnection(hostname, pinned_ip, timeout=5)
        connection.request("GET", target, headers={"Host": hostname, "Connection": "close"})
        response = connection.getresponse()

        # Redirects are not followed; each new destination would require fresh validation.
        if response.status in (301, 302, 303, 307, 308):
            return jsonify({"error": "Redirect not allowed"}), 403

        if response.status < 200 or response.status >= 300:
            return jsonify({"error": "Unable to fetch resource"}), 502

        # Read a bounded response to avoid unbounded memory use.
        content = response.read(MAX_RESPONSE_BYTES + 1)
        if len(content) > MAX_RESPONSE_BYTES:
            return jsonify({"error": "Resource too large"}), 413

        return jsonify({
            "message": "External resource fetched successfully",
            "bytes_received": len(content)
        }), 200
    except (OSError, ssl.SSLError, http.client.HTTPException, TimeoutError):
        # Do not expose exception details, internal addresses or stack traces.
        app.logger.exception("Media fetch failed")
        return jsonify({"error": "Unable to fetch resource"}), 502
    finally:
        if connection is not None:
            connection.close()


if __name__ == '__main__':
    app.run(debug=False)

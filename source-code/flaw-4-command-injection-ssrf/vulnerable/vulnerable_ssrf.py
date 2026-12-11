from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route('/api/v1/media/fetch', methods=['POST'])
def fetch_media():

    url = request.json.get('url')

    # VULNERABILITY:
    # The application accepts a user-controlled URL.
    # It does not check whether the destination is trusted.
    response = requests.get(url)

    return jsonify({
        "status": "success",
        "content": response.text
    })

if __name__ == '__main__':
    app.run(debug=False)

from flask import Flask, request, jsonify
import pickle

app = Flask(__name__)

@app.route('/api/v1/models/upload', methods=['POST'])
def upload_model():

    file = request.files['file']

    # VULNERABILITY 1:
    # No file extension or content validation.
    # Any uploaded file is accepted.

    file_data = file.read()

    # VULNERABILITY 2:
    # Untrusted uploaded data is deserialized using pickle.
    # This may execute malicious code during deserialization.
    model = pickle.loads(file_data)

    return jsonify({
        "message": "Model uploaded successfully"
    })

if __name__ == '__main__':
    app.run(debug=False)

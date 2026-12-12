from flask import Flask, request, jsonify
import pickle

app = Flask(__name__)
UPLOAD_FOLDER = Path("private_uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

@app.route('/api/v1/models/upload', methods=['POST'])
def upload_model():

    file = request.files['file']

    # VULNERABILITY :
    # Untrusted uploaded data is deserialized using pickle.
    # This may execute malicious code during deserialization.
    model = pickle.loads(file_data.stream)

    return jsonify({
        "message": "Model uploaded successfully"
    })

if __name__ == '__main__':
    app.run(debug=False)

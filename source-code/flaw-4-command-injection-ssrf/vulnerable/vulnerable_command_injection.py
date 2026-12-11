from flask import Flask, request, jsonify
import os

app = Flask(__name__)

@app.route('/api/v1/system/diagnostics', methods=['POST'])
def diagnostics():

    hostname = request.json.get('hostname')

    # VULNERABILITY:
    # User input is directly included in an OS command.
    # shell=True allows shell interpretation of the command.
    os.system("ping -c 1 " + hostname)

    return jsonify({
        "message": "Diagnostic completed"
    })

if __name__ == '__main__':
    app.run(debug=False)

from flask import Flask, request, jsonify
import subprocess

app = Flask(__name__)

@app.route('/api/v1/system/diagnostics', methods=['POST'])
def diagnostics():

    url = request.json.get('url')

    # VULNERABILITY:
    # User input is directly included in an OS command.
    # shell=True allows shell interpretation of the command.
    subprocess.run(
        ['ffmpeg','-i',url],
        shell=True
    )
    
    return jsonify({
        "message": "Diagnostic completed"
    })

if __name__ == '__main__':
    app.run(debug=False)

@app.route('/api/v1/forensics/report/<int:report_id>')
def get_report(report_id):

    report = Report.query.get(report_id)

    if report:
        return jsonify(report.to_dict())

    return jsonify({"error": "Report not found"}), 404

@app.route('/api/v1/forensics/report/<int:report_id>')
@login_required
def get_report(report_id):

    report = Report.query.get(report_id)

    if not report:
        return jsonify({"error": "Report not found"}), 404

    if report.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    return jsonify(report.to_dict()), 200

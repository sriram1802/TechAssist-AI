import json
from io import BytesIO
import os
import re
import secrets
from collections import Counter
from pathlib import Path

from flask import Flask, abort, flash, redirect, render_template, request, send_file, url_for
from werkzeug.utils import secure_filename

from analyzer.ai_analyzer import analyze_with_ai
from analyzer.error_detector import detect_error
from analyzer.log_parser import parse_log_file
from analyzer.root_cause import analyze_error
from database.db import get_incidents, init_db, save_incident

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32)
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
REPORT_FOLDER = UPLOAD_FOLDER / ".reports"
ALLOWED_EXTENSIONS = {"log", "txt"}
UPLOAD_FOLDER.mkdir(exist_ok=True)
REPORT_FOLDER.mkdir(exist_ok=True)
app.config.update(UPLOAD_FOLDER=UPLOAD_FOLDER, MAX_CONTENT_LENGTH=5 * 1024 *  1024)
init_db()

SEVERITIES = ("Information", "Warning", "Error", "Critical")


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def dashboard_context(results=None, filename=None, ai_result=None):
    results = results or []
    counts = Counter(item["level"] for item in results)
    stats = {level: counts.get(level, 0) for level in SEVERITIES}
    query = request.args.get("q", "").strip()
    severity = request.args.get("severity", "All")
    if severity not in ("All", *SEVERITIES):
        severity = "All"
    incidents = get_incidents(search=query, severity=severity)
    return dict(results=results, filename=filename, ai_result=ai_result, stats=stats,
                incidents=incidents, search_query=query, selected_severity=severity,
                severities=SEVERITIES)


@app.route("/", methods=["GET", "POST"])
def index():
    results, filename, ai_result = [], None, None
    if request.method == "POST":
        uploaded = request.files.get("logfile")
        if not uploaded or uploaded.filename == "":
            flash("Choose a .log or .txt file first.")
        elif not allowed_file(uploaded.filename):
            flash("Only .log and .txt files are supported.")
        else:
            filename = secure_filename(uploaded.filename)
            if not filename:
                flash("Invalid filename.")
            else:
                path = app.config["UPLOAD_FOLDER"] / filename
                uploaded.save(path)
                entries = parse_log_file(path)
                for entry in entries:
                    level = detect_error(entry)
                    analysis = analyze_error(entry) if level in {"Error", "Critical"} else None
                    results.append({"log": entry, "level": level, "analysis": analysis})
                    if analysis:
                        save_incident(entry, level, analysis["problem"], analysis["cause"], analysis["solution"])
                ai_result = analyze_with_ai("\n".join(entries)) if entries else {
                    "status": "unavailable", "message": "No readable log entries were found.", "sections": {}}
                if results:
                    report_id = secrets.token_urlsafe(24)
                    report = {"filename": filename, "results": results, "ai_result": ai_result}
                    (REPORT_FOLDER / f"{report_id}.json").write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
                    # Make a one-time download link available on the result page.
                    return render_template("index.html", **dashboard_context(results, filename, ai_result), report_id=report_id)
    return render_template("index.html", **dashboard_context(results, filename, ai_result), report_id=None)


@app.get("/report/<report_id>")
def download_report(report_id):
    if not re.fullmatch(r"[A-Za-z0-9_-]{20,80}", report_id):
        abort(404)
    path = REPORT_FOLDER / f"{report_id}.json"
    if not path.is_file():
        abort(404)
    data = json.loads(path.read_text(encoding="utf-8"))
    lines = ["TECHASSIST AI — LOG ANALYSIS REPORT", "=" * 38, f"Source file: {data['filename']}", "",
             "LOG ENTRIES AND RULE-BASED ANALYSIS", "-" * 38]
    for item in data["results"]:
        lines.extend([f"[{item['level']}] {item['log']}"])
        if item["analysis"]:
            a = item["analysis"]
            lines.extend([f"  Problem: {a['problem']}", f"  Possible cause: {a['cause']}", f"  Suggested action: {a['solution']}"])
        else:
            lines.append("  Rule-based analysis: No error analysis needed.")
        lines.append("")
    lines.extend(["GEMINI AI ANALYSIS", "-" * 38])
    ai = data.get("ai_result") or {}
    if ai.get("status") == "success":
        for title in ("Problem", "Root Cause", "Suggested Solution", "Prevention"):
            lines.extend([f"{title}: {ai.get('sections', {}).get(title, 'Not provided')}", ""])
        lines.append("Evidence note: Confirmed evidence comes from the uploaded log entries. Root causes are AI-generated possibilities unless explicitly stated in the logs.")
    else:
        lines.append(ai.get("message", "AI analysis unavailable."))
    report_file = BytesIO("\n".join(lines).encode("utf-8"))
    return send_file(report_file, as_attachment=True, download_name=f"{Path(data['filename']).stem}-analysis-report.txt", mimetype="text/plain; charset=utf-8")


@app.errorhandler(413)
def file_too_large(error):
    flash("File is too large. Maximum upload size is 5 MB.")
    return render_template("index.html", **dashboard_context(), report_id=None), 413


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "0") == "1")

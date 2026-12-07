from flask import Flask, render_template, send_from_directory
from checks import run_all_checks, save_log

app = Flask(__name__)
@app.route("/images/<path:filename>")

def serve_image(filename):
    return send_from_directory(app.static_folder, f"images/{filename}")

@app.route("/style.css")
def style_css():
    return send_from_directory(app.static_folder, "style.css")

@app.route("/")
def dashboard():
    report = run_all_checks()
    save_log(report)

    return render_template(
        "dashboard.html",
        report=report
    )

@app.route("/api/health")
def health_api():
    report = run_all_checks()
    save_log(report)
    return report

if __name__ == "__main__":
    app.run(host="127.0.0.0", port=5050)

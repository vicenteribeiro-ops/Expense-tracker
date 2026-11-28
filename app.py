from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
    static_url_path="/static",
)

app.config["UPLOAD_FOLDER"] = str(BASE_DIR / "uploads")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB upload limit

app.config["SECRET_KEY"] = "dev-only-change-me"

Path(app.config["UPLOAD_FOLDER"]).mkdir(exist_ok=True)



# Page routes

@app.route("/")
def index():
    """Homepage / welcome page."""
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    """Dashboard with summary cards, charts and recent transactions."""
    return render_template("dashboard.html")


@app.route("/transactions")
def transactions():
    """Transactions page.

    There is no dedicated transactions template yet, so this reuses the
    dashboard (which contains the transactions table) for now.
    """
    return render_template("dashboard.html")


@app.route("/upload", methods=["GET", "POST"])
def upload():
    """Show the upload form (GET) or receive a CSV submission (POST)."""
    if request.method == "POST":
    
       
        if "file" not in request.files:
            abort(400, description="No file part in the request.")

        file = request.files["file"]
        if file.filename == "":
            abort(400, description="No file selected.")

      
        return redirect(url_for("dashboard"))

    return render_template("upload.html")



# Health check

@app.route("/health")
def health():
    """Confirm the server is running."""
    return {"status": "ok", "message": "Expensalyze server is running."}



# Error handling

def _error_page(code, title, message):
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{code} | Expensalyze</title>
    <link rel="stylesheet" href="{url_for('static', filename='css/style.css')}">
</head>
<body style="font-family: system-ui, sans-serif; text-align: center; padding: 4rem 1rem;">
    <h1>{code} &ndash; {title}</h1>
    <p>{message}</p>
    <p><a href="{url_for('index')}">&larr; Back to home</a></p>
</body>
</html>"""
    return html, code


@app.errorhandler(400)
def bad_request(error):
    return _error_page(400, "Bad request", error.description)


@app.errorhandler(404)
def not_found(error):
    return _error_page(404, "Page not found", "The page you requested does not exist.")


@app.errorhandler(405)
def method_not_allowed(error):
    return _error_page(405, "Method not allowed", "That action is not allowed on this page.")


@app.errorhandler(413)
def file_too_large(error):
    return _error_page(413, "File too large", "Uploads are limited to 5 MB.")


@app.errorhandler(500)
def server_error(error):
    return _error_page(500, "Server error", "Something went wrong on our side.")


if __name__ == "__main__":
    app.run(debug=True)
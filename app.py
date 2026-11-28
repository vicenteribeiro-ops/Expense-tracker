import csv
import uuid
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
ALLOWED_EXTENSIONS = {"csv"}
REQUIRED_COLUMNS = {"date", "description", "amount"}

app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
    static_url_path="/static",
)

app.config["UPLOAD_FOLDER"] = BASE_DIR / "uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB
app.config["SECRET_KEY"] = "dev-only-change-me"  # use an env var in production

app.config["UPLOAD_FOLDER"].mkdir(exist_ok=True)



# Helpers

def allowed_file(filename):
    """Only .csv files are accepted."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def read_transactions(path):
    """Read a CSV into a list of dicts. Raises ValueError for unusable files.

    Basic parsing only: rows with a bad amount are skipped.
    """
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                raise ValueError("The CSV file is empty.")

            columns = {name.strip().lower(): name for name in reader.fieldnames}
            missing = REQUIRED_COLUMNS - set(columns)
            if missing:
                names = ", ".join(sorted(c.title() for c in missing))
                raise ValueError(f"Missing required column(s): {names}.")

            transactions = []
            for row in reader:
                try:
                    amount = float(str(row[columns["amount"]]).replace(",", "").replace("$", ""))
                except (TypeError, ValueError):
                    continue
                transactions.append(
                    {
                        "date": (row[columns["date"]] or "").strip(),
                        "description": (row[columns["description"]] or "").strip() or "No description",
                        "category": "Uncategorized",  # real categories in Milestone 5
                        "amount": amount,
                    }
                )
    except UnicodeDecodeError:
        raise ValueError("The file could not be read. Please upload a valid CSV.")
    except csv.Error:
        raise ValueError("The file is not a valid CSV.")

    return sorted(transactions, key=lambda t: t["date"], reverse=True)


def current_transactions():
    """Transactions from the most recent upload, or [] if none/unreadable."""
    filename = session.get("uploaded_file")
    if not filename:
        return []
    path = app.config["UPLOAD_FOLDER"] / filename
    if not path.exists():
        return []
    try:
        return read_transactions(path)
    except ValueError:
        return []


def basic_summary(transactions):
    """Simple totals (temporary - replaced by Pandas in Milestone 5)."""
    spending = -sum(t["amount"] for t in transactions if t["amount"] < 0)
    income = sum(t["amount"] for t in transactions if t["amount"] > 0)
    return {
        "total_spending": spending,
        "total_income": income,
        "net_cash_flow": income - spending,
    }



# Page routes

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    transactions = current_transactions()
    return render_template(
        "dashboard.html",
        summary=basic_summary(transactions),
        transactions=transactions[:10],
        categories=[],  # populated in Milestone 5/7
        uploaded_filename=session.get("original_filename"),
    )


@app.route("/transactions")
def transactions():
    transactions = current_transactions()
    return render_template(
        "dashboard.html",
        summary=basic_summary(transactions),
        transactions=transactions,
        categories=[],
        uploaded_filename=session.get("original_filename"),
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files.get("file")

        if file is None or file.filename == "":
            flash("Please select a CSV file to upload.", "error")
            return redirect(url_for("upload"))

        if not allowed_file(file.filename):
            flash("Invalid file type. Only .csv files are allowed.", "error")
            return redirect(url_for("upload"))

        original_name = secure_filename(file.filename) or "transactions.csv"
        saved_name = f"{uuid.uuid4().hex}_{original_name}"
        saved_path = app.config["UPLOAD_FOLDER"] / saved_name
        file.save(saved_path)

        try:
            parsed = read_transactions(saved_path)
        except ValueError as error:
            saved_path.unlink(missing_ok=True)
            flash(str(error), "error")
            return redirect(url_for("upload"))

        # Remove the previous upload so the folder doesn't fill up.
        old = session.get("uploaded_file")
        if old:
            (app.config["UPLOAD_FOLDER"] / old).unlink(missing_ok=True)

        session["uploaded_file"] = saved_name
        session["original_filename"] = original_name
        flash(f"Uploaded {original_name}: {len(parsed)} transactions loaded.", "success")
        return redirect(url_for("dashboard"))

    return render_template("upload.html")


@app.route("/health")
def health():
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
    flash("File too large. Uploads are limited to 5 MB.", "error")
    return redirect(url_for("upload"))


@app.errorhandler(500)
def server_error(error):
    return _error_page(500, "Server error", "Something went wrong on our side.")


if __name__ == "__main__":
    app.run(debug=True)
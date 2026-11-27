# Expensalyze

Expensalyze is a web application for analyzing personal or household expenses. Users upload CSV files of transactions, the app processes the data, and it presents summaries and charts on a dashboard.

## Technology stack

- **Python** — application language
- **Flask** — web framework and routing
- **pandas** — CSV loading and data processing
- **matplotlib** — chart generation

## Project structure

```
expensalyze/
├── app.py                 # Flask application entry point
├── requirements.txt       # Python dependencies
├── templates/             # HTML templates
├── static/                # CSS, images, and generated charts
├── services/              # Data processing and visualization
├── tests/                 # Automated tests
└── uploads/               # Uploaded CSV files (not committed)
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Then run the Flask app (once `app.py` is implemented):

```bash
python app.py
```

# Expense Tracker

A web application that allows users to upload CSV files of their bank statements, parse transaction data, and visualize spending trends across periods of time.

---

## Features

- **CSV Import:** Easily upload bank statement exports in standard CSV formats.
- **Data Parsing & Categorization:** Automatically processes transaction rows (date, description, amount) for clean tracking.
- **Spending Analytics & Trends:** Visualize spending trends across desired time periods.
- **Interactive Dashboards:** Clear charts and summaries to help monitor finances.  

---

## Tech Stack

- **Frontend:** HTML, CSS
- **Backend:** Python, Flask
- **Data Processing:** Pandas, Matplotlib

---

## Getting Started

Follow these instructions to set up and run the project locally on your machine.

### Prerequisites

Make sure you have the following installed:
- **Python 3.8+** (Download from [python.org](https://www.python.org/))
- **Git** (For cloning and version control)
- **pip** (Python package manager, usually comes with Python)

### Installation & Running

1. **Clone the repository:**
   bash
   git clone https://github.com/vicenteribeiro-ops/Expense-tracker.git 
   cd Expense-tracker

2. **Create a virtual environment (Recommended):**
   ```bash
   python -m venv venv
   # On macOS/Linux:
   source venv/bin/activate
   # On Windows:
   venv\Scripts\activate

3. **Install dependencies:**
   pip install -r requirements.txt

4. **Run the application**:
   python app.py

5. **Access the app:**
   Open your browser and navigate to http://localhost:5000.

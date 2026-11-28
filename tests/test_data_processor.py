import re

import pandas as pd


REQUIRED_COLUMNS = ["Date", "Description", "Amount"]

CATEGORY_KEYWORDS = {
    "Food and Dining": [
        "starbucks", "dunkin", "mcdonald", "chipotle", "restaurant", "cafe",
        "coffee", "pizza", "burger", "doordash", "grubhub", "uber eats",
        "bakery", "diner", "sushi", "taco",
    ],
    "Groceries": [
        "grocery", "supermarket", "whole foods", "trader joe", "kroger",
        "safeway", "aldi", "costco", "stop & shop", "wegmans",
    ],
    "Transportation": [
        "uber", "lyft", "taxi", "shell", "exxon", "chevron", "gas station",
        "parking", "mta", "metro", "transit", "toll", "amtrak",
    ],
    "Shopping": [
        "amazon", "target", "walmart", "best buy", "nike", "zara", "ikea",
        "ebay", "etsy", "h&m", "macy",
    ],
    "Entertainment": [
        "netflix", "spotify", "hulu", "disney", "cinema", "movie", "steam",
        "playstation", "xbox", "concert", "ticketmaster", "twitch",
    ],
    "Housing": [
        "rent", "mortgage", "hoa", "landlord", "property tax", "home depot",
    ],
    "Utilities": [
        "electric", "water", "internet", "comcast", "xfinity", "verizon",
        "at&t", "t-mobile", "con edison", "utility", "phone bill",
    ],
    "Healthcare": [
        "pharmacy", "cvs", "walgreens", "doctor", "dental", "dentist",
        "clinic", "hospital", "medical", "optometrist",
    ],
}

INCOME_KEYWORDS = [
    "paycheck", "salary", "payroll", "direct deposit", "dividend", "refund",
]


def _build_pattern(keywords):
    escaped = [re.escape(word) for word in keywords]
    return re.compile(r"\b(?:" + "|".join(escaped) + r")\b", re.IGNORECASE)


CATEGORY_PATTERNS = {
    name: _build_pattern(words) for name, words in CATEGORY_KEYWORDS.items()
}
INCOME_PATTERN = _build_pattern(INCOME_KEYWORDS)


def load_transactions(file_path):
    try:
        df = pd.read_csv(file_path)
    except pd.errors.EmptyDataError:
        raise ValueError("The CSV file is empty.")
    except UnicodeDecodeError:
        raise ValueError("The file could not be read as a CSV.")

    df.columns = [str(col).strip().title() for col in df.columns]

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError("Missing required column(s): " + ", ".join(missing))

    return df[REQUIRED_COLUMNS].copy()


def clean_transactions(df):
    cleaned = df.copy()
    rows_loaded = len(cleaned)

    cleaned["Description"] = (
        cleaned["Description"].fillna("").astype(str).str.strip()
    )
    cleaned.loc[cleaned["Description"] == "", "Description"] = "No description"

    cleaned["Date"] = pd.to_datetime(cleaned["Date"], errors="coerce")

    amounts = (
        cleaned["Amount"]
        .astype(str)
        .str.replace(r"[$,\s]", "", regex=True)
        .str.replace(r"^\((.*)\)$", r"-\1", regex=True)
    )
    cleaned["Amount"] = pd.to_numeric(amounts, errors="coerce")

    bad_dates = cleaned["Date"].isna()
    bad_amounts = cleaned["Amount"].isna()

    report = {
        "rows_loaded": rows_loaded,
        "invalid_dates": int(bad_dates.sum()),
        "invalid_amounts": int(bad_amounts.sum()),
        "rows_removed": int((bad_dates | bad_amounts).sum()),
    }

    cleaned = cleaned[~(bad_dates | bad_amounts)]
    cleaned = cleaned.sort_values("Date", ascending=False).reset_index(drop=True)
    report["rows_kept"] = len(cleaned)

    return cleaned, report


def categorize_description(description, amount):
    if amount > 0 or INCOME_PATTERN.search(description):
        return "Income"

    for category, pattern in CATEGORY_PATTERNS.items():
        if pattern.search(description):
            return category

    return "Other"


def categorize_transactions(df):
    categorized = df.copy()
    categorized["Category"] = [
        categorize_description(desc, amt)
        for desc, amt in zip(categorized["Description"], categorized["Amount"])
    ]

    return categorized


def calculate_summary(df):
    expenses = df.loc[df["Amount"] < 0, "Amount"].sum()
    income = df.loc[df["Amount"] > 0, "Amount"].sum()

    return {
        "total_spending": round(float(abs(expenses)), 2),
        "total_income": round(float(income), 2),
        "net_cash_flow": round(float(income + expenses), 2),
    }


def calculate_category_spending(df):
    expenses = df[df["Amount"] < 0]

    if expenses.empty:
        return pd.DataFrame(columns=["Category", "Total"])

    spending = (
        expenses.assign(Total=expenses["Amount"].abs())
        .groupby("Category", as_index=False)["Total"]
        .sum()
        .sort_values("Total", ascending=False)
        .reset_index(drop=True)
    )
    spending["Total"] = spending["Total"].round(2)

    return spending


def calculate_monthly_spending(df):
    expenses = df[df["Amount"] < 0]

    if expenses.empty:
        return pd.DataFrame(columns=["Month", "Spending"])

    monthly = (
        expenses.assign(
            Month=expenses["Date"].dt.to_period("M").astype(str),
            Spending=expenses["Amount"].abs(),
        )
        .groupby("Month", as_index=False)["Spending"]
        .sum()
        .sort_values("Month")
        .reset_index(drop=True)
    )
    monthly["Spending"] = monthly["Spending"].round(2)

    return monthly


def calculate_monthly_income_expenses(df):
    if df.empty:
        return pd.DataFrame(columns=["Month", "Income", "Expenses"])

    months = df["Date"].dt.to_period("M").astype(str)
    income = df["Amount"].where(df["Amount"] > 0, 0)
    expenses = df["Amount"].where(df["Amount"] < 0, 0).abs()

    monthly = (
        pd.DataFrame({"Month": months, "Income": income, "Expenses": expenses})
        .groupby("Month", as_index=False)
        .sum()
        .sort_values("Month")
        .reset_index(drop=True)
    )

    return monthly.round(2)


def process_transactions(file_path):
    raw = load_transactions(file_path)
    cleaned, report = clean_transactions(raw)
    transactions = categorize_transactions(cleaned)

    return {
        "transactions": transactions,
        "summary": calculate_summary(transactions),
        "category_spending": calculate_category_spending(transactions),
        "monthly_spending": calculate_monthly_spending(transactions),
        "monthly_income_expenses": calculate_monthly_income_expenses(transactions),
        "report": report,
    }
import pandas as pd
import sqlite3
import plotly.express as px

# Connect to database
connection = sqlite3.connect("finance.db")

# Retrieve transactions
transactions = pd.read_sql_query(
    "SELECT * FROM transactions",
    connection
)

connection.close()

# Filter expenses
expenses = transactions.loc[
    transactions["type"] == "Expense"
]

# Group spending by category
category_spending = (
    expenses.groupby("category")["amount"]
    .sum()
    .reset_index()
)

# Create bar chart
category_chart = px.bar(
    category_spending,
    x="category",
    y="amount",
    title="Spending by Category",
    labels={
        "category": "Category",
        "amount": "Amount ($)"
    }
)

# Display chart
category_chart.show()


# Convert date column into datetime
transactions["date"] = pd.to_datetime(
    transactions["date"]
)

# Filter expenses
monthly_expenses = transactions.loc[
    transactions["type"] == "Expense"
].copy()

# Extract year and month
monthly_expenses["month"] = (
    monthly_expenses["date"].dt.to_period("M").astype(str)
)

# Group spending by month
monthly_spending = (
    monthly_expenses.groupby("month")["amount"]
    .sum()
    .reset_index()
)

# Create line chart
monthly_chart = px.line(
    monthly_spending,
    x="month",
    y="amount",
    title="Monthly Spending Trend",
    labels={
        "month": "Month",
        "amount": "Spending ($)"
    },
    markers=True
)

# Display chart
monthly_chart.show()


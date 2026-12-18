import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import os

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Personal Finance Dashboard",
    page_icon="💰",
    layout="wide"
)

st.title("Personal Finance Analytics Dashboard")
st.caption("Track and analyze your financial transactions.")

# ==========================================
# 2. LOAD DATABASE
# ==========================================

if not os.path.exists("finance.db"):
    df = pd.read_csv("transactions.csv")
    df["date"] = pd.to_datetime(df["date"])

    connection = sqlite3.connect("finance.db")
    df.to_sql("transactions", connection, if_exists="replace", index=False)
    connection.close()

connection = sqlite3.connect("finance.db")
transactions = pd.read_sql_query("SELECT * FROM transactions", connection)
connection.close()

transactions["date"] = pd.to_datetime(
    transactions["date"]
)

# ==========================================
# 3. SIDEBAR FILTERS
# ==========================================

st.sidebar.header("Transaction Filters")

# Date filter
start_date = st.sidebar.date_input(
    "Start Date",
    value=transactions["date"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    value=transactions["date"].max().date()
)

# Transaction type filter
selected_type = st.sidebar.selectbox(
    "Transaction Type",
    ["All", "Income", "Expense"]
)

# Category filter
categories = ["All"] + sorted(
    transactions["category"].unique().tolist()
)

selected_category = st.sidebar.selectbox(
    "Category",
    categories
)

# ==========================================
# 4. FILTER TRANSACTIONS
# ==========================================

filtered_transactions = transactions.loc[
    (transactions["date"].dt.date >= start_date) &
    (transactions["date"].dt.date <= end_date)
].copy()

if selected_type != "All":
    filtered_transactions = filtered_transactions.loc[
        filtered_transactions["type"] == selected_type
    ]

if selected_category != "All":
    filtered_transactions = filtered_transactions.loc[
        filtered_transactions["category"] == selected_category
    ]

# ==========================================
# 5. FINANCIAL SUMMARY
# ==========================================

total_income = filtered_transactions.loc[
    filtered_transactions["type"] == "Income",
    "amount"
].sum()

total_expenses = filtered_transactions.loc[
    filtered_transactions["type"] == "Expense",
    "amount"
].sum()

net_cash_flow = total_income - total_expenses

st.subheader("Financial Summary")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Income",
    f"${total_income:,.2f}"
)

col2.metric(
    "Total Expenses",
    f"${total_expenses:,.2f}"
)

col3.metric(
    "Net Cash Flow",
    f"${net_cash_flow:,.2f}"
)

# ==========================================
# 6. SPENDING BY CATEGORY
# ==========================================

st.subheader("Spending by Category")

filtered_expenses = filtered_transactions.loc[
    filtered_transactions["type"] == "Expense"
]

category_spending = (
    filtered_expenses.groupby("category")["amount"]
    .sum()
    .reset_index()
)

if not category_spending.empty:

    category_chart = px.bar(
        category_spending,
        x="category",
        y="amount",
        title="Expenses by Category",
        labels={
            "category": "Category",
            "amount": "Amount ($)"
        }
    )

    st.plotly_chart(
        category_chart,
        use_container_width=True
    )

else:
    st.info("No expense transactions found.")

# ==========================================
# 7. MONTHLY SPENDING
# ==========================================

st.subheader("Monthly Spending Trend")

monthly_expenses = filtered_expenses.copy()

monthly_expenses["month"] = (
    monthly_expenses["date"].dt.to_period("M").astype(str)
)

monthly_spending = (
    monthly_expenses.groupby("month")["amount"]
    .sum()
    .reset_index()
)

if not monthly_spending.empty:

    monthly_chart = px.line(
        monthly_spending,
        x="month",
        y="amount",
        title="Monthly Expenses",
        labels={
            "month": "Month",
            "amount": "Spending ($)"
        },
        markers=True
    )

    st.plotly_chart(
        monthly_chart,
        use_container_width=True
    )

else:
    st.info("No monthly spending data found.")

# ==========================================
# 8. TRANSACTION TABLE
# ==========================================

st.subheader("Transaction History")

st.dataframe(
    filtered_transactions,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {len(filtered_transactions)} transactions."
)

import sqlite3
import pandas as pd
import os

# ==========================================
# 1. LOAD TRANSACTION DATA
# ==========================================

transactions = pd.read_csv("transactions.csv")

# Convert date column into datetime format
transactions["date"] = pd.to_datetime(transactions["date"])

print("\nDataset:")
print(transactions)

# ==========================================
# 2. FINANCIAL SUMMARY USING PANDAS
# ==========================================

total_income = transactions.loc[
    transactions["type"] == "Income", "amount"
].sum()

total_expenses = transactions.loc[
    transactions["type"] == "Expense", "amount"
].sum()

net_cash_flow = total_income - total_expenses

print("\nFinancial Summary:")
print("Total Income: $", total_income)
print("Total Expenses: $", total_expenses)
print("Net Cash Flow: $", net_cash_flow)

# ==========================================
# 3. SPENDING BY CATEGORY USING PANDAS
# ==========================================

expenses = transactions.loc[
    transactions["type"] == "Expense"
]

category_spending = expenses.groupby("category")["amount"].sum()

print("\nSpending by Category:")
print(category_spending)

# ==========================================
# 4. MONTHLY SPENDING USING PANDAS
# ==========================================

transactions["month"] = transactions["date"].dt.to_period("M")

monthly_expenses = transactions.loc[
    transactions["type"] == "Expense"
]

monthly_spending = monthly_expenses.groupby("month")["amount"].sum()

print("\nMonthly Spending:")
print(monthly_spending)

# ==========================================
# 5. CREATE SQLITE DATABASE
# ==========================================

connection = sqlite3.connect("finance.db")

print("\nDatabase location:", os.path.abspath("finance.db"))

database_data = transactions[
    ["transaction_id", "date", "description",
     "amount", "type", "category"]
].copy()

database_data["date"] = database_data["date"].dt.strftime("%Y-%m-%d")

database_data.to_sql(
    "transactions",
    connection,
    if_exists="replace",
    index=False
)

print("\nDatabase created successfully!")

# ==========================================
# 6. RETRIEVE ALL TRANSACTIONS USING SQL
# ==========================================

query = """
SELECT *
FROM transactions
"""

database_transactions = pd.read_sql_query(query, connection)

print("\nTransactions Retrieved From SQL:")
print(database_transactions)

# ==========================================
# 7. FINANCIAL SUMMARY USING SQL
# ==========================================

income_query = """
SELECT SUM(amount)
FROM transactions
WHERE type = 'Income'
"""

total_income_sql = pd.read_sql_query(
    income_query, connection
).iloc[0, 0]

expense_query = """
SELECT SUM(amount)
FROM transactions
WHERE type = 'Expense'
"""

total_expenses_sql = pd.read_sql_query(
    expense_query, connection
).iloc[0, 0]

net_cash_flow_sql = total_income_sql - total_expenses_sql

print("\nSQL Financial Summary:")
print("Total Income: $", total_income_sql)
print("Total Expenses: $", total_expenses_sql)
print("Net Cash Flow: $", net_cash_flow_sql)

# ==========================================
# 8. SPENDING BY CATEGORY USING SQL
# ==========================================

category_query = """
SELECT category, SUM(amount) AS total_spending
FROM transactions
WHERE type = 'Expense'
GROUP BY category
ORDER BY total_spending DESC
"""

category_results = pd.read_sql_query(
    category_query, connection
)

print("\nSQL Spending by Category:")
print(category_results)

# ==========================================
# 9. MONTHLY SPENDING USING SQL
# ==========================================

monthly_query = """
SELECT
    SUBSTR(date, 1, 7) AS month,
    SUM(amount) AS total_spending
FROM transactions
WHERE type = 'Expense'
GROUP BY month
ORDER BY month
"""

monthly_results = pd.read_sql_query(
    monthly_query, connection
)

print("\nSQL Monthly Spending:")
print(monthly_results)

# ==========================================
# 10. SORT TRANSACTIONS BY AMOUNT
# ==========================================

sorting_query = """
SELECT *
FROM transactions
ORDER BY amount DESC
"""

sorted_transactions = pd.read_sql_query(
    sorting_query, connection
)

print("\nTransactions Sorted by Amount:")
print(sorted_transactions)

# ==========================================
# 11. CLOSE DATABASE CONNECTION
# ==========================================

connection.close()

print("\nDatabase connection closed.")

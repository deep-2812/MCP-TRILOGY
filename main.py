from pathlib import Path
from fastmcp import FastMCP
import sqlite3

mcp = FastMCP("expense-tracker-mcp-server")
DB_NAME = Path(__file__).resolve().parent / "expenses.db"

def init_db():
    """Initialize the SQLite database and create the expenses table if it does not exist."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses_table (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expense_date TEXT NOT NULL,
            expense TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            sub_category TEXT,
            remarks TEXT
        )
        """)
        conn.commit()

# Ensure the database table is created on module load
init_db()

@mcp.tool(description="Add an expense to the database")
def add_expense(
    expense_date: str,
    expense: str,
    amount: float,
    category: str,
    sub_category: str = "",
    remarks: str = ""
) -> str:
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO expenses_table (expense, expense_date, amount, category, sub_category, remarks)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (expense, expense_date, amount, category, sub_category, remarks)
            )
            conn.commit()
        return f"Expense added successfully: {expense} - {amount}"
    except Exception as e:
        return f"Error adding expense: {e}"


@mcp.tool(description="List all expenses recorded in the database")
def list_all_expenses() -> list[dict] | str:
    try:
        with sqlite3.connect(DB_NAME) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM expenses_table")
            rows = [dict(row) for row in cursor.fetchall()]
        return rows
    except Exception as e:
        return f"Error listing expenses: {e}"
    

if __name__ == "__main__":
    mcp.run()
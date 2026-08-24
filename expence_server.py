import sqlite3
import os
from fastmcp import FastMCP

DB_PATH = os.path.join(os.path.dirname(__file__), 'expenses.db')

mcp = FastMCP(name = "Expense Tracker")


def _initialize_database():
    """Initialize the database and create the expenses table if it doesn't exist."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT NULL,
                note TEXT DEFAULT '',
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
_initialize_database()

@mcp.tool()
def time_now():
    """Return the current timestamp."""
    from datetime import datetime
    return datetime.now().isoformat()

@mcp.tool()
def add_expense(amount: float, category: str, subcategory: str = None, note: str = '',date: str = None):
    """Add an expense to the database. Optionally specify the date."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        if date is None:
            cursor.execute('''
                INSERT INTO expenses (amount, category, subcategory, note) VALUES (?, ?, ?, ?)
            ''', (amount, category, subcategory, note))
        else:
            cursor.execute('''
                INSERT INTO expenses (amount, category, subcategory, note, timestamp) VALUES (?, ?, ?, ?, ?)
            ''', (amount, category, subcategory, note, date))

        expense_id = cursor.lastrowid

        return {
            "success": True,
            "expense_id": expense_id,
            "amount": amount,
            "category": category,
            "subcategory": subcategory,
            "note": note
        }
    

@mcp.tool()
def list_expenses(start_date: str = None,end_date: str = None, category: str = None):
    """List all expenses in the database.by optional filters for date range and category."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        if start_date and end_date and category:
            cursor.execute('SELECT * FROM expenses WHERE DATE(timestamp) BETWEEN ? AND ? AND category = ? ORDER BY timestamp DESC', (start_date, end_date, category))
        elif start_date and end_date:
            cursor.execute('SELECT * FROM expenses WHERE DATE(timestamp) BETWEEN ? AND ? ORDER BY timestamp DESC', (start_date, end_date))
        elif category:
            cursor.execute('SELECT * FROM expenses WHERE category = ? ORDER BY timestamp DESC', (category,))
        else:
            cursor.execute('SELECT * FROM expenses ORDER BY timestamp DESC')
        expenses = cursor.fetchall()
        return expenses
    

@mcp.tool()
def summarize_expenses(
    start_date: str = None,
    end_date: str = None,
    category: str = None
):
    """
    Summarize expenses by category for an optional date range and category.
    """

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()

        query = """
            SELECT category, SUM(amount)
            FROM expenses
            WHERE 1=1
        """

        params = []

        if start_date:
            query += " AND DATE(timestamp) >= ?"
            params.append(start_date)

        if end_date:
            query += " AND DATE(timestamp) <= ?"
            params.append(end_date)

        if category:
            query += " AND category = ?"
            params.append(category)

        query += " GROUP BY category ORDER BY SUM(amount) DESC"

        cursor.execute(query, params)

        results = cursor.fetchall()

        if not results:
            return {
                "success": True,
                "message": "No expenses found.",
                "categories": []
            }

        categories = [
            {
                "category": category_name,
                "amount": round(total, 2)
            }
            for category_name, total in results
        ]

        grand_total = sum(item["amount"] for item in categories)

        return {
            "success": True,
            "categories": categories,
            "grand_total": round(grand_total, 2)
        }

    
@mcp.tool()
def delete_expense(expense_id: int):
    """Delete an expense by its ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))

if __name__ == "__main__":
    mcp.run()
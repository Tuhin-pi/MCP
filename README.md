# MCP Fast – Expense Tracking Server

A lightweight **Model Context Protocol (MCP) server built with FastMCP** that allows an AI assistant to interact with an expense-tracking database through natural language.

The project demonstrates how to build MCP tools for **creating, reading, updating, deleting, and summarizing expenses**, while keeping database operations behind well-defined MCP tools.

---

## 1. What is MCP?

**MCP (Model Context Protocol)** is an open protocol that allows AI applications to securely interact with external tools, data sources, and services.

Instead of giving an LLM direct access to a database or application, MCP provides a standardized interface through which the model can call specific tools.

### Traditional AI Application

```text
User
  ↓
LLM
  ↓
Application Logic
  ↓
Database / API
```

The application developer needs to build custom integrations between the LLM and every external system.

### MCP-based Architecture

```text
User
  ↓
AI Assistant / MCP Client
  ↓
MCP Protocol
  ↓
MCP Server
  ↓
Tools
  ↓
Database / API / External Services
```

The MCP server exposes capabilities as structured tools that the AI client can discover and invoke.

---

# 2. Why MCP?

MCP provides a standardized way for an AI model to interact with external systems.

### Key advantages

- **Standardized tool interface**
- **Tool discovery**
- **Structured inputs and outputs**
- **Separation between AI reasoning and application logic**
- **Reusable tools**
- **Better control over database/API access**
- **Easy integration with MCP-compatible clients**
- **Natural-language interaction with backend functionality**

For example, instead of asking the LLM to directly generate SQL:

```text
DELETE FROM expenses WHERE ...
```

we expose a controlled MCP tool:

```text
delete_expense(...)
```

The MCP client can then invoke the tool with structured parameters.

---

# 3. What is FastMCP?

**FastMCP** is a Python framework that makes it easy to create MCP servers.

Instead of implementing the MCP protocol manually, FastMCP allows us to define tools using Python functions.

For example:

```python
@mcp.tool()
def add_expense(
    amount: float,
    category: str,
    description: str
):
    ...
```

The decorator registers the Python function as an MCP tool.

The MCP client can then discover and call the tool.

---

# 4. High-Level Architecture

```text
                    ┌─────────────────────┐
                    │       User          │
                    │                     │
                    │ "Add ₹500 food      │
                    │  expense"           │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    MCP Client       │
                    │                     │
                    │ AI Assistant /      │
                    │ MCP-compatible app  │
                    └──────────┬──────────┘
                               │
                         MCP Protocol
                               │
                               ▼
                    ┌─────────────────────┐
                    │     FastMCP Server  │
                    │                     │
                    │   Expense Tools     │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
              ▼                ▼                ▼
        Add Expense       Update Expense    Delete Expense
              │                │                │
              └────────────────┼────────────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │      SQLite DB      │
                    │                     │
                    │      expenses       │
                    │       table         │
                    └─────────────────────┘
```

---

# 5. Project Structure

A typical project structure is:

```text
mcp-fast/
│
├── server.py
├── database.py
├── expenses.db
├── requirements.txt
├── README.md
│
└── ...
```

Depending on the implementation, database initialization and MCP server code can also be separated into multiple modules.

---

# 6. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| FastMCP | MCP server implementation |
| MCP | AI-to-tool communication protocol |
| SQLite | Expense database |
| SQL | Database operations |
| Pydantic / Type Hints | Input validation and structured data |
| MCP Client | Connects AI assistant to MCP server |

---

# 7. Setup

## Step 1 – Clone the Repository

```bash
git clone <repository-url>
cd mcp-fast
```

---

## Step 2 – Create a Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## Step 3 – Install Dependencies

```bash
pip install -r requirements.txt
```

If FastMCP is not already included:

```bash
pip install fastmcp
```

---

# 8. Running the MCP Server

Start the server using the appropriate command for the project's transport configuration.

For a local FastMCP server, this may be:

```bash
python server.py
```

or, when using the FastMCP CLI:

```bash
fastmcp run server.py
```

The exact command depends on how the server is configured.

---

# 9. Connecting the MCP Server to an MCP Client

An MCP client is responsible for connecting an AI model to the MCP server.

The general flow is:

```text
AI Model
   ↓
MCP Client
   ↓
MCP Server
   ↓
Expense Tools
   ↓
SQLite
```

The client needs to know:

1. Where the MCP server is located.
2. Which transport is being used.
3. How to start/connect to the server.

For a local server, the configuration generally points to the Python entry point:

```text
server.py
```

The exact configuration depends on the MCP client being used.

---

# 10. MCP Concepts Used in This Project

MCP provides several concepts for exposing capabilities to AI applications.

## Tools

Tools are executable functions.

Example:

```python
@mcp.tool()
def add_expense(...):
    ...
```

Tools are appropriate when the AI needs to perform an action.

Examples:

- Add an expense
- Update an expense
- Delete an expense
- Search expenses
- Summarize expenses

---

## Resources

Resources expose data that an MCP client can read.

For example:

```text
expense://all
expense://monthly/2026-08
```

Resources are generally used when the client needs access to data rather than executing an operation.

---

## Prompts

Prompts provide reusable prompt templates for MCP clients.

For example:

```text
expense_analysis_prompt
```

could provide instructions for analyzing spending patterns.

---

# 11. Expense Tracking System

The main purpose of this MCP server is to provide an **expense tracking system through MCP tools**.

Instead of directly interacting with SQLite, the AI assistant interacts with the expense system through MCP.

For example, the user can say:

```text
Add an expense of ₹500 for food.
```

The AI identifies that the `add_expense` tool should be called.

The tool performs the database operation.

```text
User
 ↓
"Add ₹500 food expense"
 ↓
LLM
 ↓
add_expense()
 ↓
SQLite
 ↓
Expense stored
```

---

# 12. Expense Data Model

The expense database contains information such as:

```text
Expense
├── ID
├── Date
├── Category
├── Description
└── Amount
```

A typical SQLite table can look like:

```sql
CREATE TABLE expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    amount REAL NOT NULL
);
```

The `id` is automatically generated by SQLite.

---

# 13. Expense MCP Tools

The MCP server exposes expense-related functionality through tools.

Typical tools include:

```text
add_expense
get_expenses
update_expense
delete_expense
summarize_expenses
```

---

# 14. Add Expense

The `add_expense` tool creates a new expense.

Example user request:

```text
I spent ₹750 on groceries today.
```

The AI can translate this into a structured tool call:

```python
add_expense(
    amount=750,
    category="Groceries",
    description="Groceries"
)
```

The MCP tool then inserts the record into SQLite.

---

# 15. Read / Search Expenses

The system can retrieve existing expenses.

For example:

```text
Show my expenses from August.
```

The MCP server queries the database and returns structured expense information.

Example:

```text
ID   Date         Category    Description       Amount
1    2026-08-01   Food        Lunch             250
2    2026-08-03   Travel      Bus               100
3    2026-08-05   Shopping    Clothes           1200
```

---

# 16. Update Expense

An existing expense can be modified.

For example:

```text
Change my ₹250 lunch expense to ₹300.
```

The server performs an SQL `UPDATE`.

Conceptually:

```sql
UPDATE expenses
SET amount = 300
WHERE id = ?;
```

---

# 17. Delete Expense

An expense can also be removed.

For example:

```text
Delete the ₹1,200 shopping expense.
```

The server performs:

```sql
DELETE FROM expenses
WHERE id = ?;
```

### Important Design Consideration

A major challenge with natural-language expense tracking is that users generally **do not know the database ID**.

For example, a user will say:

```text
Delete my shopping expense from yesterday.
```

rather than:

```text
Delete expense ID 27.
```

Therefore, the system should first identify the correct expense using meaningful fields such as:

```text
date
category
amount
description
```

A safer workflow is:

```text
User request
     ↓
Find matching expenses
     ↓
Identify candidate
     ↓
Confirm if ambiguous
     ↓
Update/Delete
```

This avoids requiring the user to know internal database IDs.

---

# 18. Expense Summarization

The `summarize_expenses` tool provides aggregated spending information.

It supports optional filters such as:

```text
start_date
end_date
category
```

Example:

```python
summarize_expenses(
    start_date="2026-08-01",
    end_date="2026-08-31",
    category="Food"
)
```

This allows the system to answer questions such as:

```text
How much did I spend on food this month?
```

or:

```text
How much did I spend between August 1 and August 15?
```

---

# 19. Summary Logic

The system can calculate:

### Total spending

```sql
SELECT SUM(amount)
FROM expenses;
```

### Spending by category

```sql
SELECT category, SUM(amount)
FROM expenses
GROUP BY category;
```

### Spending for a date range

```sql
SELECT SUM(amount)
FROM expenses
WHERE date BETWEEN ? AND ?;
```

### Category + date range

```sql
SELECT SUM(amount)
FROM expenses
WHERE date BETWEEN ? AND ?
AND category = ?;
```

---

# 20. Natural Language Examples

Once connected to an MCP-compatible AI client, users can interact with the system naturally.

### Add

```text
I spent ₹450 on dinner today.
```

### Search

```text
Show my expenses from the last week.
```

### Category filtering

```text
Show all my travel expenses.
```

### Summary

```text
How much did I spend this month?
```

### Category summary

```text
How much did I spend on food this month?
```

### Update

```text
Change yesterday's ₹500 grocery expense to ₹650.
```

### Delete

```text
Delete the ₹300 taxi expense from yesterday.
```

---

# 21. Why MCP is Useful for Expense Tracking

Without MCP, an AI application would need custom integration code for the expense database.

With MCP:

```text
                 MCP
                  │
        ┌─────────┼─────────┐
        │         │         │
       Add      Update     Delete
        │         │         │
        └─────────┼─────────┘
                  │
              SQLite DB
```

The same MCP server can potentially be connected to different MCP-compatible clients.

This makes the backend tools reusable.

---

# 22. Security Considerations

Because MCP tools can perform database modifications, tool design should be careful.

Recommended practices:

### Validate inputs

```python
amount > 0
```

### Validate dates

Use a consistent date format:

```text
YYYY-MM-DD
```

### Avoid arbitrary SQL

Do not allow the LLM to directly provide SQL queries.

Prefer controlled functions:

```python
add_expense(...)
delete_expense(...)
update_expense(...)
```

### Confirm destructive operations

For operations such as deletion:

```text
User → Request deletion
          ↓
Find matching expense
          ↓
Confirm
          ↓
Delete
```

This reduces accidental data loss.

---

# 23. Recommended Improvement for Expense Identification

Instead of depending entirely on the database `id`, the application can implement a search-first approach.

For example:

```python
find_expenses(
    date="2026-08-23",
    category="Food",
    amount=500
)
```

The result might be:

```text
Expense ID: 17
Date: 2026-08-23
Category: Food
Description: Dinner
Amount: ₹500
```

The application can then internally use:

```text
ID = 17
```

for the update/delete operation.

The user never needs to know the ID.

---

# 24. Recommended CRUD Architecture

```text
                    ┌──────────────┐
                    │     User     │
                    └──────┬───────┘
                           │
                           ▼
                    ┌──────────────┐
                    │  MCP Client  │
                    └──────┬───────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   FastMCP    │
                    │    Server    │
                    └──────┬───────┘
                           │
            ┌──────────────┼──────────────┐
            │              │              │
            ▼              ▼              ▼
         CREATE           READ          SEARCH
            │              │              │
            └──────────────┼──────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │    SQLite    │
                    └──────────────┘
                           │
            ┌──────────────┼──────────────┐
            │                             │
            ▼                             ▼
         UPDATE                         DELETE
```

---

# 25. Example End-to-End Flow

Suppose the user says:

```text
I spent ₹800 on groceries today.
```

### Step 1 – User

The user sends a natural-language request.

### Step 2 – MCP Client

The AI determines that an expense needs to be created.

### Step 3 – Tool Selection

The client selects:

```text
add_expense
```

### Step 4 – Structured Arguments

The request becomes something similar to:

```python
{
    "amount": 800,
    "category": "Groceries",
    "description": "Groceries"
}
```

### Step 5 – MCP Server

FastMCP invokes the Python function.

### Step 6 – SQLite

The expense is inserted.

### Step 7 – Result

The MCP tool returns a structured response.

### Step 8 – AI Response

The user receives:

```text
Added ₹800 grocery expense for today.
```

---

# 26. Example Summary Flow

User:

```text
How much did I spend on food this month?
```

Flow:

```text
User
 ↓
MCP Client
 ↓
summarize_expenses()
 ↓
SQLite
 ↓
SUM(amount)
 ↓
MCP Response
 ↓
AI
 ↓
"Your total food spending this month is ₹8,450."
```

---

# 27. Key Learning Outcomes

This project demonstrates:

- MCP fundamentals
- FastMCP server development
- MCP tool creation
- Tool discovery and invocation
- Python + MCP integration
- SQLite integration
- CRUD operations through MCP
- Natural-language database interaction
- Expense aggregation
- Tool input validation
- Safe handling of destructive operations
- Search-first entity identification
- AI-to-database architecture

---

# 28. Future Improvements

Potential improvements include:

### 1. Better Expense Matching

Use multiple fields to identify expenses instead of requiring IDs.

### 2. Confirmation Workflow

Ask for confirmation before deleting or modifying records.

### 3. Monthly Reports

Automatically generate monthly spending reports.

### 4. Budget Tracking

Add:

```text
set_budget()
get_budget()
check_budget()
```

### 5. Spending Insights

Provide insights such as:

```text
Your food spending increased by 20% compared with last month.
```

### 6. Recurring Expenses

Support:

```text
Rent
Subscriptions
EMIs
Utilities
```

### 7. Multiple Databases

Move from SQLite to:

```text
PostgreSQL
MongoDB
```

when the application needs multi-user or production-scale storage.

---

# 29. Summary

This project demonstrates how **MCP + FastMCP can turn a normal Python backend into an AI-accessible tool server**.

The expense tracker provides controlled tools for interacting with an SQLite database:

```text
                    AI Assistant
                         │
                         ▼
                    MCP Client
                         │
                    MCP Protocol
                         │
                         ▼
                    FastMCP Server
                         │
          ┌──────────────┼──────────────┐
          │              │              │
        Create          Read          Search
          │              │              │
          ├──────────────┼──────────────┤
          │              │              │
        Update         Delete       Summarize
          │              │              │
          └──────────────┼──────────────┘
                         │
                         ▼
                    SQLite Database
```

The key idea is to **keep database and business logic inside controlled MCP tools while allowing the AI assistant to interact with those capabilities through natural language**.

This makes the application modular, reusable, and easier to extend with additional tools and external services.

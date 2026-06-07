# MCP SQL Analytics

A [Model Context Protocol](https://modelcontextprotocol.io) server that gives Claude the ability to query any SQLite database — turning natural language into SQL analysis.

Built for enterprise BI use cases: connect Claude to your data and ask questions in plain English.

## What it does

| Tool | Description |
|------|-------------|
| `list_tables` | Show all tables in the database |
| `describe_table` | Show columns, types, and foreign keys for a table |
| `query` | Run any SELECT query → returns a markdown table |
| `sample_data` | Preview the first N rows of a table |
| `summarize_table` | Row count + null counts per column |
| `load_csv` | Load a CSV file as a new queryable table |

## Quick start

**1. Clone and install**
```bash
git clone https://github.com/YOUR_USERNAME/mcp-sql-analytics.git
cd mcp-sql-analytics
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
```

**2. Create the sample database**
```bash
python seed.py
```
This creates `sample.db` with a small B2B sales dataset: customers, products, orders, and order_items.

**3. Test the server**
```bash
python server.py
```

**4. Connect to Claude Desktop**

Add this block to your Claude Desktop config file:

- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **Mac:** `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "sql-analytics": {
      "command": "C:\\path\\to\\mcp-sql-analytics\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\mcp-sql-analytics\\server.py"],
      "env": {
        "DB_PATH": "C:\\path\\to\\mcp-sql-analytics\\sample.db"
      }
    }
  }
}
```

Restart Claude Desktop. You'll see a hammer icon — that's your tools active.

## Example prompts to try

Once connected to Claude Desktop, ask:

- *"What tables are in the database?"*
- *"Show me total revenue by customer segment"*
- *"Which product category generates the most revenue?"*
- *"Find the top 3 customers by total spend"*
- *"Are there any cancelled orders? Who placed them?"*
- *"Load my file sales_2024.csv as a table called sales and summarize it"*

## Use your own database

Point `DB_PATH` at any SQLite database file:

```json
"env": { "DB_PATH": "C:\\path\\to\\your\\database.db" }
```

## Project structure

```
mcp-sql-analytics/
├── server.py        ← The MCP server (all 6 tools)
├── seed.py          ← Creates sample.db with demo data
├── requirements.txt ← Just: mcp[cli]
└── README.md
```

## Tech stack

- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) — FastMCP for clean tool definitions
- Python's built-in `sqlite3` — zero extra dependencies for the core DB work
- Works with any SQLite database — including exports from DBeaver, TablePlus, etc.

import os
import time
from dotenv import load_dotenv
from mcp.server import FastMCP
from sqlalchemy import create_engine, inspect, text
from typing import List, Dict, Any

# Load environment variables
load_dotenv()

# SQL Connection config
server = os.getenv("SQL_SERVER")
database = os.getenv("SQL_DATABASE")
username = os.getenv("SQL_USERNAME")
password = os.getenv("SQL_PASSWORD")

# Build the connection string for Azure SQL Database
conn_str = (
    f"mssql+pyodbc://{username}:{password}@{server}:1433/{database}"
    "?driver=ODBC+Driver+17+for+SQL+Server"
    "&Encrypt=yes"
    "&TrustServerCertificate=no"
    "&Connection+Timeout=60"
    "&Command+Timeout=60"
)

# SQLAlchemy engine for MS SQL
engine = create_engine(conn_str)

# MCP server on port 8001
mcp = FastMCP("sql-mcp", port=8001)

### --- Resource: Expose Table Schemas --- ###
@mcp.resource("schema://tables")
def list_tables() -> List[Dict[str, Any]]:
    """List all tables in the database with their columns."""
    inspector = inspect(engine)
    tables = []
    for table_name in inspector.get_table_names():
        columns = inspector.get_columns(table_name)
        tables.append({
            "table_name": table_name,
            "columns": [
                {"name": col["name"], "type": str(col["type"]), "nullable": col["nullable"]}
                for col in columns
            ],
        })
    return tables

### --- Tool: Read SQL Query --- ###
@mcp.tool()
def read_sql(query: str) -> List[Dict[str, Any]]:
    """Execute a SELECT query and return the results."""
    with engine.connect() as conn:
        result = conn.execute(text(query))
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]

### --- Tool: Create SQL Query --- ###
@mcp.tool()
def create_sql(query: str) -> str:
    """Execute an INSERT query."""
    with engine.connect() as conn:
        conn.execute(text(query))
        conn.commit()
    return "Insert executed."

### --- Tool: Update SQL Query --- ###
@mcp.tool()
def update_sql(query: str) -> str:
    """Execute an UPDATE query."""
    with engine.connect() as conn:
        conn.execute(text(query))
        conn.commit()
    return "Update executed."

### --- Tool: Delete SQL Query --- ###
@mcp.tool()
def delete_sql(query: str) -> str:
    """Execute a DELETE query."""
    with engine.connect() as conn:
        conn.execute(text(query))
        conn.commit()
    return "Delete executed."

### --- Prompts: Common Data Analysis Tasks --- ###
@mcp.prompt("count-rows")
def row_count_prompt(table_name: str) -> str:
    """Count the number of rows in a specified table."""
    query = f"SELECT COUNT(*) as row_count FROM [{table_name}]"
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchone()
    return f"Table '{table_name}' has {result['row_count']} rows."

### --- Prompt: Top N Rows --- ###
@mcp.prompt("top-n-rows")
def top_n_prompt(table_name: str, n: int = 10) -> List[Dict[str, Any]]:
    """Get the top N rows from a specified table."""
    query = f"SELECT TOP {n} * FROM [{table_name}]"
    with engine.connect() as conn:
        result = conn.execute(text(query))
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]

### --- Prompt: Column Statistics --- ###
@mcp.prompt("column-stats")
def column_stats_prompt(table_name: str, column: str) -> str:
    """Get basic statistics (count, average, min, max) for a numeric column in a table."""
    query = f"""
    SELECT
        COUNT([{column}]) AS count,
        AVG([{column}]) AS average,
        MIN([{column}]) AS min,
        MAX([{column}]) AS max
    FROM [{table_name}]
    """
    with engine.connect() as conn:
        result = conn.execute(text(query)).fetchone()
    return (
        f"Stats for '{column}' in '{table_name}':\n"
        f"- Count: {result['count']}\n"
        f"- Average: {result['average']}\n"
        f"- Min: {result['min']}\n"
        f"- Max: {result['max']}"
    )

### --- Tool: Get Database Info --- ###
@mcp.tool()
def get_database_info() -> Dict[str, Any]:
    """Get information about the database connection."""
    """Returns connection status, version, and table count."""
    info = {
        "server": server,
        "database": database,
        "connected": False,
        "version": None,
        "tables_count": 0
    }
    
    try:
        with engine.connect() as conn:
            # Check if connection is successful
            info["connected"] = True
            
            # Get database version
            version_result = conn.execute(text("SELECT @@VERSION")).fetchone()
            info["version"] = version_result[0] if version_result else None
            
            # Count tables
            inspector = inspect(engine)
            info["tables_count"] = len(inspector.get_table_names())
            
    except Exception as e:
        info["error"] = str(e)
    
    return info

### --- Tool: Refresh Database Cache --- ###
@mcp.tool()
def refresh_db_cache() -> Dict[str, Any]:
    """Refresh the database schema cache."""
    """Returns success status and number of tables found."""
    retries = 3
    for attempt in range(retries):
        try:
            inspector = inspect(engine)
            tables = len(inspector.get_table_names())
            return {
                "success": True,
                "message": f"Database cache refreshed successfully. Found {tables} tables.",
                "tables_count": tables
            }
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(1)  # Wait before retry
                continue
            return {
                "success": False,
                "message": f"Failed to refresh database cache: {str(e)}",
                "error": str(e)
            }

### --- Tool: Preview Table --- ###
@mcp.tool()
def preview_table(table_name: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Preview the first N rows of a specified table."""
    """Returns a list of dictionaries representing the rows."""
    query = f"SELECT TOP {limit} * FROM [{table_name}]"
    with engine.connect() as conn:
        result = conn.execute(text(query))
        columns = result.keys()
        return [dict(zip(columns, row)) for row in result.fetchall()]

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
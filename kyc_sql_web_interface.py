#!/usr/bin/env python3
"""
KYC SQL Web Interface - Full SQL Query Interface for KYC Database
Web-based SQL client for running queries against the KYC SQLite database
"""

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import json
import os
from datetime import datetime
import traceback
from typing import List, Dict, Any
import uvicorn

app = FastAPI(title="KYC SQL Web Interface", description="SQL query interface for KYC database")

# Add CORS middleware to allow requests from file:// origins and localhost
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins including file://
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_database_path():
    """Get the database file path"""
    db_files = [f for f in os.listdir('.') if f.endswith('.db')]
    
    if not db_files:
        return None
    
    # Prefer enhanced_kyc.db
    return 'enhanced_kyc.db' if 'enhanced_kyc.db' in db_files else db_files[0]

def execute_query(sql_query: str, fetch_results: bool = True):
    """Execute SQL query and return results"""
    db_path = get_database_path()
    if not db_path:
        return {"error": "No database file found"}
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # This enables column access by name
        cursor = conn.cursor()
        
        # Execute the query
        cursor.execute(sql_query)
        
        if fetch_results:
            # Fetch results for SELECT queries
            results = cursor.fetchall()
            
            # Convert to list of dictionaries for JSON serialization
            data = [dict(row) for row in results]
            
            # Get column names
            columns = [description[0] for description in cursor.description] if cursor.description else []
            
            conn.close()
            
            return {
                "success": True,
                "columns": columns,
                "data": data,
                "row_count": len(data),
                "query": sql_query
            }
        else:
            # For INSERT, UPDATE, DELETE queries
            rows_affected = cursor.rowcount
            conn.commit()
            conn.close()
            
            return {
                "success": True,
                "message": f"Query executed successfully. {rows_affected} rows affected.",
                "rows_affected": rows_affected,
                "query": sql_query
            }
            
    except sqlite3.Error as e:
        return {
            "success": False,
            "error": f"Database error: {str(e)}",
            "query": sql_query
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "query": sql_query
        }

def get_database_schema():
    """Get database schema information"""
    db_path = get_database_path()
    if not db_path:
        return {"error": "No database file found"}
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = [row[0] for row in cursor.fetchall()]
        
        schema_info = {}
        
        for table in tables:
            # Get table info
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            
            # Get row count
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            row_count = cursor.fetchone()[0]
            
            schema_info[table] = {
                "columns": [dict(col) for col in columns],
                "row_count": row_count
            }
        
        conn.close()
        
        return {
            "success": True,
            "database": db_path,
            "tables": schema_info
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Error getting schema: {str(e)}"
        }

@app.get("/", response_class=HTMLResponse)
async def sql_interface_home(request: Request):
    """Main SQL interface page"""
    
    # Get database schema
    schema = get_database_schema()
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>KYC SQL Web Interface</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ 
                font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
                background: #1e1e1e;
                color: #d4d4d4;
                min-height: 100vh;
                padding: 20px;
            }}
            .container {{ max-width: 1400px; margin: 0 auto; }}
            .header {{
                background: linear-gradient(135deg, #2d5aa0 0%, #1e3a5f 100%);
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
                text-align: center;
                color: white;
            }}
            .header h1 {{
                font-size: 2em;
                margin-bottom: 10px;
            }}
            .main-layout {{
                display: grid;
                grid-template-columns: 300px 1fr;
                gap: 20px;
                min-height: 80vh;
            }}
            .sidebar {{
                background: #252526;
                border-radius: 10px;
                padding: 20px;
                overflow-y: auto;
            }}
            .sidebar h3 {{
                color: #569cd6;
                margin-bottom: 15px;
                border-bottom: 1px solid #404040;
                padding-bottom: 10px;
            }}
            .table-list {{
                list-style: none;
            }}
            .table-item {{
                background: #2d2d30;
                margin: 5px 0;
                padding: 10px;
                border-radius: 5px;
                cursor: pointer;
                transition: all 0.3s;
            }}
            .table-item:hover {{
                background: #094771;
                transform: translateX(5px);
            }}
            .table-name {{
                color: #4ec9b0;
                font-weight: bold;
                margin-bottom: 5px;
            }}
            .table-info {{
                color: #ce9178;
                font-size: 0.8em;
            }}
            .query-area {{
                background: #252526;
                border-radius: 10px;
                padding: 20px;
                display: flex;
                flex-direction: column;
            }}
            .query-editor {{
                background: #1e1e1e;
                border: 1px solid #404040;
                border-radius: 5px;
                padding: 15px;
                color: #d4d4d4;
                font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
                font-size: 14px;
                min-height: 200px;
                resize: vertical;
                margin-bottom: 15px;
            }}
            .query-editor:focus {{
                outline: none;
                border-color: #007acc;
                box-shadow: 0 0 5px rgba(0, 122, 204, 0.5);
            }}
            .toolbar {{
                display: flex;
                gap: 10px;
                margin-bottom: 15px;
                flex-wrap: wrap;
            }}
            .btn {{
                background: #0e639c;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 14px;
                transition: all 0.3s;
            }}
            .btn:hover {{
                background: #1177bb;
                transform: translateY(-2px);
            }}
            .btn-success {{
                background: #16825d;
            }}
            .btn-success:hover {{
                background: #1e9b70;
            }}
            .btn-danger {{
                background: #c5282f;
            }}
            .btn-danger:hover {{
                background: #d73c42;
            }}
            .results-area {{
                background: #1e1e1e;
                border: 1px solid #404040;
                border-radius: 5px;
                padding: 15px;
                min-height: 300px;
                overflow: auto;
                max-height: 500px;
            }}
            .results-table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 10px;
            }}
            .results-table th {{
                background: #094771;
                color: white;
                padding: 10px;
                text-align: left;
                border: 1px solid #404040;
                position: sticky;
                top: 0;
            }}
            .results-table td {{
                padding: 8px 10px;
                border: 1px solid #404040;
                color: #d4d4d4;
            }}
            .results-table tr:nth-child(even) {{
                background: #2d2d30;
            }}
            .results-table tr:hover {{
                background: #094771;
            }}
            .error {{
                color: #f48771;
                background: rgba(244, 135, 113, 0.1);
                padding: 15px;
                border-radius: 5px;
                border-left: 4px solid #f48771;
                margin: 10px 0;
            }}
            .success {{
                color: #b5cea8;
                background: rgba(181, 206, 168, 0.1);
                padding: 15px;
                border-radius: 5px;
                border-left: 4px solid #b5cea8;
                margin: 10px 0;
            }}
            .query-examples {{
                background: #2d2d30;
                padding: 15px;
                border-radius: 5px;
                margin-top: 15px;
            }}
            .query-examples h4 {{
                color: #569cd6;
                margin-bottom: 10px;
            }}
            .example-query {{
                background: #1e1e1e;
                padding: 10px;
                border-radius: 3px;
                margin: 5px 0;
                cursor: pointer;
                border-left: 3px solid #007acc;
                font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
                font-size: 12px;
            }}
            .example-query:hover {{
                background: #252526;
            }}
            .json-result {{
                background: #1e1e1e;
                padding: 15px;
                border-radius: 5px;
                white-space: pre-wrap;
                font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
                font-size: 12px;
                color: #ce9178;
                max-height: 400px;
                overflow: auto;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🗄️ KYC SQL Web Interface</h1>
                <p>Direct SQL query access to your KYC database</p>
            </div>
            
            <div class="main-layout">
                <div class="sidebar">
                    <h3>📊 Database Schema</h3>
                    <div id="database-info">
                        <p><strong>Database:</strong> {schema.get('database', 'N/A')}</p>
                    </div>
                    
                    <h3>📋 Tables</h3>
                    <ul class="table-list" id="table-list">
    """
    
    # Add table information
    if schema.get("success") and schema.get("tables"):
        for table_name, table_info in schema["tables"].items():
            html_content += f"""
                        <li class="table-item" onclick="selectTable('{table_name}')">
                            <div class="table-name">{table_name}</div>
                            <div class="table-info">{len(table_info['columns'])} columns, {table_info['row_count']} rows</div>
                        </li>
            """
    else:
        html_content += """
                        <li class="table-item">
                            <div class="table-name">No tables found</div>
                            <div class="table-info">Check database connection</div>
                        </li>
        """
    
    html_content += f"""
                    </ul>
                    
                    <div class="query-examples">
                        <h4>📝 Example Queries</h4>
                        <div class="example-query" onclick="setQuery('SELECT * FROM kyc_records LIMIT 10;')">
                            SELECT * FROM kyc_records LIMIT 10;
                        </div>
                        <div class="example-query" onclick="setQuery('SELECT COUNT(*) as total_records FROM kyc_records;')">
                            SELECT COUNT(*) as total_records FROM kyc_records;
                        </div>
                        <div class="example-query" onclick="setQuery('SELECT decision, COUNT(*) as count FROM kyc_records GROUP BY decision;')">
                            SELECT decision, COUNT(*) as count FROM kyc_records GROUP BY decision;
                        </div>
                        <div class="example-query" onclick="setQuery('SELECT name FROM sqlite_master WHERE type=\\'table\\';')">
                            SELECT name FROM sqlite_master WHERE type='table';
                        </div>
                        <div class="example-query" onclick="setQuery('PRAGMA table_info(kyc_records);')">
                            PRAGMA table_info(kyc_records);
                        </div>
                    </div>
                </div>
                
                <div class="query-area">
                    <div class="toolbar">
                        <button class="btn btn-success" onclick="executeQuery()">▶️ Execute Query</button>
                        <button class="btn" onclick="clearQuery()">🗑️ Clear</button>
                        <button class="btn" onclick="formatQuery()">✨ Format</button>
                        <button class="btn btn-danger" onclick="clearResults()">❌ Clear Results</button>
                    </div>
                    
                    <textarea id="query-editor" class="query-editor" placeholder="Enter your SQL query here...&#10;&#10;Examples:&#10;SELECT * FROM kyc_records WHERE decision = 'approved';&#10;SELECT COUNT(*) FROM system_audit_logs;&#10;PRAGMA table_info(kyc_records);"></textarea>
                    
                    <div id="results-area" class="results-area">
                        <p style="color: #888; text-align: center; margin-top: 100px;">
                            🚀 Ready to execute SQL queries<br>
                            Enter your query above and click "Execute Query"
                        </p>
                    </div>
                </div>
            </div>
        </div>
        
        <script>
            function setQuery(query) {{
                document.getElementById('query-editor').value = query;
            }}
            
            function clearQuery() {{
                document.getElementById('query-editor').value = '';
            }}
            
            function clearResults() {{
                document.getElementById('results-area').innerHTML = '<p style="color: #888; text-align: center; margin-top: 100px;">🚀 Ready to execute SQL queries<br>Enter your query above and click "Execute Query"</p>';
            }}
            
            function formatQuery() {{
                const editor = document.getElementById('query-editor');
                let query = editor.value.trim();
                
                // Basic SQL formatting
                query = query.replace(/\\s+/g, ' ');
                query = query.replace(/;\\s*/g, ';\\n');
                query = query.replace(/SELECT/gi, 'SELECT');
                query = query.replace(/FROM/gi, '\\nFROM');
                query = query.replace(/WHERE/gi, '\\nWHERE');
                query = query.replace(/GROUP BY/gi, '\\nGROUP BY');
                query = query.replace(/ORDER BY/gi, '\\nORDER BY');
                query = query.replace(/HAVING/gi, '\\nHAVING');
                query = query.replace(/LIMIT/gi, '\\nLIMIT');
                
                editor.value = query;
            }}
            
            function selectTable(tableName) {{
                const query = `SELECT * FROM ${{tableName}} LIMIT 50;`;
                setQuery(query);
            }}
            
            async function executeQuery() {{
                const query = document.getElementById('query-editor').value.trim();
                const resultsArea = document.getElementById('results-area');
                
                if (!query) {{
                    resultsArea.innerHTML = '<div class="error">❌ Please enter a SQL query</div>';
                    return;
                }}
                
                resultsArea.innerHTML = '<p style="color: #569cd6; text-align: center;">⏳ Executing query...</p>';
                
                try {{
                    const response = await fetch('/execute', {{
                        method: 'POST',
                        headers: {{
                            'Content-Type': 'application/x-www-form-urlencoded',
                        }},
                        body: `sql_query=${{encodeURIComponent(query)}}`
                    }});
                    
                    const result = await response.json();
                    displayResults(result);
                    
                }} catch (error) {{
                    resultsArea.innerHTML = `<div class="error">❌ Network error: ${{error.message}}</div>`;
                }}
            }}
            
            function displayResults(result) {{
                const resultsArea = document.getElementById('results-area');
                
                if (!result.success) {{
                    resultsArea.innerHTML = `<div class="error">❌ ${{result.error}}</div>`;
                    return;
                }}
                
                if (result.data && result.data.length > 0) {{
                    // Display table results
                    let html = `<div class="success">✅ Query executed successfully - ${{result.row_count}} rows returned</div>`;
                    html += '<table class="results-table">';
                    
                    // Headers
                    html += '<thead><tr>';
                    result.columns.forEach(col => {{
                        html += `<th>${{col}}</th>`;
                    }});
                    html += '</tr></thead>';
                    
                    // Data rows
                    html += '<tbody>';
                    result.data.forEach(row => {{
                        html += '<tr>';
                        result.columns.forEach(col => {{
                            let value = row[col];
                            if (value === null) value = '<em style="color: #888;">NULL</em>';
                            else if (typeof value === 'string' && value.length > 100) {{
                                value = value.substring(0, 100) + '...';
                            }}
                            html += `<td>${{value}}</td>`;
                        }});
                        html += '</tr>';
                    }});
                    html += '</tbody></table>';
                    
                    resultsArea.innerHTML = html;
                }} else if (result.message) {{
                    // Display success message for non-SELECT queries
                    resultsArea.innerHTML = `<div class="success">✅ ${{result.message}}</div>`;
                }} else {{
                    // No results
                    resultsArea.innerHTML = '<div class="success">✅ Query executed successfully - No results returned</div>';
                }}
            }}
            
            // Allow Ctrl+Enter to execute query
            document.getElementById('query-editor').addEventListener('keydown', function(e) {{
                if (e.ctrlKey && e.key === 'Enter') {{
                    executeQuery();
                }}
            }});
        </script>
    </body>
    </html>
    """
    
    return html_content

@app.post("/execute")
async def execute_sql_query(sql_query: str = Form(...)):
    """Execute SQL query endpoint"""
    
    # Determine if this is a SELECT query or a modification query
    query_upper = sql_query.strip().upper()
    is_select_query = (
        query_upper.startswith('SELECT') or 
        query_upper.startswith('PRAGMA') or 
        query_upper.startswith('EXPLAIN') or
        query_upper.startswith('WITH')
    )
    
    result = execute_query(sql_query, fetch_results=is_select_query)
    
    return JSONResponse(result)

@app.get("/schema")
async def get_schema():
    """Get database schema endpoint"""
    schema = get_database_schema()
    return JSONResponse(schema)

@app.get("/health")
async def health():
    """Health check endpoint"""
    db_path = get_database_path()
    return {
        "status": "healthy",
        "service": "KYC SQL Web Interface",
        "database": db_path,
        "database_exists": os.path.exists(db_path) if db_path else False
    }

if __name__ == "__main__":
    print("🗄️ Starting KYC SQL Web Interface...")
    print("🔗 Access your SQL interface at: http://localhost:8095")
    print("💡 Features: SQL Query Editor, Schema Browser, Real-time Results")
    print("🔧 Supports: SELECT, INSERT, UPDATE, DELETE, PRAGMA queries")
    uvicorn.run(app, host="127.0.0.1", port=8095) 
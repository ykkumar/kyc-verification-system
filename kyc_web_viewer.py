#!/usr/bin/env python3
"""
KYC Web Database Viewer - Access KYC logs through web browser
Simple web interface to view all KYC verification logs and statistics
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import sqlite3
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any
import uvicorn

app = FastAPI(title="KYC Database Viewer", description="Web interface for viewing KYC logs")

def get_database_connection():
    """Get database connection"""
    db_files = [f for f in os.listdir('.') if f.endswith('.db')]
    
    if not db_files:
        return None, "No database files found"
    
    # Prefer enhanced_kyc.db
    db_path = 'enhanced_kyc.db' if 'enhanced_kyc.db' in db_files else db_files[0]
    
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn, db_path
    except Exception as e:
        return None, f"Error connecting to {db_path}: {e}"

def get_kyc_records(limit=20):
    """Get KYC records from database"""
    conn, error = get_database_connection()
    if not conn:
        return [], error
    
    try:
        cursor = conn.cursor()
        
        # Try enhanced table first
        try:
            cursor.execute("""
                SELECT verification_id, full_name, email, decision, overall_score, 
                       created_at, status, reason, risk_level
                FROM kyc_records 
                ORDER BY created_at DESC 
                LIMIT ?
            """, (limit,))
            
            records = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return records, None
            
        except sqlite3.OperationalError:
            # Try simple logs table
            cursor.execute("""
                SELECT session_id as verification_id, verification_id as orig_verification_id,
                       event_type, status, final_score as overall_score, 
                       decision, timestamp as created_at
                FROM kyc_simple_logs 
                WHERE event_type LIKE '%kyc_request%'
                ORDER BY timestamp DESC 
                LIMIT ?
            """, (limit,))
            
            records = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return records, None
            
    except Exception as e:
        conn.close()
        return [], f"Database error: {e}"

def get_database_stats():
    """Get database statistics"""
    conn, error = get_database_connection()
    if not conn:
        return {}, error
    
    try:
        cursor = conn.cursor()
        stats = {}
        
        tables_to_check = [
            'kyc_records', 'kyc_simple_logs', 'system_audit_logs',
            'fraud_detection_logs', 'document_analysis', 'biometric_analysis'
        ]
        
        for table in tables_to_check:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                stats[table] = count
            except sqlite3.OperationalError:
                stats[table] = 0
        
        # Get recent activity (last 24 hours)
        yesterday = (datetime.now() - timedelta(days=1)).isoformat()
        
        try:
            cursor.execute("""
                SELECT COUNT(*) FROM kyc_records 
                WHERE created_at >= ?
            """, (yesterday,))
            stats['recent_verifications'] = cursor.fetchone()[0]
        except:
            stats['recent_verifications'] = 0
        
        conn.close()
        return stats, None
        
    except Exception as e:
        conn.close()
        return {}, f"Stats error: {e}"

def get_audit_logs(limit=15):
    """Get system audit logs"""
    conn, error = get_database_connection()
    if not conn:
        return [], error
    
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT event_type, event_description, verification_id, 
                   timestamp, severity
            FROM system_audit_logs 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        
        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return records, None
        
    except sqlite3.OperationalError:
        conn.close()
        return [], "Audit logs table not found"
    except Exception as e:
        conn.close()
        return [], f"Audit logs error: {e}"

@app.get("/", response_class=HTMLResponse)
async def dashboard_home(request: Request):
    """Main dashboard page"""
    
    # Get data
    records, records_error = get_kyc_records(10)
    stats, stats_error = get_database_stats()
    audit_logs, audit_error = get_audit_logs(10)
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>KYC Database Viewer</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ 
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }}
            .container {{ max-width: 1200px; margin: 0 auto; }}
            .header {{
                background: rgba(255,255,255,0.95);
                padding: 30px;
                border-radius: 15px;
                margin-bottom: 30px;
                text-align: center;
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
            }}
            .header h1 {{
                color: #2c3e50;
                margin-bottom: 10px;
                font-size: 2.5em;
            }}
            .header p {{
                color: #7f8c8d;
                font-size: 1.2em;
            }}
            .nav-tabs {{
                display: flex;
                background: rgba(255,255,255,0.95);
                border-radius: 15px;
                padding: 10px;
                margin-bottom: 20px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            .nav-tab {{
                flex: 1;
                padding: 15px;
                text-align: center;
                background: transparent;
                border: none;
                border-radius: 10px;
                cursor: pointer;
                font-size: 16px;
                font-weight: 600;
                color: #7f8c8d;
                transition: all 0.3s;
            }}
            .nav-tab.active {{
                background: #667eea;
                color: white;
                transform: translateY(-2px);
            }}
            .nav-tab:hover {{
                background: #f8f9fa;
                transform: translateY(-1px);
            }}
            .nav-tab.active:hover {{
                background: #5a6fd8;
            }}
            .content-section {{
                background: rgba(255,255,255,0.95);
                border-radius: 15px;
                padding: 30px;
                margin-bottom: 20px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                display: none;
            }}
            .content-section.active {{ display: block; }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}
            .stat-card {{
                background: linear-gradient(135deg, #667eea, #764ba2);
                color: white;
                padding: 25px;
                border-radius: 15px;
                text-align: center;
                box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
            }}
            .stat-number {{
                font-size: 2.5em;
                font-weight: bold;
                margin-bottom: 10px;
            }}
            .stat-label {{
                font-size: 1.1em;
                opacity: 0.9;
            }}
            .table-container {{
                overflow-x: auto;
                border-radius: 10px;
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                background: white;
            }}
            th, td {{
                padding: 15px;
                text-align: left;
                border-bottom: 1px solid #e9ecef;
            }}
            th {{
                background: #f8f9fa;
                font-weight: 600;
                color: #2c3e50;
            }}
            tr:hover {{
                background: #f8f9fa;
            }}
            .status-success {{ color: #28a745; font-weight: bold; }}
            .status-warning {{ color: #ffc107; font-weight: bold; }}
            .status-error {{ color: #dc3545; font-weight: bold; }}
            .score {{ 
                font-weight: bold;
                padding: 5px 10px;
                border-radius: 5px;
                color: white;
            }}
            .score-high {{ background: #28a745; }}
            .score-medium {{ background: #ffc107; }}
            .score-low {{ background: #dc3545; }}
            .error-message {{
                background: #f8d7da;
                color: #721c24;
                padding: 15px;
                border-radius: 10px;
                margin-bottom: 20px;
                border: 1px solid #f5c6cb;
            }}
            .refresh-btn {{
                background: #667eea;
                color: white;
                border: none;
                padding: 12px 25px;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                margin-bottom: 20px;
                transition: all 0.3s;
            }}
            .refresh-btn:hover {{
                background: #5a6fd8;
                transform: translateY(-2px);
            }}
            .timestamp {{
                color: #6c757d;
                font-size: 0.9em;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🗄️ KYC Database Viewer</h1>
                <p>Real-time access to KYC verification logs and statistics</p>
            </div>
            
            <div class="nav-tabs">
                <button class="nav-tab active" onclick="showSection('overview')">📊 Overview</button>
                <button class="nav-tab" onclick="showSection('records')">📋 KYC Records</button>
                <button class="nav-tab" onclick="showSection('audit')">🔍 Audit Logs</button>
                <button class="nav-tab" onclick="showSection('raw')">🔧 Raw Data</button>
            </div>
            
            <div id="overview" class="content-section active">
                <h2>📈 Database Overview</h2>
                <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Data</button>
                
                {"<div class='error-message'>❌ " + stats_error + "</div>" if stats_error else ""}
                
                <div class="stats-grid">
                    <div class="stat-card">
                        <div class="stat-number">{stats.get('kyc_records', 0) + stats.get('kyc_simple_logs', 0)}</div>
                        <div class="stat-label">Total KYC Requests</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats.get('recent_verifications', 0)}</div>
                        <div class="stat-label">Last 24 Hours</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats.get('fraud_detection_logs', 0)}</div>
                        <div class="stat-label">Fraud Alerts</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{stats.get('system_audit_logs', 0)}</div>
                        <div class="stat-label">Audit Events</div>
                    </div>
                </div>
                
                <h3>📋 Database Tables</h3>
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Table Name</th>
                                <th>Record Count</th>
                                <th>Description</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>kyc_records</td>
                                <td>{stats.get('kyc_records', 0)}</td>
                                <td>Main KYC verification records</td>
                            </tr>
                            <tr>
                                <td>system_audit_logs</td>
                                <td>{stats.get('system_audit_logs', 0)}</td>
                                <td>System events and audit trail</td>
                            </tr>
                            <tr>
                                <td>fraud_detection_logs</td>
                                <td>{stats.get('fraud_detection_logs', 0)}</td>
                                <td>Fraud detection alerts</td>
                            </tr>
                            <tr>
                                <td>document_analysis</td>
                                <td>{stats.get('document_analysis', 0)}</td>
                                <td>Document verification results</td>
                            </tr>
                            <tr>
                                <td>biometric_analysis</td>
                                <td>{stats.get('biometric_analysis', 0)}</td>
                                <td>Biometric verification data</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div id="records" class="content-section">
                <h2>📋 Recent KYC Verification Records</h2>
                <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Data</button>
                
                {"<div class='error-message'>❌ " + records_error + "</div>" if records_error else ""}
                
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Verification ID</th>
                                <th>Name/Email</th>
                                <th>Score</th>
                                <th>Decision</th>
                                <th>Date</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
    """
    
    # Add KYC records
    if records:
        for record in records:
            verification_id = record.get('verification_id', 'N/A')[:8] + '...'
            name = record.get('full_name', 'N/A')
            email = record.get('email', 'N/A')
            score = record.get('overall_score', 0)
            decision = record.get('decision', 'Unknown')
            created_at = record.get('created_at', 'Unknown')
            status = record.get('status', 'Unknown')
            
            # Determine score class
            score_class = 'score-high' if score >= 80 else 'score-medium' if score >= 60 else 'score-low'
            
            # Determine status class
            if 'Complete' in decision or 'success' in status.lower():
                status_class = 'status-success'
                status_icon = '✅'
            elif 'fail' in decision.lower() or 'fail' in status.lower():
                status_class = 'status-error'
                status_icon = '❌'
            else:
                status_class = 'status-warning'
                status_icon = '⚠️'
            
            html_content += f"""
                            <tr>
                                <td>{verification_id}</td>
                                <td>{name}<br><small class="timestamp">{email}</small></td>
                                <td><span class="score {score_class}">{score}%</span></td>
                                <td><span class="{status_class}">{decision}</span></td>
                                <td class="timestamp">{created_at}</td>
                                <td>{status_icon} {status}</td>
                            </tr>
            """
    else:
        html_content += """
                            <tr>
                                <td colspan="6" style="text-align: center; padding: 40px; color: #6c757d;">
                                    📝 No KYC records found<br>
                                    <small>Complete a KYC verification to see data here</small>
                                </td>
                            </tr>
        """
    
    html_content += f"""
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div id="audit" class="content-section">
                <h2>🔍 System Audit Logs</h2>
                <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Data</button>
                
                {"<div class='error-message'>❌ " + audit_error + "</div>" if audit_error else ""}
                
                <div class="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>Event Type</th>
                                <th>Description</th>
                                <th>Verification ID</th>
                                <th>Timestamp</th>
                                <th>Severity</th>
                            </tr>
                        </thead>
                        <tbody>
    """
    
    # Add audit logs
    if audit_logs:
        for log in audit_logs:
            event_type = log.get('event_type', 'Unknown')
            description = log.get('event_description', 'No description')
            verification_id = log.get('verification_id', 'System')
            timestamp = log.get('timestamp', 'Unknown')
            severity = log.get('severity', 'info')
            
            # Severity styling
            severity_icons = {
                'info': '🔵', 'warning': '🟡', 'error': '🔴', 'critical': '💥'
            }
            severity_icon = severity_icons.get(severity, '⚪')
            
            html_content += f"""
                            <tr>
                                <td>{event_type}</td>
                                <td>{description}</td>
                                <td class="timestamp">{verification_id}</td>
                                <td class="timestamp">{timestamp}</td>
                                <td>{severity_icon} {severity}</td>
                            </tr>
            """
    else:
        html_content += """
                            <tr>
                                <td colspan="5" style="text-align: center; padding: 40px; color: #6c757d;">
                                    📝 No audit logs found<br>
                                    <small>System events will appear here</small>
                                </td>
                            </tr>
        """
    
    html_content += f"""
                        </tbody>
                    </table>
                </div>
            </div>
            
            <div id="raw" class="content-section">
                <h2>🔧 Raw Database Information</h2>
                <button class="refresh-btn" onclick="location.reload()">🔄 Refresh Data</button>
                
                <h3>📊 Statistics</h3>
                <pre style="background: #f8f9fa; padding: 20px; border-radius: 10px; overflow-x: auto;">
{json.dumps(stats, indent=2)}
                </pre>
                
                <h3>📋 Recent Records (Raw)</h3>
                <pre style="background: #f8f9fa; padding: 20px; border-radius: 10px; overflow-x: auto;">
{json.dumps(records[:3], indent=2) if records else "No records found"}
                </pre>
                
                <h3>🔗 API Endpoints</h3>
                <div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
                    <p><strong>Statistics:</strong> <a href="/api/stats" target="_blank">/api/stats</a></p>
                    <p><strong>Records:</strong> <a href="/api/records" target="_blank">/api/records</a></p>
                    <p><strong>Audit Logs:</strong> <a href="/api/audit" target="_blank">/api/audit</a></p>
                </div>
            </div>
        </div>
        
        <script>
            function showSection(sectionId) {{
                // Hide all sections
                document.querySelectorAll('.content-section').forEach(section => {{
                    section.classList.remove('active');
                }});
                
                // Remove active class from all tabs
                document.querySelectorAll('.nav-tab').forEach(tab => {{
                    tab.classList.remove('active');
                }});
                
                // Show selected section
                document.getElementById(sectionId).classList.add('active');
                
                // Add active class to clicked tab
                event.target.classList.add('active');
            }}
            
            // Auto-refresh every 30 seconds
            setInterval(() => {{
                console.log('Auto-refreshing data...');
                location.reload();
            }}, 30000);
        </script>
    </body>
    </html>
    """
    
    return html_content

@app.get("/api/stats")
async def api_stats():
    """API endpoint for statistics"""
    stats, error = get_database_stats()
    if error:
        return {"error": error}
    return {"success": True, "statistics": stats}

@app.get("/api/records")
async def api_records(limit: int = 20):
    """API endpoint for KYC records"""
    records, error = get_kyc_records(limit)
    if error:
        return {"error": error}
    return {"success": True, "records": records}

@app.get("/api/audit")
async def api_audit(limit: int = 15):
    """API endpoint for audit logs"""
    logs, error = get_audit_logs(limit)
    if error:
        return {"error": error}
    return {"success": True, "audit_logs": logs}

@app.get("/health")
async def health():
    """Health check"""
    return {"status": "healthy", "service": "KYC Database Viewer"}

if __name__ == "__main__":
    print("🌐 Starting KYC Database Web Viewer...")
    print("📊 Access your KYC logs at: http://localhost:8090")
    print("🔄 Page auto-refreshes every 30 seconds")
    print("📱 Mobile-friendly responsive design")
    uvicorn.run(app, host="127.0.0.1", port=8090) 
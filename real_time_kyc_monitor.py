#!/usr/bin/env python3
"""
🔄 Real-Time KYC Database Monitor
Shows automatic logging of KYC requests in real-time
"""

import sqlite3
import time
import os
from datetime import datetime
import requests

# Configuration
DATABASE_PATH = "enhanced_kyc.db"
KYC_APP_URL = "http://127.0.0.1:9600"

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def get_database_stats():
    """Get current database statistics"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Total records
        cursor.execute("SELECT COUNT(*) FROM kyc_records")
        total_records = cursor.fetchone()[0]
        
        # Records in last 5 minutes
        cursor.execute("""
            SELECT COUNT(*) FROM kyc_records 
            WHERE datetime(created_at) > datetime('now', '-5 minutes')
        """)
        recent_records = cursor.fetchone()[0]
        
        # Latest 5 records
        cursor.execute("""
            SELECT verification_id, full_name, decision, 
                   ROUND(overall_score, 1) as score, created_at 
            FROM kyc_records 
            ORDER BY created_at DESC 
            LIMIT 5
        """)
        latest_records = cursor.fetchall()
        
        # Status breakdown
        cursor.execute("""
            SELECT decision, COUNT(*) 
            FROM kyc_records 
            GROUP BY decision
        """)
        status_breakdown = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_records': total_records,
            'recent_records': recent_records,
            'latest_records': latest_records,
            'status_breakdown': status_breakdown
        }
    except Exception as e:
        return {'error': str(e)}

def check_kyc_app_status():
    """Check if KYC application is running"""
    try:
        response = requests.get(f"{KYC_APP_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def display_dashboard():
    """Display real-time dashboard"""
    clear_screen()
    
    print("🔄 REAL-TIME KYC DATABASE MONITOR")
    print("=" * 60)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check KYC app status
    app_status = check_kyc_app_status()
    status_icon = "🟢" if app_status else "🔴"
    status_text = "RUNNING" if app_status else "OFFLINE"
    print(f"📊 KYC Application: {status_icon} {status_text}")
    
    if app_status:
        print(f"🌐 Access KYC System: {KYC_APP_URL}")
    
    print()
    
    # Get database stats
    stats = get_database_stats()
    
    if 'error' in stats:
        print(f"❌ Database Error: {stats['error']}")
        return
    
    print("📈 DATABASE STATISTICS:")
    print(f"   📊 Total KYC Records: {stats['total_records']}")
    print(f"   🕐 New Records (Last 5 min): {stats['recent_records']}")
    print()
    
    # Status breakdown
    print("🎯 STATUS BREAKDOWN:")
    for status, count in stats['status_breakdown']:
        status_emoji = {
            'approved': '✅',
            'declined': '❌',
            'manual_review': '⚠️',
            'in_progress': '🔄',
            'pending': '⏳'
        }.get(status, '📄')
        print(f"   {status_emoji} {status.replace('_', ' ').title()}: {count}")
    print()
    
    # Latest records
    print("📋 LATEST KYC RECORDS:")
    print("   ID              | Name                | Status         | Score   | Time")
    print("   " + "-" * 75)
    
    if stats['latest_records']:
        for record in stats['latest_records']:
            verification_id = record[0][:15] + "..."
            name = (record[1][:18] + "...") if len(record[1]) > 18 else record[1]
            decision = record[2]
            score = f"{record[3]}%" if record[3] else "N/A"
            created_at = record[4]
            
            # Format time
            if created_at:
                try:
                    dt = datetime.fromisoformat(created_at)
                    time_str = dt.strftime("%H:%M:%S")
                except:
                    time_str = created_at[-8:] if len(created_at) >= 8 else created_at
            else:
                time_str = "N/A"
            
            print(f"   {verification_id:<15} | {name:<19} | {decision:<14} | {score:<7} | {time_str}")
    else:
        print("   No records found")
    
    print()
    print("🔄 AUTOMATIC LOGGING FEATURES:")
    print("   ✅ Every KYC request gets logged automatically")
    print("   📊 Real-time data capture")
    print("   🎯 No manual intervention required")
    print("   📈 Complete audit trail")
    print()
    print("💡 To test automatic logging:")
    print(f"   1. Visit {KYC_APP_URL}")
    print("   2. Fill out KYC form")
    print("   3. Watch this monitor update automatically!")
    print()
    print("⌨️  Press Ctrl+C to stop monitoring")

def main():
    """Main monitoring loop"""
    print("🚀 Starting Real-Time KYC Database Monitor...")
    print("📊 Monitoring automatic database logging...")
    time.sleep(2)
    
    try:
        while True:
            display_dashboard()
            time.sleep(5)  # Update every 5 seconds
    except KeyboardInterrupt:
        clear_screen()
        print("🛑 Monitoring stopped")
        print("✅ Automatic KYC database logging continues running")
        print("📊 Access your data anytime via:")
        print("   • SQL Interface: http://localhost:8095")
        print("   • Web Viewer: http://localhost:8090")
        print("   • KYC App: http://localhost:9600")

if __name__ == "__main__":
    main() 
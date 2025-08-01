#!/usr/bin/env python3
"""
📊 Google Looker Studio KYC Data Export
Optimized data export for Looker Studio dashboards
"""

import sqlite3
import csv
import os
from datetime import datetime
import json

# Configuration
DATABASE_PATH = "enhanced_kyc.db"
EXPORT_DIR = f"looker_studio_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

def create_looker_studio_export():
    """Create optimized CSV exports for Google Looker Studio"""
    
    print("📊 GOOGLE LOOKER STUDIO KYC DATA EXPORT")
    print("=" * 60)
    
    # Create export directory
    os.makedirs(EXPORT_DIR, exist_ok=True)
    
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        
        # Check available columns
        cursor.execute("PRAGMA table_info(kyc_records)")
        schema = cursor.fetchall()
        available_columns = [col[1] for col in schema]
        
        print(f"📋 Database Schema Detected:")
        print(f"   Available Columns: {len(available_columns)}")
        for col in available_columns:
            print(f"   • {col}")
        print()
        
        # 1. Main KYC Records Export (Optimized for Looker Studio)
        print("📊 [1/4] Exporting Main KYC Records...")
        
        # Build dynamic query based on available columns
        base_columns = []
        calculated_columns = []
        
        # Essential columns
        if 'verification_id' in available_columns:
            base_columns.append('verification_id')
        if 'session_id' in available_columns:
            base_columns.append('session_id')
        if 'full_name' in available_columns:
            base_columns.append('full_name')
        if 'email' in available_columns:
            base_columns.append('email')
        if 'phone' in available_columns:
            base_columns.append('phone')
        if 'document_type' in available_columns:
            base_columns.append('document_type')
        if 'decision' in available_columns:
            base_columns.append('decision')
        if 'created_at' in available_columns:
            base_columns.append('created_at')
            # Add date/time extractions for Looker Studio
            calculated_columns.extend([
                "DATE(created_at) as date_only",
                "strftime('%Y', created_at) as year",
                "strftime('%m', created_at) as month", 
                "strftime('%d', created_at) as day",
                "strftime('%H', created_at) as hour",
                "strftime('%w', created_at) as day_of_week"
            ])
        
        # Decision flags for easy filtering
        if 'decision' in available_columns:
            calculated_columns.extend([
                "CASE WHEN decision = 'approved' THEN 1 ELSE 0 END as is_approved",
                "CASE WHEN decision = 'declined' THEN 1 ELSE 0 END as is_declined", 
                "CASE WHEN decision = 'manual_review' THEN 1 ELSE 0 END as needs_review"
            ])
        
        # Score handling
        score_column = None
        for score_col in ['overall_score', 'final_score', 'score', 'total_score']:
            if score_col in available_columns:
                score_column = score_col
                base_columns.append(score_col)
                calculated_columns.extend([
                    f"CASE WHEN {score_col} >= 90 THEN 'High' WHEN {score_col} >= 70 THEN 'Medium' ELSE 'Low' END as score_category",
                    f"ROUND({score_col}, 1) as score_rounded"
                ])
                break
        
        # Build final query
        all_columns = base_columns + calculated_columns
        query = f"SELECT {', '.join(all_columns)} FROM kyc_records ORDER BY created_at DESC"
        
        cursor.execute(query)
        records = cursor.fetchall()
        
        # Get column names for CSV header
        column_names = [desc[0] for desc in cursor.description]
        
        # Write main records CSV
        main_file = os.path.join(EXPORT_DIR, "kyc_main_records.csv")
        with open(main_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(column_names)
            writer.writerows(records)
        
        print(f"   ✅ Exported {len(records)} records to kyc_main_records.csv")
        
        # 2. Daily Summary for Time Series
        print("📈 [2/4] Creating Daily Summary...")
        
        daily_query = """
        SELECT 
            DATE(created_at) as date,
            COUNT(*) as total_requests,
            SUM(CASE WHEN decision = 'approved' THEN 1 ELSE 0 END) as approved_count,
            SUM(CASE WHEN decision = 'declined' THEN 1 ELSE 0 END) as declined_count,
            SUM(CASE WHEN decision = 'manual_review' THEN 1 ELSE 0 END) as review_count,
            ROUND(AVG(CASE WHEN decision = 'approved' THEN 1.0 ELSE 0.0 END) * 100, 1) as approval_rate
        FROM kyc_records 
        WHERE created_at IS NOT NULL
        GROUP BY DATE(created_at)
        ORDER BY date DESC
        """
        
        cursor.execute(daily_query)
        daily_records = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description]
        
        daily_file = os.path.join(EXPORT_DIR, "kyc_daily_summary.csv")
        with open(daily_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(column_names)
            writer.writerows(daily_records)
        
        print(f"   ✅ Exported {len(daily_records)} daily summaries to kyc_daily_summary.csv")
        
        # 3. Decision Statistics
        print("🎯 [3/4] Creating Decision Statistics...")
        
        stats_query = """
        SELECT 
            decision,
            COUNT(*) as count,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM kyc_records), 1) as percentage
        FROM kyc_records 
        GROUP BY decision
        ORDER BY count DESC
        """
        
        cursor.execute(stats_query)
        stats_records = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description]
        
        stats_file = os.path.join(EXPORT_DIR, "kyc_decision_stats.csv")
        with open(stats_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(column_names)
            writer.writerows(stats_records)
        
        print(f"   ✅ Exported {len(stats_records)} decision categories to kyc_decision_stats.csv")
        
        # 4. Hourly Activity Pattern
        print("⏰ [4/4] Creating Hourly Activity Pattern...")
        
        hourly_query = """
        SELECT 
            strftime('%H', created_at) as hour,
            COUNT(*) as request_count,
            ROUND(AVG(CASE WHEN decision = 'approved' THEN 1.0 ELSE 0.0 END) * 100, 1) as hourly_approval_rate
        FROM kyc_records 
        WHERE created_at IS NOT NULL
        GROUP BY strftime('%H', created_at)
        ORDER BY hour
        """
        
        cursor.execute(hourly_query)
        hourly_records = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description]
        
        hourly_file = os.path.join(EXPORT_DIR, "kyc_hourly_pattern.csv")
        with open(hourly_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(column_names)
            writer.writerows(hourly_records)
        
        print(f"   ✅ Exported {len(hourly_records)} hourly patterns to kyc_hourly_pattern.csv")
        
        conn.close()
        
        # Create Looker Studio Import Guide
        create_import_guide()
        
        # Summary
        print("\n🎉 EXPORT COMPLETE!")
        print(f"📁 Export Location: {EXPORT_DIR}/")
        print(f"📊 Files Created:")
        print(f"   • kyc_main_records.csv ({len(records)} records)")
        print(f"   • kyc_daily_summary.csv ({len(daily_records)} days)")
        print(f"   • kyc_decision_stats.csv ({len(stats_records)} categories)")
        print(f"   • kyc_hourly_pattern.csv ({len(hourly_records)} hours)")
        print(f"   • LOOKER_STUDIO_SETUP_GUIDE.txt (Instructions)")
        
        return EXPORT_DIR
        
    except Exception as e:
        print(f"❌ Export failed: {e}")
        return None

def create_import_guide():
    """Create step-by-step guide for Looker Studio import"""
    
    guide_content = f"""
🌟 GOOGLE LOOKER STUDIO IMPORT GUIDE
=====================================

📊 Your KYC data has been exported and is ready for Looker Studio!

🚀 QUICK START (5 minutes):

1. 📂 UPLOAD YOUR DATA:
   • Go to: https://lookerstudio.google.com/
   • Click "Create" → "Report"
   • Select "Upload a file" 
   • Upload: kyc_main_records.csv (main dataset)

2. 🎨 CREATE YOUR DASHBOARD:
   • Drag charts from the toolbar
   • Use these key fields:
     - Date: created_at, date_only
     - Categories: decision, score_category  
     - Metrics: is_approved, is_declined, score_rounded

3. 📈 SUGGESTED VISUALIZATIONS:

   a) 📊 KPI Scorecard:
      - Total Requests: COUNT(verification_id)
      - Approval Rate: AVG(is_approved) * 100
      - Average Score: AVG(score_rounded)

   b) 📈 Time Series Chart:
      - X-axis: date_only
      - Y-axis: COUNT(verification_id)
      - Breakdown: decision

   c) 🥧 Pie Chart:
      - Dimension: decision
      - Metric: COUNT(verification_id)

   d) 📊 Bar Chart:
      - Dimension: score_category
      - Metric: COUNT(verification_id)

4. 🔄 ADD MORE DATA (Optional):
   • Upload additional CSV files:
     - kyc_daily_summary.csv (for trends)
     - kyc_decision_stats.csv (for breakdowns)
     - kyc_hourly_pattern.csv (for activity analysis)

5. 🎯 ADVANCED FEATURES:
   • Add filters for date ranges
   • Create calculated fields
   • Set up automatic data refresh
   • Share with your team

📋 DATA DICTIONARY:

Main Fields:
• verification_id: Unique KYC request ID
• full_name: Customer name
• decision: approved/declined/manual_review  
• score_rounded: Final verification score
• date_only: Date of verification
• is_approved: 1 if approved, 0 if not

Time Fields:
• year, month, day: Date components
• hour: Hour of day (0-23)
• day_of_week: Day of week (0-6)

Categories:
• score_category: High/Medium/Low based on score
• decision: Final verification decision

🌐 NEXT STEPS:
1. Visit: https://lookerstudio.google.com/
2. Sign in with your Google account
3. Click "Create" → "Report"  
4. Upload your CSV files
5. Start building your dashboard!

💡 PRO TIPS:
• Start with the main records file
• Use date filters for recent data
• Create separate pages for different views
• Share read-only links with stakeholders

🎉 Happy visualizing with Looker Studio!

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Export Directory: {EXPORT_DIR}
"""
    
    guide_file = os.path.join(EXPORT_DIR, "LOOKER_STUDIO_SETUP_GUIDE.txt")
    with open(guide_file, 'w', encoding='utf-8') as f:
        f.write(guide_content)

if __name__ == "__main__":
    export_dir = create_looker_studio_export()
    if export_dir:
        print(f"\n🌟 Ready for Looker Studio!")
        print(f"📁 Open folder: {export_dir}")
        print(f"🌐 Go to: https://lookerstudio.google.com/")
        print(f"📤 Upload: kyc_main_records.csv")
        print(f"🎨 Start creating your dashboard!") 
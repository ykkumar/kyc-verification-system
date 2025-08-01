#!/usr/bin/env python3
"""
KYC Power BI Data Exporter
Exports KYC database data in Power BI compatible formats
Creates CSV files, Excel files, and REST API endpoints for Power BI
"""

import sqlite3
import pandas as pd
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from typing import Dict, List, Any, Optional

app = FastAPI(title="KYC Power BI Data Exporter", description="Export KYC data for Power BI analytics")

class KYCPowerBIExporter:
    def __init__(self, db_path: str = "enhanced_kyc.db"):
        self.db_path = db_path
        self.exports_dir = Path("powerbi_exports")
        self.exports_dir.mkdir(exist_ok=True)
        
    def get_database_connection(self):
        """Get database connection"""
        if not os.path.exists(self.db_path):
            raise FileNotFoundError(f"Database file {self.db_path} not found")
        return sqlite3.connect(self.db_path)
    
    def export_kyc_summary_data(self) -> str:
        """Export KYC summary data for Power BI dashboard"""
        try:
            conn = self.get_database_connection()
            
            # Main KYC records with calculated metrics
            query = """
            SELECT 
                verification_id,
                session_id,
                full_name,
                email,
                phone,
                status,
                decision,
                confidence,
                overall_score,
                final_score,
                reason,
                processing_time_ms,
                documents_uploaded,
                biometric_captured,
                risk_level,
                fraud_indicators,
                verification_steps_completed,
                created_at,
                updated_at,
                -- Calculated fields for Power BI
                CASE 
                    WHEN decision = 'approved' THEN 1 
                    ELSE 0 
                END as is_approved,
                CASE 
                    WHEN decision = 'declined' THEN 1 
                    ELSE 0 
                END as is_declined,
                CASE 
                    WHEN decision = 'manual_review' THEN 1 
                    ELSE 0 
                END as needs_manual_review,
                CASE 
                    WHEN overall_score >= 90 THEN 'High'
                    WHEN overall_score >= 70 THEN 'Medium'
                    ELSE 'Low'
                END as score_category,
                CASE 
                    WHEN processing_time_ms <= 30000 THEN 'Fast'
                    WHEN processing_time_ms <= 60000 THEN 'Medium'
                    ELSE 'Slow'
                END as processing_speed,
                DATE(created_at) as verification_date,
                strftime('%Y-%m', created_at) as verification_month,
                strftime('%Y-%W', created_at) as verification_week,
                strftime('%H', created_at) as verification_hour,
                strftime('%w', created_at) as day_of_week
            FROM kyc_records 
            ORDER BY created_at DESC
            """
            
            df = pd.read_sql_query(query, conn)
            
            # Export to CSV
            csv_path = self.exports_dir / f"kyc_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(csv_path, index=False)
            
            # Export to Excel with multiple sheets
            excel_path = self.exports_dir / f"kyc_analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            with pd.ExcelWriter(excel_path, engine='xlsxwriter') as writer:
                df.to_excel(writer, sheet_name='KYC_Records', index=False)
                
                # Create summary statistics sheet
                summary_stats = self._create_summary_statistics(df)
                summary_stats.to_excel(writer, sheet_name='Summary_Stats', index=False)
                
                # Create time series data
                time_series = self._create_time_series_data(df)
                time_series.to_excel(writer, sheet_name='Time_Series', index=False)
                
                # Create risk analysis data
                risk_analysis = self._create_risk_analysis_data(df)
                risk_analysis.to_excel(writer, sheet_name='Risk_Analysis', index=False)
            
            conn.close()
            
            return {
                "csv_path": str(csv_path),
                "excel_path": str(excel_path),
                "records_exported": len(df),
                "export_timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            raise Exception(f"Export failed: {str(e)}")
    
    def _create_summary_statistics(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create summary statistics for Power BI"""
        stats = []
        
        # Overall statistics
        total_records = len(df)
        approved_count = df['is_approved'].sum()
        declined_count = df['is_declined'].sum()
        manual_review_count = df['needs_manual_review'].sum()
        
        avg_score = df['overall_score'].mean()
        avg_processing_time = df['processing_time_ms'].mean()
        
        stats.extend([
            {"metric": "Total Verifications", "value": total_records, "category": "Volume"},
            {"metric": "Approved", "value": approved_count, "category": "Outcomes"},
            {"metric": "Declined", "value": declined_count, "category": "Outcomes"},
            {"metric": "Manual Review", "value": manual_review_count, "category": "Outcomes"},
            {"metric": "Approval Rate %", "value": round((approved_count/total_records)*100, 2) if total_records > 0 else 0, "category": "Rates"},
            {"metric": "Average Score", "value": round(avg_score, 2), "category": "Performance"},
            {"metric": "Avg Processing Time (ms)", "value": round(avg_processing_time, 2), "category": "Performance"},
        ])
        
        # Risk level breakdown
        risk_counts = df['risk_level'].value_counts()
        for risk_level, count in risk_counts.items():
            stats.append({"metric": f"Risk Level - {risk_level}", "value": count, "category": "Risk"})
        
        return pd.DataFrame(stats)
    
    def _create_time_series_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create time series data for trends"""
        df['created_at'] = pd.to_datetime(df['created_at'])
        
        # Daily aggregations
        daily_stats = df.groupby(df['created_at'].dt.date).agg({
            'verification_id': 'count',
            'is_approved': 'sum',
            'is_declined': 'sum',
            'needs_manual_review': 'sum',
            'overall_score': 'mean',
            'processing_time_ms': 'mean'
        }).reset_index()
        
        daily_stats.columns = ['date', 'total_verifications', 'approved', 'declined', 'manual_review', 'avg_score', 'avg_processing_time']
        daily_stats['approval_rate'] = (daily_stats['approved'] / daily_stats['total_verifications'] * 100).round(2)
        
        return daily_stats
    
    def _create_risk_analysis_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create risk analysis data"""
        risk_analysis = df.groupby(['risk_level', 'score_category']).agg({
            'verification_id': 'count',
            'is_approved': 'sum',
            'processing_time_ms': 'mean',
            'overall_score': 'mean'
        }).reset_index()
        
        risk_analysis.columns = ['risk_level', 'score_category', 'count', 'approved', 'avg_processing_time', 'avg_score']
        risk_analysis['approval_rate'] = (risk_analysis['approved'] / risk_analysis['count'] * 100).round(2)
        
        return risk_analysis

exporter = KYCPowerBIExporter()

@app.get("/")
async def root():
    """Power BI Data Exporter home"""
    return {
        "service": "KYC Power BI Data Exporter",
        "version": "1.0.0",
        "endpoints": [
            "/export/csv - Export KYC data as CSV",
            "/export/excel - Export KYC data as Excel",
            "/api/summary - Get summary statistics",
            "/api/timeseries - Get time series data",
            "/api/risk-analysis - Get risk analysis data",
            "/download/latest-csv - Download latest CSV export",
            "/download/latest-excel - Download latest Excel export"
        ]
    }

@app.post("/export/csv")
async def export_csv():
    """Export KYC data to CSV format"""
    try:
        result = exporter.export_kyc_summary_data()
        return {
            "status": "success",
            "message": "CSV export completed",
            "file_path": result["csv_path"],
            "records": result["records_exported"],
            "timestamp": result["export_timestamp"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/export/excel")
async def export_excel():
    """Export KYC data to Excel format with multiple sheets"""
    try:
        result = exporter.export_kyc_summary_data()
        return {
            "status": "success",
            "message": "Excel export completed",
            "file_path": result["excel_path"],
            "records": result["records_exported"],
            "timestamp": result["export_timestamp"],
            "sheets": ["KYC_Records", "Summary_Stats", "Time_Series", "Risk_Analysis"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/summary")
async def get_summary_data():
    """Get summary statistics for Power BI"""
    try:
        conn = exporter.get_database_connection()
        
        query = """
        SELECT 
            COUNT(*) as total_verifications,
            SUM(CASE WHEN decision = 'approved' THEN 1 ELSE 0 END) as approved,
            SUM(CASE WHEN decision = 'declined' THEN 1 ELSE 0 END) as declined,
            SUM(CASE WHEN decision = 'manual_review' THEN 1 ELSE 0 END) as manual_review,
            AVG(overall_score) as avg_score,
            AVG(processing_time_ms) as avg_processing_time,
            risk_level,
            COUNT(*) as risk_count
        FROM kyc_records
        GROUP BY risk_level
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/timeseries")
async def get_timeseries_data():
    """Get time series data for Power BI charts"""
    try:
        conn = exporter.get_database_connection()
        
        query = """
        SELECT 
            DATE(created_at) as date,
            COUNT(*) as total_verifications,
            SUM(CASE WHEN decision = 'approved' THEN 1 ELSE 0 END) as approved,
            SUM(CASE WHEN decision = 'declined' THEN 1 ELSE 0 END) as declined,
            AVG(overall_score) as avg_score,
            AVG(processing_time_ms) as avg_processing_time
        FROM kyc_records
        GROUP BY DATE(created_at)
        ORDER BY date DESC
        LIMIT 30
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/risk-analysis")
async def get_risk_analysis():
    """Get risk analysis data for Power BI"""
    try:
        conn = exporter.get_database_connection()
        
        query = """
        SELECT 
            risk_level,
            COUNT(*) as count,
            SUM(CASE WHEN decision = 'approved' THEN 1 ELSE 0 END) as approved,
            AVG(overall_score) as avg_score,
            AVG(processing_time_ms) as avg_processing_time,
            AVG(confidence) as avg_confidence
        FROM kyc_records
        GROUP BY risk_level
        """
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        return df.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/latest-csv")
async def download_latest_csv():
    """Download the latest CSV export"""
    try:
        csv_files = list(exporter.exports_dir.glob("kyc_summary_*.csv"))
        if not csv_files:
            raise HTTPException(status_code=404, detail="No CSV exports found")
        
        latest_csv = max(csv_files, key=os.path.getctime)
        return FileResponse(latest_csv, filename=latest_csv.name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download/latest-excel")
async def download_latest_excel():
    """Download the latest Excel export"""
    try:
        excel_files = list(exporter.exports_dir.glob("kyc_analytics_*.xlsx"))
        if not excel_files:
            raise HTTPException(status_code=404, detail="No Excel exports found")
        
        latest_excel = max(excel_files, key=os.path.getctime)
        return FileResponse(latest_excel, filename=latest_excel.name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        conn = exporter.get_database_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM kyc_records")
        record_count = cursor.fetchone()[0]
        conn.close()
        
        return {
            "status": "healthy",
            "database_connected": True,
            "total_records": record_count,
            "export_directory": str(exporter.exports_dir),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

if __name__ == "__main__":
    print("🚀 Starting KYC Power BI Data Exporter...")
    print("📊 Export KYC data for Power BI analytics")
    print("🔗 Access at: http://localhost:8085")
    print("📈 Features: CSV/Excel export, REST API, Real-time data")
    uvicorn.run(app, host="127.0.0.1", port=8085) 
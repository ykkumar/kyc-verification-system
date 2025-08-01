"""
Simple Database Models - Windows Compatible
SQLite-only models without PostgreSQL dependencies
"""

import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


class SimpleDatabase:
    """
    Simple SQLite database wrapper
    """
    
    def __init__(self, db_path: str = "simple_kyc.db"):
        """Initialize simple database"""
        self.db_path = db_path
        self.connection = None
        self._initialize_database()
        logger.info("🗄️ Simple Database initialized")
    
    def _initialize_database(self):
        """Create database tables if they don't exist"""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row  # Enable dict-like access
            
            # Create verification records table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS verification_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT UNIQUE NOT NULL,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    reason TEXT,
                    processing_time_ms REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    documents_info TEXT,
                    analysis_data TEXT
                )
            ''')
            
            # Create performance logs table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS performance_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT NOT NULL,
                    processing_time_ms REAL NOT NULL,
                    result TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    personal_info TEXT,
                    error_message TEXT
                )
            ''')
            
            # Create audit logs table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    event_description TEXT NOT NULL,
                    verification_id TEXT,
                    timestamp TEXT NOT NULL,
                    event_data TEXT,
                    severity TEXT DEFAULT 'info'
                )
            ''')
            
            self.connection.commit()
            logger.info("✅ Database tables created/verified")
            
        except Exception as e:
            logger.error(f"❌ Database initialization failed: {e}")
            raise
    
    async def connect(self):
        """Connect to database (for compatibility)"""
        if not self.connection:
            self._initialize_database()
    
    async def disconnect(self):
        """Disconnect from database"""
        if self.connection:
            self.connection.close()
            self.connection = None
    
    async def fetch_one(self, query: str, params: Dict[str, Any] = None) -> Optional[Dict]:
        """Fetch one record"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            row = cursor.fetchone()
            return dict(row) if row else None
            
        except Exception as e:
            logger.error(f"Database fetch_one error: {e}")
            return None
    
    async def fetch_all(self, query: str, params: Dict[str, Any] = None) -> List[Dict]:
        """Fetch all records"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            rows = cursor.fetchall()
            return [dict(row) for row in rows] if rows else []
            
        except Exception as e:
            logger.error(f"Database fetch_all error: {e}")
            return []
    
    async def execute(self, query: str, params: Dict[str, Any] = None) -> bool:
        """Execute a query"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            self.connection.commit()
            return True
            
        except Exception as e:
            logger.error(f"Database execute error: {e}")
            return False


# Global database instance
database = SimpleDatabase()


# Utility functions
async def save_verification_record(verification_data: Dict[str, Any]) -> str:
    """Save verification record to database"""
    try:
        query = '''
            INSERT INTO verification_records 
            (verification_id, full_name, email, phone, decision, confidence, reason,
             processing_time_ms, created_at, documents_info, analysis_data)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        params = (
            verification_data.get("verification_id"),
            verification_data.get("full_name", ""),
            verification_data.get("email", ""),
            verification_data.get("phone", ""),
            verification_data.get("decision", ""),
            verification_data.get("confidence", 0.0),
            verification_data.get("reason", ""),
            verification_data.get("processing_time_ms", 0.0),
            datetime.now().isoformat(),
            json.dumps(verification_data.get("documents_info", {})),
            json.dumps(verification_data.get("analysis_data", {}))
        )
        
        cursor = database.connection.cursor()
        cursor.execute(query, params)
        database.connection.commit()
        
        return verification_data.get("verification_id", "")
        
    except Exception as e:
        logger.error(f"Failed to save verification record: {e}")
        raise


async def log_audit_event(event_type: str, description: str, verification_id: str = None, 
                         event_data: Dict = None, severity: str = "info") -> None:
    """Log audit event to database"""
    try:
        query = '''
            INSERT INTO audit_logs (event_type, event_description, verification_id, 
                                  timestamp, event_data, severity)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        
        params = (
            event_type,
            description,
            verification_id,
            datetime.now().isoformat(),
            json.dumps(event_data) if event_data else None,
            severity
        )
        
        cursor = database.connection.cursor()
        cursor.execute(query, params)
        database.connection.commit()
        
    except Exception as e:
        logger.error(f"Failed to log audit event: {e}")


async def log_performance_data(verification_id: str, processing_time: float, 
                              result: str, personal_info: Dict[str, Any], 
                              error_message: str = None) -> None:
    """Log performance data to database"""
    try:
        query = '''
            INSERT INTO performance_logs (verification_id, processing_time_ms, result,
                                        timestamp, personal_info, error_message)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        
        params = (
            verification_id,
            processing_time,
            result,
            datetime.now().isoformat(),
            json.dumps(personal_info),
            error_message
        )
        
        cursor = database.connection.cursor()
        cursor.execute(query, params)
        database.connection.commit()
        
    except Exception as e:
        logger.error(f"Failed to log performance data: {e}")


async def get_verification_by_id(verification_id: str) -> Optional[Dict[str, Any]]:
    """Get verification record by ID"""
    try:
        query = "SELECT * FROM verification_records WHERE verification_id = ?"
        cursor = database.connection.cursor()
        cursor.execute(query, (verification_id,))
        
        row = cursor.fetchone()
        if row:
            result = dict(row)
            # Parse JSON fields
            if result.get("documents_info"):
                result["documents_info"] = json.loads(result["documents_info"])
            if result.get("analysis_data"):
                result["analysis_data"] = json.loads(result["analysis_data"])
            return result
        
        return None
        
    except Exception as e:
        logger.error(f"Failed to get verification by ID: {e}")
        return None


async def get_recent_verifications(limit: int = 50) -> List[Dict[str, Any]]:
    """Get recent verification records"""
    try:
        query = '''
            SELECT * FROM verification_records 
            ORDER BY created_at DESC 
            LIMIT ?
        '''
        
        cursor = database.connection.cursor()
        cursor.execute(query, (limit,))
        
        rows = cursor.fetchall()
        results = []
        
        for row in rows:
            result = dict(row)
            # Parse JSON fields
            if result.get("documents_info"):
                try:
                    result["documents_info"] = json.loads(result["documents_info"])
                except:
                    result["documents_info"] = {}
            if result.get("analysis_data"):
                try:
                    result["analysis_data"] = json.loads(result["analysis_data"])
                except:
                    result["analysis_data"] = {}
            results.append(result)
        
        return results
        
    except Exception as e:
        logger.error(f"Failed to get recent verifications: {e}")
        return []


async def get_performance_stats() -> Dict[str, Any]:
    """Get performance statistics"""
    try:
        # Get total count
        cursor = database.connection.cursor()
        cursor.execute("SELECT COUNT(*) as total FROM performance_logs")
        total = cursor.fetchone()["total"]
        
        # Get successful count
        cursor.execute("SELECT COUNT(*) as successful FROM performance_logs WHERE error_message IS NULL")
        successful = cursor.fetchone()["successful"]
        
        # Get average processing time
        cursor.execute("SELECT AVG(processing_time_ms) as avg_time FROM performance_logs WHERE error_message IS NULL")
        avg_time_row = cursor.fetchone()
        avg_time = avg_time_row["avg_time"] if avg_time_row["avg_time"] else 0
        
        # Get decision distribution
        cursor.execute("SELECT result, COUNT(*) as count FROM performance_logs GROUP BY result")
        decision_rows = cursor.fetchall()
        decision_distribution = {row["result"]: row["count"] for row in decision_rows}
        
        return {
            "total_verifications": total,
            "successful_verifications": successful,
            "error_count": total - successful,
            "success_rate": successful / total if total > 0 else 0,
            "average_duration_ms": round(avg_time, 2),
            "decision_distribution": decision_distribution,
            "last_updated": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get performance stats: {e}")
        return {
            "total_verifications": 0,
            "successful_verifications": 0,
            "error_count": 0,
            "success_rate": 0,
            "average_duration_ms": 0,
            "decision_distribution": {},
            "error": str(e)
        }


# Initialize database on import
def create_tables():
    """Create database tables"""
    try:
        database._initialize_database()
        logger.info("✅ Database tables created successfully")
    except Exception as e:
        logger.error(f"❌ Failed to create tables: {e}")


def initialize_default_config():
    """Initialize default configuration (compatibility function)"""
    try:
        # Log system initialization
        cursor = database.connection.cursor()
        cursor.execute('''
            INSERT INTO audit_logs (event_type, event_description, timestamp, severity)
            VALUES (?, ?, ?, ?)
        ''', (
            "system_init",
            "KYC verification system initialized with simple database",
            datetime.now().isoformat(),
            "info"
        ))
        database.connection.commit()
        logger.info("✅ Default configuration initialized")
    except Exception as e:
        logger.error(f"❌ Failed to initialize configuration: {e}")


if __name__ == "__main__":
    create_tables()
    initialize_default_config() 
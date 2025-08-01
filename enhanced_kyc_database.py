#!/usr/bin/env python3
"""
Enhanced KYC Database System with Fraud Detection
Comprehensive logging and unique ID management for KYC verifications
"""

import sqlite3
import json
import os
import uuid
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
import logging

logger = logging.getLogger(__name__)

class EnhancedKYCDatabase:
    """
    Enhanced KYC Database with fraud detection and comprehensive logging
    """
    
    def __init__(self, db_path: str = "enhanced_kyc.db"):
        """Initialize enhanced KYC database"""
        self.db_path = db_path
        self.connection = None
        self._initialize_database()
        logger.info("🚀 Enhanced KYC Database initialized")
    
    def _initialize_database(self):
        """Create enhanced database tables"""
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            
            # Enhanced KYC Records Table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS kyc_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT UNIQUE NOT NULL,
                    session_id TEXT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    overall_score REAL NOT NULL,
                    reason TEXT,
                    processing_time_ms REAL NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    documents_uploaded INTEGER DEFAULT 0,
                    biometric_captured BOOLEAN DEFAULT 0,
                    risk_level TEXT DEFAULT 'low',
                    fraud_indicators TEXT,
                    verification_steps_completed TEXT,
                    documents_metadata TEXT,
                    biometric_data TEXT,
                    analysis_results TEXT,
                    masked_data_applied BOOLEAN DEFAULT 0,
                    status TEXT DEFAULT 'completed'
                )
            ''')
            
            # Fraud Detection Logs Table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS fraud_detection_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT NOT NULL,
                    fraud_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    description TEXT NOT NULL,
                    detected_at TEXT NOT NULL,
                    fraud_score REAL NOT NULL,
                    detection_method TEXT NOT NULL,
                    raw_data TEXT,
                    action_taken TEXT,
                    false_positive BOOLEAN DEFAULT 0,
                    reviewed_by TEXT,
                    reviewed_at TEXT,
                    review_notes TEXT,
                    FOREIGN KEY (verification_id) REFERENCES kyc_records (verification_id)
                )
            ''')
            
            # Document Analysis Table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS document_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT NOT NULL,
                    document_type TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_size INTEGER NOT NULL,
                    file_hash TEXT NOT NULL,
                    upload_timestamp TEXT NOT NULL,
                    authenticity_score REAL NOT NULL,
                    quality_score REAL NOT NULL,
                    tampering_detected BOOLEAN DEFAULT 0,
                    fraud_indicators TEXT,
                    extracted_data TEXT,
                    analysis_metadata TEXT,
                    FOREIGN KEY (verification_id) REFERENCES kyc_records (verification_id)
                )
            ''')
            
            # Biometric Analysis Table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS biometric_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT NOT NULL,
                    biometric_type TEXT NOT NULL,
                    capture_timestamp TEXT NOT NULL,
                    liveness_score REAL NOT NULL,
                    quality_score REAL NOT NULL,
                    authenticity_score REAL NOT NULL,
                    spoof_detected BOOLEAN DEFAULT 0,
                    face_match_score REAL,
                    biometric_hash TEXT,
                    analysis_metadata TEXT,
                    FOREIGN KEY (verification_id) REFERENCES kyc_records (verification_id)
                )
            ''')
            
            # System Audit Logs Table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS system_audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    event_category TEXT NOT NULL,
                    event_description TEXT NOT NULL,
                    verification_id TEXT,
                    user_identifier TEXT,
                    timestamp TEXT NOT NULL,
                    event_data TEXT,
                    severity TEXT DEFAULT 'info',
                    source_ip TEXT,
                    user_agent TEXT,
                    session_id TEXT
                )
            ''')
            
            # Performance Monitoring Table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS performance_monitoring (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    verification_id TEXT NOT NULL,
                    operation_type TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    duration_ms REAL NOT NULL,
                    cpu_usage REAL,
                    memory_usage REAL,
                    success BOOLEAN NOT NULL,
                    error_message TEXT,
                    FOREIGN KEY (verification_id) REFERENCES kyc_records (verification_id)
                )
            ''')
            
            # Create indexes for better performance
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_kyc_verification_id ON kyc_records(verification_id)",
                "CREATE INDEX IF NOT EXISTS idx_kyc_email ON kyc_records(email)",
                "CREATE INDEX IF NOT EXISTS idx_kyc_phone ON kyc_records(phone)",
                "CREATE INDEX IF NOT EXISTS idx_kyc_created_at ON kyc_records(created_at)",
                "CREATE INDEX IF NOT EXISTS idx_fraud_verification_id ON fraud_detection_logs(verification_id)",
                "CREATE INDEX IF NOT EXISTS idx_fraud_severity ON fraud_detection_logs(severity)",
                "CREATE INDEX IF NOT EXISTS idx_fraud_detected_at ON fraud_detection_logs(detected_at)",
                "CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON system_audit_logs(timestamp)",
                "CREATE INDEX IF NOT EXISTS idx_audit_event_type ON system_audit_logs(event_type)"
            ]
            
            for index in indexes:
                self.connection.execute(index)
            
            self.connection.commit()
            logger.info("✅ Enhanced database tables and indexes created")
            
        except Exception as e:
            logger.error(f"❌ Enhanced database initialization failed: {e}")
            raise
    
    async def create_kyc_record(self, verification_data: Dict[str, Any]) -> str:
        """Create a new KYC record with unique verification ID"""
        try:
            verification_id = verification_data.get("verification_id") or str(uuid.uuid4())
            current_time = datetime.now().isoformat()
            
            # Extract fraud indicators if any
            fraud_indicators = verification_data.get("fraud_indicators", [])
            fraud_indicators_json = json.dumps(fraud_indicators) if fraud_indicators else None
            
            query = '''
                INSERT INTO kyc_records (
                    verification_id, session_id, full_name, email, phone, decision, 
                    confidence, overall_score, reason, processing_time_ms, created_at, 
                    updated_at, ip_address, user_agent, documents_uploaded, 
                    biometric_captured, risk_level, fraud_indicators, 
                    verification_steps_completed, documents_metadata, biometric_data, 
                    analysis_results, masked_data_applied, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            params = (
                verification_id,
                verification_data.get("session_id"),
                verification_data.get("full_name", ""),
                verification_data.get("email", ""),
                verification_data.get("phone", ""),
                verification_data.get("decision", "pending"),
                verification_data.get("confidence", 0.0),
                verification_data.get("overall_score", 0.0),
                verification_data.get("reason", ""),
                verification_data.get("processing_time_ms", 0.0),
                current_time,
                current_time,
                verification_data.get("ip_address"),
                verification_data.get("user_agent"),
                verification_data.get("documents_uploaded", 0),
                verification_data.get("biometric_captured", False),
                verification_data.get("risk_level", "low"),
                fraud_indicators_json,
                json.dumps(verification_data.get("verification_steps_completed", [])),
                json.dumps(verification_data.get("documents_metadata", {})),
                json.dumps(verification_data.get("biometric_data", {})),
                json.dumps(verification_data.get("analysis_results", {})),
                verification_data.get("masked_data_applied", False),
                verification_data.get("status", "completed")
            )
            
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            self.connection.commit()
            
            # Log the creation event
            await self.log_audit_event(
                "kyc_record_created",
                "system",
                f"New KYC record created with ID: {verification_id}",
                verification_id,
                {"decision": verification_data.get("decision"), "risk_level": verification_data.get("risk_level")},
                "info"
            )
            
            logger.info(f"✅ KYC record created: {verification_id}")
            return verification_id
            
        except Exception as e:
            logger.error(f"❌ Failed to create KYC record: {e}")
            raise
    
    async def log_fraud_detection(self, verification_id: str, fraud_type: str, 
                                 severity: str, description: str, fraud_score: float,
                                 detection_method: str, raw_data: Dict = None,
                                 action_taken: str = None) -> int:
        """Log fraud detection event"""
        try:
            query = '''
                INSERT INTO fraud_detection_logs (
                    verification_id, fraud_type, severity, description, detected_at,
                    fraud_score, detection_method, raw_data, action_taken
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            params = (
                verification_id,
                fraud_type,
                severity,
                description,
                datetime.now().isoformat(),
                fraud_score,
                detection_method,
                json.dumps(raw_data) if raw_data else None,
                action_taken
            )
            
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            fraud_log_id = cursor.lastrowid
            self.connection.commit()
            
            # Also log in system audit
            await self.log_audit_event(
                "fraud_detected",
                "security",
                f"Fraud detected: {fraud_type} - {description}",
                verification_id,
                {
                    "fraud_type": fraud_type,
                    "severity": severity,
                    "fraud_score": fraud_score,
                    "detection_method": detection_method
                },
                severity
            )
            
            logger.warning(f"🚨 Fraud detected for {verification_id}: {fraud_type} (Score: {fraud_score})")
            return fraud_log_id
            
        except Exception as e:
            logger.error(f"❌ Failed to log fraud detection: {e}")
            raise
    
    async def log_document_analysis(self, verification_id: str, document_type: str,
                                   filename: str, file_size: int, file_hash: str,
                                   authenticity_score: float, quality_score: float,
                                   tampering_detected: bool = False, 
                                   fraud_indicators: List[str] = None,
                                   extracted_data: Dict = None,
                                   analysis_metadata: Dict = None) -> int:
        """Log document analysis results"""
        try:
            query = '''
                INSERT INTO document_analysis (
                    verification_id, document_type, filename, file_size, file_hash,
                    upload_timestamp, authenticity_score, quality_score, 
                    tampering_detected, fraud_indicators, extracted_data, analysis_metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            params = (
                verification_id,
                document_type,
                filename,
                file_size,
                file_hash,
                datetime.now().isoformat(),
                authenticity_score,
                quality_score,
                tampering_detected,
                json.dumps(fraud_indicators) if fraud_indicators else None,
                json.dumps(extracted_data) if extracted_data else None,
                json.dumps(analysis_metadata) if analysis_metadata else None
            )
            
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            analysis_id = cursor.lastrowid
            self.connection.commit()
            
            # Log fraud if tampering detected or low authenticity
            if tampering_detected or authenticity_score < 0.5:
                await self.log_fraud_detection(
                    verification_id,
                    "document_tampering" if tampering_detected else "document_authenticity",
                    "high" if tampering_detected else "medium",
                    f"Document analysis detected issues: Authenticity={authenticity_score:.2f}, Tampering={tampering_detected}",
                    1.0 - authenticity_score,
                    "document_analysis_engine",
                    {
                        "document_type": document_type,
                        "authenticity_score": authenticity_score,
                        "quality_score": quality_score,
                        "tampering_detected": tampering_detected
                    },
                    "flagged_for_review"
                )
            
            logger.info(f"📄 Document analysis logged for {verification_id}: {document_type}")
            return analysis_id
            
        except Exception as e:
            logger.error(f"❌ Failed to log document analysis: {e}")
            raise
    
    async def log_biometric_analysis(self, verification_id: str, biometric_type: str,
                                    liveness_score: float, quality_score: float,
                                    authenticity_score: float, spoof_detected: bool = False,
                                    face_match_score: float = None, biometric_hash: str = None,
                                    analysis_metadata: Dict = None) -> int:
        """Log biometric analysis results"""
        try:
            query = '''
                INSERT INTO biometric_analysis (
                    verification_id, biometric_type, capture_timestamp, liveness_score,
                    quality_score, authenticity_score, spoof_detected, face_match_score,
                    biometric_hash, analysis_metadata
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            params = (
                verification_id,
                biometric_type,
                datetime.now().isoformat(),
                liveness_score,
                quality_score,
                authenticity_score,
                spoof_detected,
                face_match_score,
                biometric_hash,
                json.dumps(analysis_metadata) if analysis_metadata else None
            )
            
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            analysis_id = cursor.lastrowid
            self.connection.commit()
            
            # Log fraud if spoofing detected or low scores
            if spoof_detected or liveness_score < 0.6 or authenticity_score < 0.7:
                await self.log_fraud_detection(
                    verification_id,
                    "biometric_spoofing" if spoof_detected else "biometric_quality",
                    "high" if spoof_detected else "medium",
                    f"Biometric analysis detected issues: Liveness={liveness_score:.2f}, Authenticity={authenticity_score:.2f}, Spoof={spoof_detected}",
                    max(1.0 - liveness_score, 1.0 - authenticity_score),
                    "biometric_analysis_engine",
                    {
                        "biometric_type": biometric_type,
                        "liveness_score": liveness_score,
                        "quality_score": quality_score,
                        "authenticity_score": authenticity_score,
                        "spoof_detected": spoof_detected
                    },
                    "flagged_for_review"
                )
            
            logger.info(f"👤 Biometric analysis logged for {verification_id}: {biometric_type}")
            return analysis_id
            
        except Exception as e:
            logger.error(f"❌ Failed to log biometric analysis: {e}")
            raise
    
    async def log_audit_event(self, event_type: str, event_category: str, 
                             description: str, verification_id: str = None,
                             event_data: Dict = None, severity: str = "info",
                             source_ip: str = None, user_agent: str = None,
                             session_id: str = None, user_identifier: str = None) -> int:
        """Log system audit event"""
        try:
            query = '''
                INSERT INTO system_audit_logs (
                    event_type, event_category, event_description, verification_id,
                    user_identifier, timestamp, event_data, severity, source_ip,
                    user_agent, session_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            
            params = (
                event_type,
                event_category,
                description,
                verification_id,
                user_identifier,
                datetime.now().isoformat(),
                json.dumps(event_data) if event_data else None,
                severity,
                source_ip,
                user_agent,
                session_id
            )
            
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            audit_id = cursor.lastrowid
            self.connection.commit()
            
            return audit_id
            
        except Exception as e:
            logger.error(f"❌ Failed to log audit event: {e}")
            raise
    
    async def get_kyc_record(self, verification_id: str) -> Optional[Dict[str, Any]]:
        """Get KYC record by verification ID"""
        try:
            query = "SELECT * FROM kyc_records WHERE verification_id = ?"
            cursor = self.connection.cursor()
            cursor.execute(query, (verification_id,))
            
            row = cursor.fetchone()
            if row:
                result = dict(row)
                # Parse JSON fields
                for json_field in ['fraud_indicators', 'verification_steps_completed', 
                                 'documents_metadata', 'biometric_data', 'analysis_results']:
                    if result.get(json_field):
                        try:
                            result[json_field] = json.loads(result[json_field])
                        except:
                            result[json_field] = {}
                return result
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Failed to get KYC record: {e}")
            return None
    
    async def get_fraud_logs(self, verification_id: str = None, 
                           severity: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get fraud detection logs"""
        try:
            query = "SELECT * FROM fraud_detection_logs WHERE 1=1"
            params = []
            
            if verification_id:
                query += " AND verification_id = ?"
                params.append(verification_id)
            
            if severity:
                query += " AND severity = ?"
                params.append(severity)
            
            query += " ORDER BY detected_at DESC LIMIT ?"
            params.append(limit)
            
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            
            rows = cursor.fetchall()
            results = []
            
            for row in rows:
                result = dict(row)
                if result.get("raw_data"):
                    try:
                        result["raw_data"] = json.loads(result["raw_data"])
                    except:
                        result["raw_data"] = {}
                results.append(result)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Failed to get fraud logs: {e}")
            return []
    
    async def get_comprehensive_stats(self) -> Dict[str, Any]:
        """Get comprehensive KYC and fraud detection statistics"""
        try:
            cursor = self.connection.cursor()
            
            # KYC Stats
            cursor.execute("SELECT COUNT(*) as total FROM kyc_records")
            total_kyc = cursor.fetchone()["total"]
            
            cursor.execute("SELECT decision, COUNT(*) as count FROM kyc_records GROUP BY decision")
            decision_rows = cursor.fetchall()
            decision_distribution = {row["decision"]: row["count"] for row in decision_rows}
            
            cursor.execute("SELECT risk_level, COUNT(*) as count FROM kyc_records GROUP BY risk_level")
            risk_rows = cursor.fetchall()
            risk_distribution = {row["risk_level"]: row["count"] for row in risk_rows}
            
            # Fraud Stats
            cursor.execute("SELECT COUNT(*) as total FROM fraud_detection_logs")
            total_fraud = cursor.fetchone()["total"]
            
            cursor.execute("SELECT fraud_type, COUNT(*) as count FROM fraud_detection_logs GROUP BY fraud_type")
            fraud_type_rows = cursor.fetchall()
            fraud_type_distribution = {row["fraud_type"]: row["count"] for row in fraud_type_rows}
            
            cursor.execute("SELECT severity, COUNT(*) as count FROM fraud_detection_logs GROUP BY severity")
            severity_rows = cursor.fetchall()
            fraud_severity_distribution = {row["severity"]: row["count"] for row in severity_rows}
            
            # Recent activity
            cursor.execute("""
                SELECT COUNT(*) as count FROM kyc_records 
                WHERE created_at > datetime('now', '-24 hours')
            """)
            recent_kyc = cursor.fetchone()["count"]
            
            cursor.execute("""
                SELECT COUNT(*) as count FROM fraud_detection_logs 
                WHERE detected_at > datetime('now', '-24 hours')
            """)
            recent_fraud = cursor.fetchone()["count"]
            
            return {
                "kyc_statistics": {
                    "total_verifications": total_kyc,
                    "decision_distribution": decision_distribution,
                    "risk_distribution": risk_distribution,
                    "recent_24h": recent_kyc
                },
                "fraud_statistics": {
                    "total_fraud_events": total_fraud,
                    "fraud_type_distribution": fraud_type_distribution,
                    "severity_distribution": fraud_severity_distribution,
                    "recent_24h": recent_fraud,
                    "fraud_rate": (total_fraud / total_kyc * 100) if total_kyc > 0 else 0
                },
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get comprehensive stats: {e}")
            return {
                "kyc_statistics": {},
                "fraud_statistics": {},
                "error": str(e)
            }

# Global enhanced database instance
enhanced_database = EnhancedKYCDatabase()

# Utility functions for easy integration
async def create_verification_record(verification_data: Dict[str, Any]) -> str:
    """Create a new verification record with unique ID"""
    return await enhanced_database.create_kyc_record(verification_data)

async def log_fraud_event(verification_id: str, fraud_type: str, severity: str, 
                         description: str, fraud_score: float, detection_method: str,
                         raw_data: Dict = None, action_taken: str = None) -> int:
    """Log a fraud detection event"""
    return await enhanced_database.log_fraud_detection(
        verification_id, fraud_type, severity, description, fraud_score,
        detection_method, raw_data, action_taken
    )

async def get_verification_record(verification_id: str) -> Optional[Dict[str, Any]]:
    """Get verification record by ID"""
    return await enhanced_database.get_kyc_record(verification_id)

async def get_fraud_events(verification_id: str = None, severity: str = None) -> List[Dict[str, Any]]:
    """Get fraud detection events"""
    return await enhanced_database.get_fraud_logs(verification_id, severity)

async def get_system_statistics() -> Dict[str, Any]:
    """Get comprehensive system statistics"""
    return await enhanced_database.get_comprehensive_stats()

if __name__ == "__main__":
    # Initialize database
    enhanced_database._initialize_database()
    print("✅ Enhanced KYC Database with Fraud Detection initialized!") 
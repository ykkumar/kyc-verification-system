#!/usr/bin/env python3
"""
KYC Database Logger - Comprehensive Logging for All KYC Requests
Integrates with enhanced_kyc_database for complete audit trails
"""

import asyncio
import json
import hashlib
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import logging
from pathlib import Path

# Import existing database functionality
try:
    from enhanced_kyc_database import EnhancedKYCDatabase
    ENHANCED_DB_AVAILABLE = True
except ImportError:
    ENHANCED_DB_AVAILABLE = False
    print("⚠️ Enhanced database not available, using fallback logging")

logger = logging.getLogger(__name__)

class KYCRequestLogger:
    """
    Comprehensive KYC Request Logger
    Tracks all verification attempts, successes, failures, and errors
    """
    
    def __init__(self, db_path: str = "enhanced_kyc.db"):
        """Initialize KYC request logger"""
        self.db_path = db_path
        self.enhanced_db = None
        
        if ENHANCED_DB_AVAILABLE:
            try:
                self.enhanced_db = EnhancedKYCDatabase(db_path)
                logger.info("✅ KYC Request Logger initialized with enhanced database")
            except Exception as e:
                logger.error(f"❌ Failed to initialize enhanced database: {e}")
                self.enhanced_db = None
        
        # Create simple fallback logging if enhanced DB unavailable
        if not self.enhanced_db:
            self._setup_fallback_logging()
    
    def _setup_fallback_logging(self):
        """Setup simple file-based logging as fallback"""
        import sqlite3
        
        try:
            self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.connection.row_factory = sqlite3.Row
            
            # Create simple KYC logs table
            self.connection.execute('''
                CREATE TABLE IF NOT EXISTS kyc_simple_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    verification_id TEXT,
                    timestamp TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    user_data TEXT,
                    error_details TEXT,
                    final_score INTEGER,
                    decision TEXT,
                    ip_address TEXT,
                    user_agent TEXT
                )
            ''')
            self.connection.commit()
            logger.info("✅ Fallback logging database initialized")
            
        except Exception as e:
            logger.error(f"❌ Failed to setup fallback logging: {e}")
    
    async def log_kyc_request_start(self, session_id: str, user_data: Dict[str, Any], 
                                  request_info: Dict[str, Any] = None) -> str:
        """
        Log the start of a KYC verification request
        Returns verification_id for tracking
        """
        verification_id = str(uuid.uuid4())
        
        try:
            # Enhanced logging if available
            if self.enhanced_db:
                await self._log_enhanced_start(verification_id, session_id, user_data, request_info)
            else:
                await self._log_simple_start(verification_id, session_id, user_data, request_info)
            
            logger.info(f"🚀 KYC request started: {verification_id} for session {session_id}")
            return verification_id
            
        except Exception as e:
            logger.error(f"❌ Failed to log KYC request start: {e}")
            return verification_id  # Return ID even if logging fails
    
    async def log_kyc_request_complete(self, verification_id: str, session_id: str, 
                                     result_data: Dict[str, Any]):
        """Log successful completion of KYC verification"""
        try:
            if self.enhanced_db:
                await self._log_enhanced_complete(verification_id, session_id, result_data)
            else:
                await self._log_simple_complete(verification_id, session_id, result_data)
            
            status = result_data.get('status_title', 'Unknown')
            score = result_data.get('final_score', 0)
            logger.info(f"✅ KYC request completed: {verification_id} - {status} (Score: {score})")
            
        except Exception as e:
            logger.error(f"❌ Failed to log KYC completion: {e}")
    
    async def log_kyc_request_failed(self, verification_id: str, session_id: str, 
                                   error_details: Dict[str, Any], step: str = "unknown"):
        """Log failed KYC verification"""
        try:
            if self.enhanced_db:
                await self._log_enhanced_failure(verification_id, session_id, error_details, step)
            else:
                await self._log_simple_failure(verification_id, session_id, error_details, step)
            
            error_type = error_details.get('error_type', 'Unknown')
            logger.warning(f"⚠️ KYC request failed: {verification_id} at step {step} - {error_type}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log KYC failure: {e}")
    
    async def log_step_completion(self, verification_id: str, session_id: str, 
                                step: str, step_data: Dict[str, Any]):
        """Log completion of individual KYC steps"""
        try:
            event_data = {
                "step": step,
                "step_data": step_data,
                "timestamp": datetime.now().isoformat()
            }
            
            if self.enhanced_db:
                await self.enhanced_db.log_audit_event(
                    f"step_completed_{step}",
                    "verification_process",
                    f"KYC Step {step} completed",
                    verification_id,
                    event_data,
                    "info",
                    session_id=session_id
                )
            else:
                await self._log_simple_event(verification_id, session_id, f"step_{step}", "completed", event_data)
            
            logger.debug(f"📝 Step {step} completed for {verification_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log step completion: {e}")
    
    async def log_fraud_detection(self, verification_id: str, fraud_details: Dict[str, Any]):
        """Log fraud detection events"""
        try:
            if self.enhanced_db:
                await self.enhanced_db.log_fraud_detection(
                    verification_id,
                    fraud_details.get('fraud_type', 'unknown'),
                    fraud_details.get('severity', 'medium'),
                    fraud_details.get('description', 'Fraud indicators detected'),
                    fraud_details.get('fraud_score', 0.5),
                    fraud_details.get('detection_method', 'automated_analysis'),
                    fraud_details.get('raw_data', {}),
                    fraud_details.get('action_taken', 'flagged_for_review')
                )
            else:
                await self._log_simple_event(
                    verification_id, 
                    fraud_details.get('session_id', ''), 
                    "fraud_detected", 
                    "warning", 
                    fraud_details
                )
            
            fraud_type = fraud_details.get('fraud_type', 'Unknown')
            logger.warning(f"🚨 Fraud detected for {verification_id}: {fraud_type}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log fraud detection: {e}")
    
    async def log_cross_verification_result(self, verification_id: str, session_id: str, 
                                          cross_verification_data: Dict[str, Any]):
        """Log cross-verification results"""
        try:
            event_data = {
                "cross_verification_passed": cross_verification_data.get('verification_passed', False),
                "mismatches": cross_verification_data.get('mismatches', []),
                "total_mismatches": cross_verification_data.get('total_mismatches', 0),
                "critical_mismatches": cross_verification_data.get('critical_mismatches', 0),
                "verification_method": cross_verification_data.get('verification_method', 'unknown'),
                "timestamp": datetime.now().isoformat()
            }
            
            if self.enhanced_db:
                await self.enhanced_db.log_audit_event(
                    "cross_verification_completed",
                    "verification_process",
                    f"Cross-verification completed with {event_data['total_mismatches']} mismatches",
                    verification_id,
                    event_data,
                    "warning" if event_data['total_mismatches'] > 0 else "info",
                    session_id=session_id
                )
            else:
                await self._log_simple_event(verification_id, session_id, "cross_verification", "completed", event_data)
            
            logger.info(f"🔍 Cross-verification logged for {verification_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log cross-verification result: {e}")
    
    async def log_document_upload(self, verification_id: str, session_id: str, 
                                document_data: Dict[str, Any]):
        """Log document upload and analysis"""
        try:
            if self.enhanced_db:
                # Calculate file hash if file path available
                file_hash = "unknown"
                if document_data.get('path'):
                    try:
                        with open(document_data['path'], 'rb') as f:
                            file_hash = hashlib.sha256(f.read()).hexdigest()
                    except:
                        pass
                
                await self.enhanced_db.log_document_analysis(
                    verification_id,
                    document_data.get('document_type', 'unknown'),
                    document_data.get('filename', 'unknown'),
                    document_data.get('size', 0),
                    file_hash,
                    document_data.get('authenticity_score', 0.0),
                    document_data.get('quality_score', 0.0),
                    document_data.get('tampering_detected', False),
                    document_data.get('fraud_indicators', []),
                    document_data.get('extracted_data', {}),
                    document_data.get('analysis_metadata', {})
                )
            else:
                await self._log_simple_event(verification_id, session_id, "document_upload", "completed", document_data)
            
            filename = document_data.get('filename', 'Unknown')
            logger.info(f"📄 Document upload logged for {verification_id}: {filename}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log document upload: {e}")
    
    async def log_biometric_capture(self, verification_id: str, session_id: str, 
                                  biometric_data: Dict[str, Any]):
        """Log biometric capture and analysis"""
        try:
            if self.enhanced_db:
                await self.enhanced_db.log_biometric_analysis(
                    verification_id,
                    biometric_data.get('biometric_type', 'unknown'),
                    biometric_data.get('liveness_score', 0.0),
                    biometric_data.get('quality_score', 0.0),
                    biometric_data.get('authenticity_score', 0.0),
                    biometric_data.get('spoof_detected', False),
                    biometric_data.get('face_match_score'),
                    biometric_data.get('biometric_hash', 'unknown'),
                    biometric_data.get('analysis_metadata', {})
                )
            else:
                await self._log_simple_event(verification_id, session_id, "biometric_capture", "completed", biometric_data)
            
            biometric_type = biometric_data.get('biometric_type', 'Unknown')
            logger.info(f"👤 Biometric capture logged for {verification_id}: {biometric_type}")
            
        except Exception as e:
            logger.error(f"❌ Failed to log biometric capture: {e}")
    
    # Enhanced logging methods
    async def _log_enhanced_start(self, verification_id: str, session_id: str, 
                                user_data: Dict[str, Any], request_info: Dict[str, Any]):
        """Log KYC start using enhanced database"""
        kyc_record_data = {
            "verification_id": verification_id,
            "session_id": session_id,
            "full_name": user_data.get('full_name', ''),
            "email": user_data.get('email', ''),
            "phone": user_data.get('phone', ''),
            "decision": "in_progress",
            "confidence": 0.0,
            "overall_score": 0.0,
            "reason": "KYC verification started",
            "processing_time_ms": 0.0,
            "ip_address": request_info.get('ip_address', 'unknown') if request_info else 'unknown',
            "user_agent": request_info.get('user_agent', 'unknown') if request_info else 'unknown',
            "documents_uploaded": 0,
            "biometric_captured": False,
            "risk_level": "pending",
            "verification_steps_completed": json.dumps(["started"]),
            "status": "in_progress"
        }
        
        await self.enhanced_db.create_kyc_record(kyc_record_data)
        
        # Log audit event
        await self.enhanced_db.log_audit_event(
            "kyc_verification_started",
            "verification_process",
            f"KYC verification started for {user_data.get('full_name', 'Unknown')}",
            verification_id,
            user_data,
            "info",
            session_id=session_id
        )
    
    async def _log_enhanced_complete(self, verification_id: str, session_id: str, 
                                   result_data: Dict[str, Any]):
        """Log KYC completion using enhanced database"""
        # Update the existing record
        await self.enhanced_db.update_kyc_record(
            verification_id,
            {
                "decision": result_data.get('status_title', 'completed'),
                "confidence": result_data.get('final_score', 0) / 100.0,
                "overall_score": result_data.get('final_score', 0),
                "reason": result_data.get('status_message', 'Verification completed'),
                "status": "completed",
                "risk_level": result_data.get('risk_level', 'low'),
                "analysis_results": json.dumps(result_data)
            }
        )
        
        # Log completion audit event
        await self.enhanced_db.log_audit_event(
            "kyc_verification_completed",
            "verification_process",
            f"KYC verification completed: {result_data.get('status_title', 'Unknown')}",
            verification_id,
            result_data,
            "info" if result_data.get('final_score', 0) >= 80 else "warning",
            session_id=session_id
        )
    
    async def _log_enhanced_failure(self, verification_id: str, session_id: str, 
                                  error_details: Dict[str, Any], step: str):
        """Log KYC failure using enhanced database"""
        # Update the existing record
        await self.enhanced_db.update_kyc_record(
            verification_id,
            {
                "decision": "failed",
                "reason": f"Verification failed at step {step}: {error_details.get('error_message', 'Unknown error')}",
                "status": "failed",
                "risk_level": "high",
                "analysis_results": json.dumps(error_details)
            }
        )
        
        # Log failure audit event
        await self.enhanced_db.log_audit_event(
            "kyc_verification_failed",
            "verification_process",
            f"KYC verification failed at step {step}",
            verification_id,
            error_details,
            "error",
            session_id=session_id
        )
    
    # Simple logging methods (fallback)
    async def _log_simple_start(self, verification_id: str, session_id: str, 
                              user_data: Dict[str, Any], request_info: Dict[str, Any]):
        """Log KYC start using simple database"""
        query = '''
            INSERT INTO kyc_simple_logs (
                session_id, verification_id, timestamp, event_type, status,
                user_data, ip_address, user_agent
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        params = (
            session_id,
            verification_id,
            datetime.now().isoformat(),
            "kyc_request_start",
            "started",
            json.dumps(user_data),
            request_info.get('ip_address', 'unknown') if request_info else 'unknown',
            request_info.get('user_agent', 'unknown') if request_info else 'unknown'
        )
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        self.connection.commit()
    
    async def _log_simple_complete(self, verification_id: str, session_id: str, 
                                 result_data: Dict[str, Any]):
        """Log KYC completion using simple database"""
        await self._log_simple_event(
            verification_id, session_id, "kyc_request_complete", "completed", 
            result_data, result_data.get('final_score', 0), 
            result_data.get('status_title', 'completed')
        )
    
    async def _log_simple_failure(self, verification_id: str, session_id: str, 
                                error_details: Dict[str, Any], step: str):
        """Log KYC failure using simple database"""
        await self._log_simple_event(
            verification_id, session_id, "kyc_request_failed", "failed", 
            error_details, 0, f"failed_at_{step}"
        )
    
    async def _log_simple_event(self, verification_id: str, session_id: str, 
                              event_type: str, status: str, event_data: Dict[str, Any],
                              final_score: int = None, decision: str = None):
        """Log a simple event"""
        if not hasattr(self, 'connection') or not self.connection:
            return
            
        query = '''
            INSERT INTO kyc_simple_logs (
                session_id, verification_id, timestamp, event_type, status,
                user_data, error_details, final_score, decision
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        params = (
            session_id,
            verification_id,
            datetime.now().isoformat(),
            event_type,
            status,
            json.dumps(event_data.get('user_data', {})) if 'user_data' in event_data else None,
            json.dumps(event_data) if status == "failed" else None,
            final_score,
            decision
        )
        
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        self.connection.commit()
    
    async def get_kyc_statistics(self, days: int = 30) -> Dict[str, Any]:
        """Get KYC verification statistics"""
        try:
            if self.enhanced_db:
                return await self._get_enhanced_statistics(days)
            else:
                return await self._get_simple_statistics(days)
        except Exception as e:
            logger.error(f"❌ Failed to get statistics: {e}")
            return {}
    
    async def _get_enhanced_statistics(self, days: int) -> Dict[str, Any]:
        """Get statistics from enhanced database"""
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        # Get basic counts
        query = '''
            SELECT 
                COUNT(*) as total_requests,
                SUM(CASE WHEN decision LIKE '%Complete%' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN decision = 'failed' THEN 1 ELSE 0 END) as failed,
                AVG(overall_score) as avg_score,
                AVG(processing_time_ms) as avg_processing_time
            FROM kyc_records 
            WHERE created_at >= ?
        '''
        
        cursor = self.enhanced_db.connection.cursor()
        cursor.execute(query, (cutoff_date,))
        stats = dict(cursor.fetchone())
        
        # Get fraud detection stats
        fraud_query = '''
            SELECT COUNT(*) as fraud_detections
            FROM fraud_detection_logs
            WHERE detected_at >= ?
        '''
        cursor.execute(fraud_query, (cutoff_date,))
        fraud_stats = dict(cursor.fetchone())
        
        stats.update(fraud_stats)
        return stats
    
    async def _get_simple_statistics(self, days: int) -> Dict[str, Any]:
        """Get statistics from simple database"""
        if not hasattr(self, 'connection') or not self.connection:
            return {}
            
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        
        query = '''
            SELECT 
                COUNT(*) as total_requests,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as successful,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
                AVG(final_score) as avg_score
            FROM kyc_simple_logs 
            WHERE timestamp >= ? AND event_type LIKE 'kyc_request_%'
        '''
        
        cursor = self.connection.cursor()
        cursor.execute(query, (cutoff_date,))
        result = cursor.fetchone()
        
        return dict(result) if result else {}

# Global logger instance
kyc_logger = None

def get_kyc_logger(db_path: str = "enhanced_kyc.db") -> KYCRequestLogger:
    """Get global KYC logger instance"""
    global kyc_logger
    if kyc_logger is None:
        kyc_logger = KYCRequestLogger(db_path)
    return kyc_logger

# Convenience functions for easy integration
async def log_kyc_start(session_id: str, user_data: Dict[str, Any], 
                       request_info: Dict[str, Any] = None) -> str:
    """Convenience function to log KYC start"""
    logger = get_kyc_logger()
    return await logger.log_kyc_request_start(session_id, user_data, request_info)

async def log_kyc_complete(verification_id: str, session_id: str, result_data: Dict[str, Any]):
    """Convenience function to log KYC completion"""
    logger = get_kyc_logger()
    await logger.log_kyc_request_complete(verification_id, session_id, result_data)

async def log_kyc_failed(verification_id: str, session_id: str, 
                        error_details: Dict[str, Any], step: str = "unknown"):
    """Convenience function to log KYC failure"""
    logger = get_kyc_logger()
    await logger.log_kyc_request_failed(verification_id, session_id, error_details, step)

async def log_step_complete(verification_id: str, session_id: str, 
                          step: str, step_data: Dict[str, Any]):
    """Convenience function to log step completion"""
    logger = get_kyc_logger()
    await logger.log_step_completion(verification_id, session_id, step, step_data) 
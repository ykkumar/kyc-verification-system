"""
Simple Performance Logger - Windows Compatible
Basic performance tracking without heavy dependencies
"""

import time
import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


class SimplePerformanceLogger:
    """
    Simple performance logging without heavy dependencies
    """
    
    def __init__(self, log_file_path: str = "simple_performance.json"):
        """Initialize simple performance logger"""
        self.log_file_path = log_file_path
        self.verification_logs = []
        self.current_verification = {}
        
        logger.info("📊 Simple Performance Logger initialized")
    
    def start_verification_timing(self, verification_id: str, personal_info: Dict[str, Any]) -> None:
        """Start timing a verification"""
        self.current_verification = {
            "verification_id": verification_id,
            "start_time": time.time(),
            "personal_info": {
                "name": personal_info.get("name", "Unknown"),
                "email": personal_info.get("email", "unknown@example.com")
            },
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"⏱️ Started timing verification {verification_id}")
    
    def log_verification(self, verification_id: str, processing_time: float, 
                        result: str, personal_info: Dict[str, Any]) -> None:
        """Log a complete verification"""
        verification_record = {
            "verification_id": verification_id,
            "processing_time": round(processing_time, 2),
            "result": result,
            "personal_info": personal_info,
            "timestamp": datetime.now().isoformat(),
            "method": "simple_logging"
        }
        
        self.verification_logs.append(verification_record)
        self._save_to_file(verification_record)
        
        logger.info(f"📊 Logged verification {verification_id}: {processing_time:.0f}ms")
    
    def log_error(self, verification_id: str, error: str, processing_time: float) -> None:
        """Log verification error"""
        error_record = {
            "verification_id": verification_id,
            "error": error,
            "processing_time": round(processing_time, 2),
            "timestamp": datetime.now().isoformat(),
            "type": "error"
        }
        
        self.verification_logs.append(error_record)
        self._save_to_file(error_record)
        
        logger.error(f"❌ Logged error for {verification_id}: {error}")
    
    def get_overall_stats(self) -> Dict[str, Any]:
        """Get basic performance statistics"""
        if not self.verification_logs:
            return {
                "total_verifications": 0,
                "average_processing_time": 0,
                "success_rate": 0,
                "message": "No verification data available"
            }
        
        # Filter successful verifications
        successful = [log for log in self.verification_logs if "error" not in log]
        error_count = len(self.verification_logs) - len(successful)
        
        # Calculate averages
        if successful:
            avg_time = sum(log.get("processing_time", 0) for log in successful) / len(successful)
            success_rate = len(successful) / len(self.verification_logs)
        else:
            avg_time = 0
            success_rate = 0
        
        return {
            "total_verifications": len(self.verification_logs),
            "successful_verifications": len(successful),
            "error_count": error_count,
            "success_rate": round(success_rate, 2),
            "average_processing_time": round(avg_time, 2),
            "last_updated": datetime.now().isoformat()
        }
    
    def get_recent_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent verification logs"""
        return self.verification_logs[-limit:] if self.verification_logs else []
    
    def export_csv(self) -> str:
        """Export logs as CSV string"""
        if not self.verification_logs:
            return "verification_id,timestamp,processing_time,result\n"
        
        csv_lines = ["verification_id,timestamp,processing_time,result,name,email"]
        
        for log in self.verification_logs:
            line = f"{log.get('verification_id', '')},{log.get('timestamp', '')},{log.get('processing_time', 0)},{log.get('result', '')},{log.get('personal_info', {}).get('name', '')},{log.get('personal_info', {}).get('email', '')}"
            csv_lines.append(line)
        
        return "\n".join(csv_lines)
    
    def clear_logs(self) -> None:
        """Clear all logs"""
        self.verification_logs.clear()
        self.current_verification = {}
        
        # Clear file
        try:
            if os.path.exists(self.log_file_path):
                os.remove(self.log_file_path)
        except Exception as e:
            logger.error(f"Failed to clear log file: {e}")
        
        logger.info("🗑️ Performance logs cleared")
    
    def _save_to_file(self, record: Dict[str, Any]) -> None:
        """Save record to file"""
        try:
            with open(self.log_file_path, 'a', encoding='utf-8') as f:
                f.write(json.dumps(record, default=str) + '\n')
        except Exception as e:
            logger.error(f"Failed to save performance record: {e}") 
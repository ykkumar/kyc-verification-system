#!/usr/bin/env python3
"""
Advanced Fraud Detection Engine for KYC Verification
Real-time fraud detection with comprehensive logging
"""

import re
import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Tuple, Optional
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class FraudIndicator:
    """Fraud indicator data class"""
    type: str
    severity: str  # low, medium, high, critical
    score: float  # 0.0 to 1.0
    description: str
    evidence: Dict[str, Any]
    detection_method: str

class FraudDetectionEngine:
    """
    Advanced fraud detection engine for KYC verification
    """
    
    def __init__(self):
        """Initialize fraud detection engine"""
        self.fraud_patterns = self._load_fraud_patterns()
        self.risk_thresholds = {
            "low": 0.3,
            "medium": 0.6,
            "high": 0.8,
            "critical": 0.9
        }
        logger.info("🛡️ Fraud Detection Engine initialized")
    
    def _load_fraud_patterns(self) -> Dict[str, Any]:
        """Load fraud detection patterns"""
        return {
            "email_patterns": {
                "disposable_domains": [
                    "10minutemail.com", "tempmail.org", "guerrillamail.com",
                    "mailinator.com", "throwaway.email", "temp-mail.org"
                ],
                "suspicious_patterns": [
                    r"^[a-z]+[0-9]{4,}@",  # Letters followed by many numbers
                    r"^[0-9]+@",            # Starting with numbers
                    r"test.*@",             # Test emails
                    r"fake.*@",             # Fake emails
                ]
            },
            "phone_patterns": {
                "invalid_formats": [
                    r"^1{10,}$",            # All ones
                    r"^0{10,}$",            # All zeros
                    r"^1234567890$",        # Sequential
                    r"^(\d)\1{9,}$",        # Repeating digits
                ],
                "test_numbers": [
                    "1234567890", "0123456789", "9999999999",
                    "1111111111", "0000000000"
                ]
            },
            "name_patterns": {
                "suspicious_names": [
                    "test", "fake", "john doe", "jane doe", "admin",
                    "user", "customer", "demo", "sample"
                ],
                "invalid_patterns": [
                    r"^[a-z]{1,2}$",        # Too short
                    r"^\d+$",               # Only numbers
                    r"^[^a-zA-Z\s]+$",      # No letters
                ]
            },
            "document_patterns": {
                "suspicious_filenames": [
                    "test", "fake", "sample", "demo", "temp",
                    "image", "photo", "doc", "file"
                ],
                "fraud_indicators": [
                    "low_resolution", "suspicious_metadata", "digital_tampering",
                    "format_anomaly", "duplicate_hash", "blacklisted_source"
                ]
            }
        }
    
    async def analyze_verification_request(self, verification_data: Dict[str, Any]) -> Tuple[float, List[FraudIndicator]]:
        """
        Analyze verification request for fraud indicators
        
        Returns:
            Tuple of (overall_fraud_score, list_of_fraud_indicators)
        """
        fraud_indicators = []
        fraud_scores = []
        
        personal_info = verification_data.get("personal_info", {})
        documents = verification_data.get("documents", {})
        metadata = verification_data.get("metadata", {})
        
        # Analyze personal information
        personal_indicators = await self._analyze_personal_info(personal_info)
        fraud_indicators.extend(personal_indicators)
        
        # Analyze documents
        document_indicators = await self._analyze_documents(documents)
        fraud_indicators.extend(document_indicators)
        
        # Analyze behavioral patterns
        behavioral_indicators = await self._analyze_behavioral_patterns(metadata)
        fraud_indicators.extend(behavioral_indicators)
        
        # Analyze submission patterns
        submission_indicators = await self._analyze_submission_patterns(verification_data)
        fraud_indicators.extend(submission_indicators)
        
        # Calculate overall fraud score
        if fraud_indicators:
            fraud_scores = [indicator.score for indicator in fraud_indicators]
            # Weight by severity
            weighted_scores = []
            for indicator in fraud_indicators:
                weight = {"low": 0.5, "medium": 1.0, "high": 1.5, "critical": 2.0}[indicator.severity]
                weighted_scores.append(indicator.score * weight)
            
            overall_score = min(sum(weighted_scores) / len(weighted_scores), 1.0)
        else:
            overall_score = 0.0
        
        logger.info(f"🔍 Fraud analysis completed: Score={overall_score:.3f}, Indicators={len(fraud_indicators)}")
        return overall_score, fraud_indicators
    
    async def _analyze_personal_info(self, personal_info: Dict[str, Any]) -> List[FraudIndicator]:
        """Analyze personal information for fraud indicators"""
        indicators = []
        
        name = personal_info.get("full_name", "").lower().strip()
        email = personal_info.get("email", "").lower().strip()
        phone = personal_info.get("phone", "").strip()
        
        # Name analysis
        if name:
            # Check for suspicious names
            for suspicious_name in self.fraud_patterns["name_patterns"]["suspicious_names"]:
                if suspicious_name in name:
                    indicators.append(FraudIndicator(
                        type="suspicious_name",
                        severity="medium",
                        score=0.7,
                        description=f"Suspicious name pattern detected: {suspicious_name}",
                        evidence={"name": name, "pattern": suspicious_name},
                        detection_method="pattern_matching"
                    ))
            
            # Check for invalid name patterns
            for pattern in self.fraud_patterns["name_patterns"]["invalid_patterns"]:
                if re.match(pattern, name):
                    indicators.append(FraudIndicator(
                        type="invalid_name_format",
                        severity="high",
                        score=0.8,
                        description=f"Invalid name format detected",
                        evidence={"name": name, "pattern": pattern},
                        detection_method="regex_validation"
                    ))
        
        # Email analysis
        if email:
            domain = email.split('@')[1] if '@' in email else ""
            
            # Check for disposable email domains
            if domain in self.fraud_patterns["email_patterns"]["disposable_domains"]:
                indicators.append(FraudIndicator(
                    type="disposable_email",
                    severity="high",
                    score=0.9,
                    description=f"Disposable email domain detected: {domain}",
                    evidence={"email": email, "domain": domain},
                    detection_method="domain_blacklist"
                ))
            
            # Check for suspicious email patterns
            for pattern in self.fraud_patterns["email_patterns"]["suspicious_patterns"]:
                if re.match(pattern, email):
                    indicators.append(FraudIndicator(
                        type="suspicious_email_pattern",
                        severity="medium",
                        score=0.6,
                        description=f"Suspicious email pattern detected",
                        evidence={"email": email, "pattern": pattern},
                        detection_method="pattern_matching"
                    ))
        
        # Phone analysis
        if phone:
            # Remove non-digits for analysis
            phone_digits = re.sub(r'\D', '', phone)
            
            # Check for test/invalid numbers
            if phone_digits in self.fraud_patterns["phone_patterns"]["test_numbers"]:
                indicators.append(FraudIndicator(
                    type="test_phone_number",
                    severity="high",
                    score=0.8,
                    description=f"Test/fake phone number detected",
                    evidence={"phone": phone, "digits": phone_digits},
                    detection_method="number_blacklist"
                ))
            
            # Check for invalid patterns
            for pattern in self.fraud_patterns["phone_patterns"]["invalid_formats"]:
                if re.match(pattern, phone_digits):
                    indicators.append(FraudIndicator(
                        type="invalid_phone_pattern",
                        severity="medium",
                        score=0.7,
                        description=f"Invalid phone number pattern detected",
                        evidence={"phone": phone, "pattern": pattern},
                        detection_method="pattern_matching"
                    ))
        
        return indicators
    
    async def _analyze_documents(self, documents: Dict[str, Any]) -> List[FraudIndicator]:
        """Analyze documents for fraud indicators"""
        indicators = []
        
        for doc_type, doc_info in documents.items():
            if not isinstance(doc_info, dict):
                continue
            
            filename = doc_info.get("filename", "").lower()
            file_size = doc_info.get("file_size", 0)
            file_hash = doc_info.get("file_hash", "")
            analysis_results = doc_info.get("analysis_results", {})
            
            # Check for suspicious filenames
            for suspicious_name in self.fraud_patterns["document_patterns"]["suspicious_filenames"]:
                if suspicious_name in filename:
                    indicators.append(FraudIndicator(
                        type="suspicious_document_filename",
                        severity="medium",
                        score=0.5,
                        description=f"Suspicious document filename: {filename}",
                        evidence={"filename": filename, "document_type": doc_type},
                        detection_method="filename_analysis"
                    ))
            
            # Check file size anomalies
            if file_size < 1000:  # Very small file
                indicators.append(FraudIndicator(
                    type="suspicious_file_size",
                    severity="medium",
                    score=0.6,
                    description=f"Suspiciously small file size: {file_size} bytes",
                    evidence={"file_size": file_size, "document_type": doc_type},
                    detection_method="file_analysis"
                ))
            elif file_size > 10000000:  # Very large file
                indicators.append(FraudIndicator(
                    type="suspicious_file_size",
                    severity="low",
                    score=0.3,
                    description=f"Unusually large file size: {file_size} bytes",
                    evidence={"file_size": file_size, "document_type": doc_type},
                    detection_method="file_analysis"
                ))
            
            # Analyze document quality scores
            authenticity_score = analysis_results.get("authenticity_score", 1.0)
            quality_score = analysis_results.get("quality_score", 1.0)
            
            if authenticity_score < 0.5:
                indicators.append(FraudIndicator(
                    type="low_document_authenticity",
                    severity="high",
                    score=1.0 - authenticity_score,
                    description=f"Low document authenticity score: {authenticity_score:.2f}",
                    evidence={"authenticity_score": authenticity_score, "document_type": doc_type},
                    detection_method="authenticity_analysis"
                ))
            
            if quality_score < 0.3:
                indicators.append(FraudIndicator(
                    type="poor_document_quality",
                    severity="medium",
                    score=1.0 - quality_score,
                    description=f"Poor document quality score: {quality_score:.2f}",
                    evidence={"quality_score": quality_score, "document_type": doc_type},
                    detection_method="quality_analysis"
                ))
        
        return indicators
    
    async def _analyze_behavioral_patterns(self, metadata: Dict[str, Any]) -> List[FraudIndicator]:
        """Analyze behavioral patterns for fraud indicators"""
        indicators = []
        
        ip_address = metadata.get("ip_address", "")
        user_agent = metadata.get("user_agent", "")
        session_duration = metadata.get("session_duration", 0)
        submission_speed = metadata.get("submission_speed", 0)
        
        # Check for suspicious IP patterns
        if ip_address:
            # Check for localhost/loopback
            if ip_address.startswith("127.") or ip_address == "localhost":
                indicators.append(FraudIndicator(
                    type="localhost_ip",
                    severity="low",
                    score=0.2,
                    description="Submission from localhost IP",
                    evidence={"ip_address": ip_address},
                    detection_method="ip_analysis"
                ))
            
            # Check for private IP ranges (could indicate proxy/VPN)
            private_patterns = [r"^10\.", r"^192\.168\.", r"^172\.(1[6-9]|2[0-9]|3[0-1])\."]
            for pattern in private_patterns:
                if re.match(pattern, ip_address):
                    indicators.append(FraudIndicator(
                        type="private_ip_range",
                        severity="low",
                        score=0.3,
                        description="Submission from private IP range",
                        evidence={"ip_address": ip_address},
                        detection_method="ip_analysis"
                    ))
        
        # Check for suspicious user agent
        if user_agent:
            suspicious_agents = ["bot", "crawler", "spider", "scraper", "automated"]
            for agent in suspicious_agents:
                if agent.lower() in user_agent.lower():
                    indicators.append(FraudIndicator(
                        type="suspicious_user_agent",
                        severity="high",
                        score=0.8,
                        description=f"Suspicious user agent detected: {agent}",
                        evidence={"user_agent": user_agent},
                        detection_method="user_agent_analysis"
                    ))
        
        # Check submission speed (too fast could indicate automation)
        if submission_speed > 0 and submission_speed < 30:  # Less than 30 seconds
            indicators.append(FraudIndicator(
                type="rapid_submission",
                severity="medium",
                score=0.6,
                description=f"Unusually fast submission: {submission_speed} seconds",
                evidence={"submission_speed": submission_speed},
                detection_method="timing_analysis"
            ))
        
        return indicators
    
    async def _analyze_submission_patterns(self, verification_data: Dict[str, Any]) -> List[FraudIndicator]:
        """Analyze submission patterns for fraud indicators"""
        indicators = []
        
        # Check for duplicate submissions (this would require database lookup)
        personal_info = verification_data.get("personal_info", {})
        email = personal_info.get("email", "")
        phone = personal_info.get("phone", "")
        
        # Create a hash of key identifying information
        if email and phone:
            identity_string = f"{email}:{phone}".lower()
            identity_hash = hashlib.md5(identity_string.encode()).hexdigest()
            
            # In a real implementation, you would check this hash against the database
            # For now, we'll add a placeholder for duplicate detection
            verification_data["identity_hash"] = identity_hash
        
        # Check for missing required fields
        required_fields = ["full_name", "email", "phone"]
        missing_fields = []
        
        for field in required_fields:
            if not personal_info.get(field, "").strip():
                missing_fields.append(field)
        
        if missing_fields:
            indicators.append(FraudIndicator(
                type="missing_required_fields",
                severity="medium",
                score=len(missing_fields) * 0.2,
                description=f"Missing required fields: {', '.join(missing_fields)}",
                evidence={"missing_fields": missing_fields},
                detection_method="field_validation"
            ))
        
        return indicators
    
    def get_risk_level(self, fraud_score: float) -> str:
        """Determine risk level based on fraud score"""
        if fraud_score >= self.risk_thresholds["critical"]:
            return "critical"
        elif fraud_score >= self.risk_thresholds["high"]:
            return "high"
        elif fraud_score >= self.risk_thresholds["medium"]:
            return "medium"
        elif fraud_score >= self.risk_thresholds["low"]:
            return "low"
        else:
            return "minimal"
    
    def should_auto_decline(self, fraud_score: float, fraud_indicators: List[FraudIndicator]) -> bool:
        """Determine if verification should be auto-declined based on fraud analysis"""
        # Auto-decline if fraud score is critical
        if fraud_score >= self.risk_thresholds["critical"]:
            return True
        
        # Auto-decline if there are multiple high-severity indicators
        high_severity_count = sum(1 for indicator in fraud_indicators if indicator.severity in ["high", "critical"])
        if high_severity_count >= 2:
            return True
        
        # Auto-decline for specific critical fraud types
        critical_fraud_types = ["disposable_email", "test_phone_number", "document_tampering"]
        for indicator in fraud_indicators:
            if indicator.type in critical_fraud_types and indicator.severity in ["high", "critical"]:
                return True
        
        return False
    
    def should_manual_review(self, fraud_score: float, fraud_indicators: List[FraudIndicator]) -> bool:
        """Determine if verification should require manual review"""
        # Manual review for medium to high fraud scores
        if fraud_score >= self.risk_thresholds["medium"]:
            return True
        
        # Manual review if there are any medium+ severity indicators
        for indicator in fraud_indicators:
            if indicator.severity in ["medium", "high", "critical"]:
                return True
        
        return False

# Global fraud detection engine instance
fraud_engine = FraudDetectionEngine()

# Utility functions for easy integration
async def analyze_for_fraud(verification_data: Dict[str, Any]) -> Tuple[float, List[FraudIndicator], str]:
    """
    Analyze verification data for fraud
    
    Returns:
        Tuple of (fraud_score, fraud_indicators, risk_level)
    """
    fraud_score, indicators = await fraud_engine.analyze_verification_request(verification_data)
    risk_level = fraud_engine.get_risk_level(fraud_score)
    
    return fraud_score, indicators, risk_level

async def check_auto_decline(fraud_score: float, fraud_indicators: List[FraudIndicator]) -> bool:
    """Check if verification should be auto-declined"""
    return fraud_engine.should_auto_decline(fraud_score, fraud_indicators)

async def check_manual_review(fraud_score: float, fraud_indicators: List[FraudIndicator]) -> bool:
    """Check if verification should require manual review"""
    return fraud_engine.should_manual_review(fraud_score, fraud_indicators)

if __name__ == "__main__":
    print("🛡️ Fraud Detection Engine initialized and ready!") 
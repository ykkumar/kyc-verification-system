#!/usr/bin/env python3
"""
Document Cross-Verification System
Verifies that personal details match document extracted data
Provides detailed mismatch analysis for KYC decision making
"""

import re
import difflib
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional
import logging
from dataclasses import dataclass
from fuzzywuzzy import fuzz

logger = logging.getLogger(__name__)

@dataclass
class VerificationMismatch:
    """Data class for verification mismatches"""
    field: str
    entered_value: str
    document_value: str
    mismatch_type: str  # exact, phonetic, format, missing, extra
    similarity_score: float  # 0.0 to 1.0
    severity: str  # low, medium, high, critical
    description: str

class DocumentCrossVerifier:
    """
    Comprehensive document cross-verification system
    """
    
    def __init__(self):
        """Initialize the document cross verifier"""
        self.similarity_thresholds = {
            "name": {
                "exact_match": 0.95,
                "acceptable": 0.85,
                "suspicious": 0.70,
                "reject": 0.50
            },
            "document_number": {
                "exact_match": 1.0,
                "acceptable": 0.95,
                "suspicious": 0.80,
                "reject": 0.70
            },
            "phone": {
                "exact_match": 1.0,
                "acceptable": 0.90,
                "suspicious": 0.75,
                "reject": 0.60
            },
            "email": {
                "exact_match": 1.0,
                "acceptable": 0.95,
                "suspicious": 0.80,
                "reject": 0.70
            }
        }
        
        # Common name variations and abbreviations
        self.name_variations = {
            "john": ["jon", "johnathan", "jonathan"],
            "mike": ["michael", "mick", "mickey"],
            "bill": ["william", "billy", "wilhelm"],
            "bob": ["robert", "rob", "robbie"],
            "jim": ["james", "jimmy", "jamie"],
            "dave": ["david", "davy"],
            "chris": ["christopher", "christian", "christina"],
            "joe": ["joseph", "joey"],
            "sam": ["samuel", "samantha"],
            "alex": ["alexander", "alexandra", "alexis"],
            "nick": ["nicholas", "nicolas"],
            "tom": ["thomas", "tommy"],
            "dan": ["daniel", "danny"],
            "matt": ["matthew", "matthias"],
            "steve": ["steven", "stephen"]
        }
        
        logger.info("🔍 Document Cross-Verification System initialized")
    
    async def verify_document_against_personal_info(self, 
                                                   personal_info: Dict[str, Any], 
                                                   document_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive verification of document data against personal information
        
        Args:
            personal_info: Personal details entered manually
            document_data: Data extracted from document
            
        Returns:
            Detailed verification result with mismatches and recommendations
        """
        start_time = datetime.now()
        
        try:
            logger.info("🔍 Starting document cross-verification analysis")
            
            # Initialize results
            mismatches = []
            verification_results = {}
            
            # 1. Verify Full Name
            name_result = await self._verify_name(
                personal_info.get("name", ""),
                document_data.get("full_name", "")
            )
            verification_results["name_verification"] = name_result
            if name_result["mismatch"]:
                mismatches.append(name_result["mismatch"])
            
            # 2. Verify Document Number
            doc_number_result = await self._verify_document_number(
                personal_info.get("document_number", ""),
                document_data.get("document_number", "")
            )
            verification_results["document_number_verification"] = doc_number_result
            if doc_number_result["mismatch"]:
                mismatches.append(doc_number_result["mismatch"])
            
            # 3. Verify Phone (if available on document)
            if document_data.get("phone"):
                phone_result = await self._verify_phone(
                    personal_info.get("phone", ""),
                    document_data.get("phone", "")
                )
                verification_results["phone_verification"] = phone_result
                if phone_result["mismatch"]:
                    mismatches.append(phone_result["mismatch"])
            
            # 4. Verify Email (if available on document)
            if document_data.get("email"):
                email_result = await self._verify_email(
                    personal_info.get("email", ""),
                    document_data.get("email", "")
                )
                verification_results["email_verification"] = email_result
                if email_result["mismatch"]:
                    mismatches.append(email_result["mismatch"])
            
            # 5. Verify Date of Birth (if available)
            if document_data.get("date_of_birth"):
                dob_result = await self._verify_date_of_birth(
                    personal_info.get("date_of_birth", ""),
                    document_data.get("date_of_birth", "")
                )
                verification_results["dob_verification"] = dob_result
                if dob_result["mismatch"]:
                    mismatches.append(dob_result["mismatch"])
            
            # 6. Verify Address (if available)
            if document_data.get("address"):
                address_result = await self._verify_address(
                    personal_info.get("address", ""),
                    document_data.get("address", "")
                )
                verification_results["address_verification"] = address_result
                if address_result["mismatch"]:
                    mismatches.append(address_result["mismatch"])
            
            # Calculate overall verification score
            overall_score = self._calculate_verification_score(verification_results, mismatches)
            
            # Determine verification decision
            decision = self._make_verification_decision(overall_score, mismatches)
            
            # Generate detailed report
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            result = {
                "verification_id": f"cross_verify_{int(datetime.now().timestamp())}",
                "timestamp": start_time.isoformat(),
                "processing_time_ms": round(processing_time, 2),
                
                # Overall Results
                "verification_passed": decision["passed"],
                "overall_score": round(overall_score, 3),
                "decision": decision["decision"],
                "confidence": round(decision["confidence"], 3),
                
                # Detailed Analysis
                "total_mismatches": len(mismatches),
                "critical_mismatches": len([m for m in mismatches if m.severity == "critical"]),
                "high_mismatches": len([m for m in mismatches if m.severity == "high"]),
                "medium_mismatches": len([m for m in mismatches if m.severity == "medium"]),
                "low_mismatches": len([m for m in mismatches if m.severity == "low"]),
                
                # Mismatch Details
                "mismatches": [self._mismatch_to_dict(m) for m in mismatches],
                "verification_results": verification_results,
                
                # Recommendations
                "rejection_reasons": self._generate_rejection_reasons(mismatches),
                "verification_recommendations": self._generate_verification_recommendations(mismatches),
                "requires_manual_review": decision["manual_review"],
                
                # Technical Details
                "fields_verified": len(verification_results),
                "fields_matched": len([r for r in verification_results.values() if not r.get("mismatch")]),
                "analyzer_version": "Document Cross-Verifier v1.0"
            }
            
            logger.info(f"✅ Cross-verification completed: Score={overall_score:.3f}, Mismatches={len(mismatches)}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Document cross-verification failed: {e}")
            return {
                "verification_passed": False,
                "overall_score": 0.0,
                "decision": "error",
                "error_message": str(e),
                "timestamp": start_time.isoformat()
            }
    
    async def _verify_name(self, entered_name: str, document_name: str) -> Dict[str, Any]:
        """Verify name matches between entered and document data"""
        
        if not entered_name or not document_name:
            return {
                "field": "name",
                "passed": False,
                "similarity_score": 0.0,
                "mismatch": VerificationMismatch(
                    field="name",
                    entered_value=entered_name,
                    document_value=document_name,
                    mismatch_type="missing",
                    similarity_score=0.0,
                    severity="critical",
                    description="Name missing from entered data or document"
                )
            }
        
        # Normalize names for comparison
        entered_normalized = self._normalize_name(entered_name)
        document_normalized = self._normalize_name(document_name)
        
        # Calculate similarity
        similarity = fuzz.token_set_ratio(entered_normalized, document_normalized) / 100.0
        
        # Check for common name variations
        variation_bonus = self._check_name_variations(entered_normalized, document_normalized)
        adjusted_similarity = min(similarity + variation_bonus, 1.0)
        
        thresholds = self.similarity_thresholds["name"]
        
        if adjusted_similarity >= thresholds["exact_match"]:
            return {
                "field": "name",
                "passed": True,
                "similarity_score": adjusted_similarity,
                "match_type": "exact" if similarity >= thresholds["exact_match"] else "variation",
                "mismatch": None
            }
        elif adjusted_similarity >= thresholds["acceptable"]:
            return {
                "field": "name",
                "passed": True,
                "similarity_score": adjusted_similarity,
                "match_type": "acceptable_variation",
                "warning": "Name has acceptable variations",
                "mismatch": None
            }
        else:
            severity = self._determine_severity(adjusted_similarity, thresholds)
            return {
                "field": "name",
                "passed": False,
                "similarity_score": adjusted_similarity,
                "mismatch": VerificationMismatch(
                    field="name",
                    entered_value=entered_name,
                    document_value=document_name,
                    mismatch_type="similarity",
                    similarity_score=adjusted_similarity,
                    severity=severity,
                    description=f"Name mismatch: {similarity:.1%} similarity between entered and document name"
                )
            }
    
    async def _verify_document_number(self, entered_number: str, document_number: str) -> Dict[str, Any]:
        """Verify document number matches exactly"""
        
        if not entered_number or not document_number:
            return {
                "field": "document_number",
                "passed": False,
                "similarity_score": 0.0,
                "mismatch": VerificationMismatch(
                    field="document_number",
                    entered_value=entered_number,
                    document_value=document_number,
                    mismatch_type="missing",
                    similarity_score=0.0,
                    severity="critical",
                    description="Document number missing from entered data or document"
                )
            }
        
        # Normalize document numbers (remove spaces, hyphens, etc.)
        entered_clean = re.sub(r'[^a-zA-Z0-9]', '', entered_number.upper())
        document_clean = re.sub(r'[^a-zA-Z0-9]', '', document_number.upper())
        
        # Calculate similarity
        similarity = fuzz.ratio(entered_clean, document_clean) / 100.0
        
        thresholds = self.similarity_thresholds["document_number"]
        
        if similarity >= thresholds["exact_match"]:
            return {
                "field": "document_number",
                "passed": True,
                "similarity_score": similarity,
                "match_type": "exact",
                "mismatch": None
            }
        else:
            severity = self._determine_severity(similarity, thresholds)
            return {
                "field": "document_number",
                "passed": False,
                "similarity_score": similarity,
                "mismatch": VerificationMismatch(
                    field="document_number",
                    entered_value=entered_number,
                    document_value=document_number,
                    mismatch_type="exact",
                    similarity_score=similarity,
                    severity="critical",  # Document number mismatches are always critical
                    description=f"Document number mismatch: {similarity:.1%} similarity"
                )
            }
    
    async def _verify_phone(self, entered_phone: str, document_phone: str) -> Dict[str, Any]:
        """Verify phone number matches"""
        
        if not entered_phone or not document_phone:
            return {
                "field": "phone",
                "passed": True,  # Phone is often not on documents, so missing is OK
                "similarity_score": 1.0,
                "note": "Phone verification skipped - not available on document",
                "mismatch": None
            }
        
        # Normalize phone numbers
        entered_digits = re.sub(r'\D', '', entered_phone)
        document_digits = re.sub(r'\D', '', document_phone)
        
        # Remove country codes for comparison
        if entered_digits.startswith('1') and len(entered_digits) == 11:
            entered_digits = entered_digits[1:]
        if document_digits.startswith('1') and len(document_digits) == 11:
            document_digits = document_digits[1:]
        
        similarity = fuzz.ratio(entered_digits, document_digits) / 100.0
        thresholds = self.similarity_thresholds["phone"]
        
        if similarity >= thresholds["acceptable"]:
            return {
                "field": "phone",
                "passed": True,
                "similarity_score": similarity,
                "mismatch": None
            }
        else:
            severity = self._determine_severity(similarity, thresholds)
            return {
                "field": "phone",
                "passed": False,
                "similarity_score": similarity,
                "mismatch": VerificationMismatch(
                    field="phone",
                    entered_value=entered_phone,
                    document_value=document_phone,
                    mismatch_type="format",
                    similarity_score=similarity,
                    severity=severity,
                    description=f"Phone number mismatch: {similarity:.1%} similarity"
                )
            }
    
    async def _verify_email(self, entered_email: str, document_email: str) -> Dict[str, Any]:
        """Verify email matches"""
        
        if not entered_email or not document_email:
            return {
                "field": "email",
                "passed": True,  # Email is rarely on documents
                "similarity_score": 1.0,
                "note": "Email verification skipped - not available on document",
                "mismatch": None
            }
        
        # Normalize emails
        entered_lower = entered_email.lower().strip()
        document_lower = document_email.lower().strip()
        
        similarity = fuzz.ratio(entered_lower, document_lower) / 100.0
        thresholds = self.similarity_thresholds["email"]
        
        if similarity >= thresholds["acceptable"]:
            return {
                "field": "email",
                "passed": True,
                "similarity_score": similarity,
                "mismatch": None
            }
        else:
            severity = self._determine_severity(similarity, thresholds)
            return {
                "field": "email",
                "passed": False,
                "similarity_score": similarity,
                "mismatch": VerificationMismatch(
                    field="email",
                    entered_value=entered_email,
                    document_value=document_email,
                    mismatch_type="exact",
                    similarity_score=similarity,
                    severity=severity,
                    description=f"Email mismatch: {similarity:.1%} similarity"
                )
            }
    
    async def _verify_date_of_birth(self, entered_dob: str, document_dob: str) -> Dict[str, Any]:
        """Verify date of birth matches"""
        
        if not entered_dob or not document_dob:
            return {
                "field": "date_of_birth",
                "passed": True,  # DOB might not be captured in step 1
                "similarity_score": 1.0,
                "note": "DOB verification skipped - not available",
                "mismatch": None
            }
        
        # Try to parse and compare dates
        try:
            # Normalize date formats
            entered_normalized = self._normalize_date(entered_dob)
            document_normalized = self._normalize_date(document_dob)
            
            if entered_normalized == document_normalized:
                return {
                    "field": "date_of_birth",
                    "passed": True,
                    "similarity_score": 1.0,
                    "mismatch": None
                }
            else:
                return {
                    "field": "date_of_birth",
                    "passed": False,
                    "similarity_score": 0.0,
                    "mismatch": VerificationMismatch(
                        field="date_of_birth",
                        entered_value=entered_dob,
                        document_value=document_dob,
                        mismatch_type="exact",
                        similarity_score=0.0,
                        severity="high",
                        description="Date of birth does not match between entered data and document"
                    )
                }
        except Exception:
            return {
                "field": "date_of_birth",
                "passed": False,
                "similarity_score": 0.0,
                "mismatch": VerificationMismatch(
                    field="date_of_birth",
                    entered_value=entered_dob,
                    document_value=document_dob,
                    mismatch_type="format",
                    similarity_score=0.0,
                    severity="medium",
                    description="Unable to parse or compare dates"
                )
            }
    
    async def _verify_address(self, entered_address: str, document_address: str) -> Dict[str, Any]:
        """Verify address matches"""
        
        if not entered_address or not document_address:
            return {
                "field": "address",
                "passed": True,  # Address might not be captured in step 1
                "similarity_score": 1.0,
                "note": "Address verification skipped - not available",
                "mismatch": None
            }
        
        # Normalize addresses
        entered_normalized = self._normalize_address(entered_address)
        document_normalized = self._normalize_address(document_address)
        
        similarity = fuzz.token_set_ratio(entered_normalized, document_normalized) / 100.0
        
        if similarity >= 0.8:  # Address threshold
            return {
                "field": "address",
                "passed": True,
                "similarity_score": similarity,
                "mismatch": None
            }
        else:
            severity = "medium" if similarity >= 0.6 else "high"
            return {
                "field": "address",
                "passed": False,
                "similarity_score": similarity,
                "mismatch": VerificationMismatch(
                    field="address",
                    entered_value=entered_address,
                    document_value=document_address,
                    mismatch_type="similarity",
                    similarity_score=similarity,
                    severity=severity,
                    description=f"Address mismatch: {similarity:.1%} similarity"
                )
            }
    
    def _normalize_name(self, name: str) -> str:
        """Normalize name for comparison"""
        if not name:
            return ""
        
        # Convert to lowercase, remove extra spaces, punctuation
        normalized = re.sub(r'[^\w\s]', '', name.lower().strip())
        normalized = re.sub(r'\s+', ' ', normalized)
        
        return normalized
    
    def _normalize_address(self, address: str) -> str:
        """Normalize address for comparison"""
        if not address:
            return ""
        
        # Convert to lowercase, normalize common abbreviations
        normalized = address.lower().strip()
        
        # Common address abbreviations
        replacements = {
            'street': 'st', 'avenue': 'ave', 'road': 'rd', 'boulevard': 'blvd',
            'drive': 'dr', 'lane': 'ln', 'court': 'ct', 'place': 'pl',
            'apartment': 'apt', 'suite': 'ste', 'unit': 'unit'
        }
        
        for full, abbrev in replacements.items():
            normalized = normalized.replace(full, abbrev)
        
        # Remove extra spaces and punctuation
        normalized = re.sub(r'[^\w\s]', ' ', normalized)
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
    
    def _normalize_date(self, date_str: str) -> str:
        """Normalize date string for comparison"""
        if not date_str:
            return ""
        
        # Try common date formats
        import dateutil.parser
        try:
            parsed_date = dateutil.parser.parse(date_str)
            return parsed_date.strftime("%Y-%m-%d")
        except:
            # If parsing fails, return original string normalized
            return re.sub(r'[^\d-/]', '', date_str)
    
    def _check_name_variations(self, name1: str, name2: str) -> float:
        """Check for common name variations and return bonus similarity"""
        
        words1 = set(name1.split())
        words2 = set(name2.split())
        
        bonus = 0.0
        
        for word1 in words1:
            for word2 in words2:
                # Check if words are variations of each other
                if word1 in self.name_variations.get(word2, []) or word2 in self.name_variations.get(word1, []):
                    bonus += 0.1
                # Check if one is a substring of the other (nicknames)
                elif word1 in word2 or word2 in word1:
                    bonus += 0.05
        
        return min(bonus, 0.3)  # Cap bonus at 30%
    
    def _determine_severity(self, similarity: float, thresholds: Dict[str, float]) -> str:
        """Determine severity based on similarity and thresholds"""
        
        if similarity >= thresholds["acceptable"]:
            return "low"
        elif similarity >= thresholds["suspicious"]:
            return "medium"
        elif similarity >= thresholds["reject"]:
            return "high"
        else:
            return "critical"
    
    def _calculate_verification_score(self, verification_results: Dict[str, Any], 
                                    mismatches: List[VerificationMismatch]) -> float:
        """Calculate overall verification score"""
        
        if not verification_results:
            return 0.0
        
        # Base score from individual field scores
        field_scores = []
        for result in verification_results.values():
            if result.get("passed", False):
                field_scores.append(result.get("similarity_score", 1.0))
            else:
                field_scores.append(result.get("similarity_score", 0.0))
        
        base_score = sum(field_scores) / len(field_scores) if field_scores else 0.0
        
        # Apply penalties for mismatches
        penalty = 0.0
        for mismatch in mismatches:
            if mismatch.severity == "critical":
                penalty += 0.4
            elif mismatch.severity == "high":
                penalty += 0.2
            elif mismatch.severity == "medium":
                penalty += 0.1
            elif mismatch.severity == "low":
                penalty += 0.05
        
        final_score = max(base_score - penalty, 0.0)
        return min(final_score, 1.0)
    
    def _make_verification_decision(self, overall_score: float, 
                                  mismatches: List[VerificationMismatch]) -> Dict[str, Any]:
        """Make verification decision based on score and mismatches"""
        
        # Check for critical mismatches (auto-reject)
        critical_mismatches = [m for m in mismatches if m.severity == "critical"]
        if critical_mismatches:
            return {
                "passed": False,
                "decision": "rejected",
                "confidence": 0.95,
                "manual_review": False,
                "reason": "Critical data mismatches detected"
            }
        
        # Check for multiple high-severity mismatches
        high_mismatches = [m for m in mismatches if m.severity == "high"]
        if len(high_mismatches) >= 2:
            return {
                "passed": False,
                "decision": "rejected",
                "confidence": 0.9,
                "manual_review": False,
                "reason": "Multiple high-severity mismatches"
            }
        
        # Score-based decisions
        if overall_score >= 0.9:
            return {
                "passed": True,
                "decision": "approved",
                "confidence": overall_score,
                "manual_review": False,
                "reason": "All data matches successfully"
            }
        elif overall_score >= 0.7:
            return {
                "passed": False,
                "decision": "manual_review",
                "confidence": overall_score,
                "manual_review": True,
                "reason": "Minor discrepancies require manual review"
            }
        else:
            return {
                "passed": False,
                "decision": "rejected",
                "confidence": 1.0 - overall_score,
                "manual_review": False,
                "reason": "Significant data mismatches"
            }
    
    def _generate_rejection_reasons(self, mismatches: List[VerificationMismatch]) -> List[str]:
        """Generate specific rejection reasons for final report"""
        
        reasons = []
        
        for mismatch in mismatches:
            if mismatch.severity in ["critical", "high"]:
                reason = f"❌ {mismatch.field.replace('_', ' ').title()} Mismatch: "
                reason += f"Entered '{mismatch.entered_value}' does not match document '{mismatch.document_value}'"
                if mismatch.similarity_score > 0:
                    reason += f" (Similarity: {mismatch.similarity_score:.1%})"
                reasons.append(reason)
        
        return reasons
    
    def _generate_verification_recommendations(self, mismatches: List[VerificationMismatch]) -> List[str]:
        """Generate verification recommendations"""
        
        recommendations = []
        
        if not mismatches:
            recommendations.append("✅ All personal details match document data perfectly")
            return recommendations
        
        for mismatch in mismatches:
            if mismatch.severity == "critical":
                recommendations.append(f"🚨 Critical: Re-verify {mismatch.field.replace('_', ' ')} with original document")
            elif mismatch.severity == "high":
                recommendations.append(f"⚠️ High Priority: Manual review required for {mismatch.field.replace('_', ' ')}")
            elif mismatch.severity == "medium":
                recommendations.append(f"📋 Medium: Consider additional verification for {mismatch.field.replace('_', ' ')}")
        
        return recommendations
    
    def _mismatch_to_dict(self, mismatch: VerificationMismatch) -> Dict[str, Any]:
        """Convert mismatch object to dictionary"""
        return {
            "field": mismatch.field,
            "entered_value": mismatch.entered_value,
            "document_value": mismatch.document_value,
            "mismatch_type": mismatch.mismatch_type,
            "similarity_score": round(mismatch.similarity_score, 3),
            "severity": mismatch.severity,
            "description": mismatch.description
        }


# Global document cross verifier instance
document_cross_verifier = DocumentCrossVerifier()

# Utility functions for easy integration
async def verify_personal_vs_document_data(personal_info: Dict[str, Any], 
                                         document_data: Dict[str, Any]) -> Dict[str, Any]:
    """Verify personal information against document data"""
    return await document_cross_verifier.verify_document_against_personal_info(personal_info, document_data)

async def quick_verification_check(personal_info: Dict[str, Any], 
                                 document_data: Dict[str, Any]) -> bool:
    """Quick verification check - returns True if verification passes"""
    result = await document_cross_verifier.verify_document_against_personal_info(personal_info, document_data)
    return result.get("verification_passed", False)

if __name__ == "__main__":
    print("🔍 Document Cross-Verification System initialized!") 
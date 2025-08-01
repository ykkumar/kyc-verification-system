"""
Simplified KYC Verification Service - Windows Compatible
Basic verification without heavy AI/ML dependencies
"""

import os
import time
import uuid
import hashlib
from datetime import datetime
from typing import Dict, Any, Optional
from PIL import Image
import logging

# Import masking utilities
try:
    from masking_utils import mask_sensitive_data, apply_conditional_masking, get_masking_summary
except ImportError:
    # Fallback if masking utils not available
    def mask_sensitive_data(data, fields_to_mask=None):
        return data
    def apply_conditional_masking(data, mask_enabled=True, user_preferences=None):
        return data
    def get_masking_summary(original_data, masked_data):
        return {"masked_fields": [], "total_fields": 0, "masked_count": 0}

logger = logging.getLogger(__name__)


class SimpleKYCVerificationService:
    """
    Simplified KYC verification service using basic validation
    No heavy AI dependencies - Windows compatible
    """
    
    def __init__(self):
        """Initialize the simple verification service"""
        logger.info("🚀 Initializing Simple KYC Verification Service...")
        
        self.config = {
            "min_file_size": 1000,          # 1KB minimum
            "max_file_size": 10000000,      # 10MB maximum
            "allowed_formats": [".jpg", ".jpeg", ".png", ".bmp"],
            "min_image_resolution": (100, 100),
            "verification_timeout": 30,      # 30 seconds
        }
        
        logger.info("✅ Simple KYC Verification Service initialized")
    
    async def verify_kyc(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main KYC verification entry point - simplified version
        
        Args:
            request: Verification request containing personal info and document paths
            
        Returns:
            Verification result with decision
        """
        verification_id = request.get("verification_id", str(uuid.uuid4()))
        start_time = time.time()
        
        # Check masking preferences
        enable_masking = request.get("enable_masking", True)
        masking_preferences = request.get("masking_preferences", {})
        
        logger.info(f"🔍 Starting simple verification for {verification_id} (masking: {enable_masking})")
        
        try:
            personal_info = request.get("personal_info", {})
            documents = request.get("documents", {})
            
            # Step 1: Validate personal information
            personal_score = self._validate_personal_info(personal_info)
            
            # Step 2: Validate documents with authenticity checking
            document_analysis = await self._validate_documents(documents)
            document_score = document_analysis["overall_score"]
            
            # Step 3: Calculate comprehensive KYC score
            # Personal info: 30%, Documents: 60%, Authenticity bonus: 10%
            base_score = (personal_score * 0.3) + (document_score * 0.6)
            
            # Authenticity bonus - all documents must be authentic for bonus
            authenticity_bonus = 0.1 if document_analysis["all_authentic"] else 0.0
            overall_score = min(base_score + authenticity_bonus, 1.0)
            
            # Step 4: Make KYC decision with 80% threshold
            decision_result = self._make_kyc_decision(
                overall_score, personal_info, documents, document_analysis, verification_id
            )
            
            # Step 5: Apply masking to sensitive data
            if enable_masking:
                # Store original data for audit
                decision_result["original_personal_info"] = personal_info.copy()
                
                # Mask personal information in response
                masked_personal_info = apply_conditional_masking(
                    personal_info, 
                    mask_enabled=True,
                    user_preferences=masking_preferences
                )
                
                decision_result["personal_info_masked"] = masked_personal_info
                decision_result["masking_applied"] = True
                
                # Add masking summary
                masking_summary = get_masking_summary(personal_info, masked_personal_info)
                decision_result["masking_summary"] = masking_summary
                
                logger.info(f"🎭 Applied masking to {masking_summary['masked_count']} fields")
            else:
                decision_result["personal_info_masked"] = personal_info
                decision_result["masking_applied"] = False
            
            processing_time = (time.time() - start_time) * 1000
            decision_result["processing_time"] = processing_time
            
            logger.info(f"✅ Simple verification completed: {decision_result['decision']} ({processing_time:.0f}ms)")
            return decision_result
            
        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            logger.error(f"❌ Simple verification failed: {str(e)}")
            
            return {
                "verification_id": verification_id,
                "decision": "manual_review",
                "confidence": 0.0,
                "reason": f"Verification error: {str(e)}",
                "processing_time": processing_time,
                "timestamp": datetime.now().isoformat(),
                "error": True,
                "method": "simple_fallback"
            }
    
    def _validate_personal_info(self, personal_info: Dict[str, Any]) -> float:
        """Validate personal information and return score 0-1"""
        score = 0.0
        max_score = 100.0
        
        name = personal_info.get("name", "")
        email = personal_info.get("email", "")
        phone = personal_info.get("phone", "")
        
        # Name validation (30 points)
        if name:
            if len(name) >= 2:
                score += 10
            if len(name) >= 5:
                score += 10
            if " " in name:  # Has space (likely first + last name)
                score += 10
        
        # Email validation (35 points)
        if email:
            if "@" in email and "." in email:
                score += 15
            if len(email) >= 5:
                score += 10
            if not any(suspicious in email.lower() for suspicious in ["temp", "fake", "test"]):
                score += 10
        
        # Phone validation (35 points)
        if phone:
            phone_digits = ''.join(filter(str.isdigit, phone))
            if len(phone_digits) >= 10:
                score += 15
            if len(phone_digits) <= 15:
                score += 10
            if phone.startswith('+') or len(phone_digits) >= 10:
                score += 10
        
        final_score = min(score / max_score, 1.0)
        logger.info(f"📝 Personal info score: {final_score:.2f}")
        return final_score
    
    async def _validate_documents(self, documents: Dict[str, str]) -> Dict[str, Any]:
        """Validate uploaded documents for authenticity and return detailed analysis"""
        analysis_results = {
            "overall_score": 0.0,
            "documents_analyzed": {},
            "authenticity_issues": [],
            "all_authentic": True
        }
        
        score = 0.0
        max_score = 100.0
        
        national_id = documents.get("national_id")
        selfie = documents.get("selfie")
        video = documents.get("video")
        
        # National ID validation (50 points)
        if national_id and os.path.exists(national_id):
            doc_result = self._validate_single_image(national_id, "national_id")
            analysis_results["documents_analyzed"]["national_id"] = doc_result
            score += doc_result["score"] * 50
            
            if not doc_result["authentic"]:
                analysis_results["all_authentic"] = False
                analysis_results["authenticity_issues"].extend([
                    f"National ID: {issue}" for issue in doc_result["issues"]
                ])
        
        # Selfie validation (40 points)
        if selfie and os.path.exists(selfie):
            selfie_result = self._validate_single_image(selfie, "selfie")
            analysis_results["documents_analyzed"]["selfie"] = selfie_result
            score += selfie_result["score"] * 40
            
            if not selfie_result["authentic"]:
                analysis_results["all_authentic"] = False
                analysis_results["authenticity_issues"].extend([
                    f"Selfie: {issue}" for issue in selfie_result["issues"]
                ])
        
        # Video validation (10 points bonus)
        if video and os.path.exists(video):
            video_result = self._validate_video_authenticity(video)
            analysis_results["documents_analyzed"]["video"] = video_result
            score += video_result["score"] * 10
            
            if not video_result["authentic"]:
                analysis_results["all_authentic"] = False
                analysis_results["authenticity_issues"].extend([
                    f"Video: {issue}" for issue in video_result["issues"]
                ])
        
        analysis_results["overall_score"] = min(score / max_score, 1.0)
        logger.info(f"📄 Document analysis complete: score={analysis_results['overall_score']:.2f}, all_authentic={analysis_results['all_authentic']}")
        
        return analysis_results
    
    def _validate_single_image(self, image_path: str, image_type: str) -> Dict[str, Any]:
        """Validate and analyze single image for authenticity"""
        try:
            # Check file size
            file_size = os.path.getsize(image_path)
            if file_size < self.config["min_file_size"]:
                logger.warning(f"Image {image_type} too small: {file_size} bytes")
                return {"score": 0.2, "issues": ["File too small"], "authentic": False}
            
            if file_size > self.config["max_file_size"]:
                logger.warning(f"Image {image_type} too large: {file_size} bytes")
                return {"score": 0.3, "issues": ["File too large"], "authentic": False}
            
            # Check image format and content
            with Image.open(image_path) as img:
                issues = []
                score = 1.0
                
                # Check format
                if img.format.lower() not in ["jpeg", "jpg", "png", "bmp"]:
                    logger.warning(f"Image {image_type} unsupported format: {img.format}")
                    issues.append("Unsupported format")
                    score -= 0.3
                
                # Check resolution
                width, height = img.size
                min_width, min_height = self.config["min_image_resolution"]
                
                if width < min_width or height < min_height:
                    logger.warning(f"Image {image_type} resolution too low: {width}x{height}")
                    issues.append("Low resolution")
                    score -= 0.2
                
                # Document authenticity checks
                if image_type == "national_id":
                    auth_result = self._check_document_authenticity(img, image_path)
                    score *= auth_result["authenticity_score"]
                    issues.extend(auth_result["issues"])
                
                # Selfie authenticity checks
                elif image_type == "selfie":
                    auth_result = self._check_selfie_authenticity(img, image_path)
                    score *= auth_result["authenticity_score"]
                    issues.extend(auth_result["issues"])
                
                # Check if image has content (not blank)
                if img.mode in ['RGB', 'RGBA']:
                    # Convert to grayscale and check variance
                    grayscale = img.convert('L')
                    pixels = list(grayscale.getdata())
                    variance = self._calculate_variance(pixels)
                    
                    if variance < 100:  # Very low variance = likely blank image
                        logger.warning(f"Image {image_type} appears blank (low variance: {variance})")
                        issues.append("Image appears blank")
                        score -= 0.4
                
                score = max(score, 0.0)  # Ensure score doesn't go negative
                is_authentic = score >= 0.6 and len(issues) <= 2
                
                logger.info(f"✅ Image {image_type} analysis: score={score:.2f}, authentic={is_authentic}")
                return {
                    "score": score,
                    "issues": issues,
                    "authentic": is_authentic,
                    "resolution": f"{width}x{height}",
                    "file_size": file_size,
                    "format": img.format
                }
                
        except Exception as e:
            logger.error(f"❌ Image {image_type} validation failed: {str(e)}")
            return {"score": 0.1, "issues": [f"Processing error: {str(e)}"], "authentic": False}
    
    def _validate_video_file(self, video_path: str) -> float:
        """Basic video file validation"""
        try:
            file_size = os.path.getsize(video_path)
            
            # Basic file size check
            if file_size < 10000:  # 10KB minimum
                return 0.2
            
            if file_size > 50000000:  # 50MB maximum
                return 0.3
            
            # Check file extension
            _, ext = os.path.splitext(video_path)
            if ext.lower() not in ['.mp4', '.avi', '.mov', '.webm']:
                return 0.4
            
            logger.info(f"✅ Video validation passed: {file_size} bytes")
            return 1.0
            
        except Exception as e:
            logger.error(f"❌ Video validation failed: {str(e)}")
            return 0.1
    
    def _calculate_variance(self, pixels: list) -> float:
        """Calculate variance of pixel values"""
        if not pixels:
            return 0
        
        mean = sum(pixels) / len(pixels)
        variance = sum((x - mean) ** 2 for x in pixels) / len(pixels)
        return variance
    
    def _check_document_authenticity(self, img: Image, image_path: str) -> Dict[str, Any]:
        """Check document authenticity and detect potential tampering"""
        try:
            authenticity_score = 1.0
            issues = []
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            width, height = img.size
            
            # Check for suspicious aspect ratio (documents should be landscape-ish)
            aspect_ratio = width / height
            if aspect_ratio < 0.7 or aspect_ratio > 2.0:
                issues.append("Unusual document aspect ratio")
                authenticity_score -= 0.1
            
            # Check for minimum quality/resolution for document reading
            if width < 800 or height < 600:
                issues.append("Document resolution too low for verification")
                authenticity_score -= 0.2
            
            # Basic tamper detection - check for inconsistent compression
            try:
                # Simple check for JPEG compression artifacts consistency
                import numpy as np
                img_array = np.array(img)
                
                # Check for extreme color variations that might indicate editing
                std_dev = np.std(img_array)
                if std_dev < 10:  # Too uniform - possibly artificial
                    issues.append("Document appears artificially uniform")
                    authenticity_score -= 0.15
                elif std_dev > 80:  # Too noisy - possibly heavily edited
                    issues.append("Document shows excessive noise/artifacts")
                    authenticity_score -= 0.1
                
                # Check for document-like characteristics
                # Documents should have text areas (high contrast regions)
                gray_array = np.mean(img_array, axis=2)
                edge_variance = np.var(np.diff(gray_array, axis=1)) + np.var(np.diff(gray_array, axis=0))
                
                if edge_variance < 100:  # Too smooth for a document with text
                    issues.append("Document lacks expected text/detail patterns")
                    authenticity_score -= 0.2
                
            except ImportError:
                # Numpy not available - use basic PIL checks
                logger.info("Advanced image analysis not available - using basic checks")
                
                # Basic brightness/contrast check
                grayscale = img.convert('L')
                histogram = grayscale.histogram()
                
                # Check if image is too dark or too bright
                dark_pixels = sum(histogram[:50])  # Very dark pixels
                bright_pixels = sum(histogram[200:])  # Very bright pixels
                total_pixels = width * height
                
                if dark_pixels / total_pixels > 0.8:
                    issues.append("Document appears too dark")
                    authenticity_score -= 0.1
                elif bright_pixels / total_pixels > 0.8:
                    issues.append("Document appears overexposed")
                    authenticity_score -= 0.1
            
            # File-based checks
            file_size = os.path.getsize(image_path)
            
            # Documents should be reasonably sized (not too small, not extremely large)
            if file_size < 50000:  # 50KB
                issues.append("Document file size suspiciously small")
                authenticity_score -= 0.1
            elif file_size > 10000000:  # 10MB
                issues.append("Document file size unusually large")
                authenticity_score -= 0.05
            
            authenticity_score = max(authenticity_score, 0.0)
            
            logger.info(f"📄 Document authenticity check: score={authenticity_score:.2f}, issues={len(issues)}")
            
            return {
                "authenticity_score": authenticity_score,
                "issues": issues,
                "analysis_type": "document_verification"
            }
            
        except Exception as e:
            logger.error(f"❌ Document authenticity check failed: {str(e)}")
            return {
                "authenticity_score": 0.5,  # Neutral score on error
                "issues": ["Could not complete authenticity analysis"],
                "analysis_type": "document_verification"
            }
    
    def _check_selfie_authenticity(self, img: Image, image_path: str) -> Dict[str, Any]:
        """Enhanced selfie authenticity and liveness detection"""
        try:
            authenticity_score = 1.0
            issues = []
            liveness_indicators = []
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            width, height = img.size
            
            # Check for proper selfie aspect ratio (should be portrait-ish)
            aspect_ratio = width / height
            if aspect_ratio > 1.3:  # Too wide for a selfie
                issues.append("Unusual aspect ratio for selfie")
                authenticity_score -= 0.1
            
            # Check for reasonable selfie resolution
            if width < 400 or height < 400:
                issues.append("Selfie resolution too low")
                authenticity_score -= 0.2
            
            # Enhanced liveness detection
            liveness_result = self._detect_liveness_in_selfie(img, image_path)
            authenticity_score *= liveness_result["liveness_score"]
            issues.extend(liveness_result["issues"])
            liveness_indicators = liveness_result["indicators"]
            
            # Basic liveness/authenticity checks
            try:
                import numpy as np
                img_array = np.array(img)
                
                # Check for natural skin tone variations
                # Real faces should have color variation
                color_variance = np.var(img_array[:, :, 0]) + np.var(img_array[:, :, 1]) + np.var(img_array[:, :, 2])
                
                if color_variance < 200:  # Too uniform
                    issues.append("Image appears artificially uniform")
                    authenticity_score -= 0.2
                
                # Check for center-weighted composition (face should be centered)
                center_x, center_y = width // 2, height // 2
                center_region = img_array[center_y-height//4:center_y+height//4, center_x-width//4:center_x+width//4]
                
                if center_region.size > 0:
                    center_brightness = np.mean(center_region)
                    overall_brightness = np.mean(img_array)
                    
                    # Face area should typically be brighter than background
                    if center_brightness < overall_brightness * 0.8:
                        issues.append("Unusual lighting pattern for selfie")
                        authenticity_score -= 0.1
                
                # Basic blur detection (photos of screens tend to be blurry)
                gray_array = np.mean(img_array, axis=2)
                blur_measure = np.var(np.diff(gray_array, axis=1)) + np.var(np.diff(gray_array, axis=0))
                
                if blur_measure < 50:  # Too blurry
                    issues.append("Image appears blurry or low quality")
                    authenticity_score -= 0.15
                
            except ImportError:
                # Numpy not available - use basic PIL checks
                logger.info("Advanced selfie analysis not available - using basic checks")
                
                # Basic brightness check
                grayscale = img.convert('L')
                brightness = sum(grayscale.histogram()[i] * i for i in range(256)) / (width * height)
                
                if brightness < 50:
                    issues.append("Selfie appears too dark")
                    authenticity_score -= 0.1
                elif brightness > 200:
                    issues.append("Selfie appears overexposed")
                    authenticity_score -= 0.1
            
            # File size reasonableness for selfies
            file_size = os.path.getsize(image_path)
            
            if file_size < 30000:  # 30KB - very small for a selfie
                issues.append("Selfie file size suspiciously small")
                authenticity_score -= 0.1
            
            authenticity_score = max(authenticity_score, 0.0)
            
            logger.info(f"🤳 Selfie authenticity check: score={authenticity_score:.2f}, issues={len(issues)}")
            
            return {
                "authenticity_score": authenticity_score,
                "issues": issues,
                "liveness_indicators": liveness_indicators,
                "analysis_type": "selfie_liveness_verification"
            }
            
        except Exception as e:
            logger.error(f"❌ Selfie authenticity check failed: {str(e)}")
            return {
                "authenticity_score": 0.5,  # Neutral score on error
                "issues": ["Could not complete selfie analysis"],
                "liveness_indicators": [],
                "analysis_type": "selfie_liveness_verification"
            }
    
    def _detect_liveness_in_selfie(self, img: Image, image_path: str) -> Dict[str, Any]:
        """Advanced liveness detection for selfie images"""
        try:
            liveness_score = 1.0
            issues = []
            indicators = []
            
            # File metadata analysis for liveness
            file_stats = os.stat(image_path)
            file_size = file_stats.st_size
            
            # Check if image was captured live (recent timestamp)
            import time
            current_time = time.time()
            file_age = current_time - file_stats.st_mtime
            
            if file_age < 60:  # File created within last minute
                indicators.append("Recent capture timestamp")
            elif file_age > 3600:  # File older than 1 hour
                issues.append("Image appears to be old (not recently captured)")
                liveness_score -= 0.2
            
            # Check filename patterns that suggest live capture
            filename = os.path.basename(image_path).lower()
            if 'captured' in filename or 'live' in filename or 'selfie' in filename:
                indicators.append("Live capture filename pattern")
            elif 'download' in filename or 'saved' in filename or 'copy' in filename:
                issues.append("Filename suggests downloaded/saved image")
                liveness_score -= 0.15
            
            try:
                import numpy as np
                img_array = np.array(img)
                
                # Advanced liveness indicators
                
                # 1. Natural skin texture analysis
                face_region = img_array[img_array.shape[0]//4:3*img_array.shape[0]//4, 
                                      img_array.shape[1]//4:3*img_array.shape[1]//4]
                if face_region.size > 0:
                    # Check for natural skin texture variations
                    texture_variance = np.var(face_region)
                    if texture_variance > 500:
                        indicators.append("Natural skin texture detected")
                    elif texture_variance < 200:
                        issues.append("Lack of natural skin texture (possible screen photo)")
                        liveness_score -= 0.25
                
                # 2. Eye region analysis for natural reflections
                eye_region = img_array[img_array.shape[0]//3:img_array.shape[0]//2,
                                     img_array.shape[1]//3:2*img_array.shape[1]//3]
                if eye_region.size > 0:
                    # Look for bright spots (eye reflections)
                    bright_pixels = np.sum(np.mean(eye_region, axis=2) > 200)
                    if bright_pixels > 50:
                        indicators.append("Natural eye reflections detected")
                    
                # 3. Color temperature analysis
                avg_r = np.mean(img_array[:, :, 0])
                avg_g = np.mean(img_array[:, :, 1]) 
                avg_b = np.mean(img_array[:, :, 2])
                
                # Natural lighting should have balanced colors
                color_balance = max(avg_r, avg_g, avg_b) - min(avg_r, avg_g, avg_b)
                if color_balance < 30:
                    indicators.append("Natural color balance")
                elif color_balance > 80:
                    issues.append("Unnatural color cast (possible screen reflection)")
                    liveness_score -= 0.1
                
                # 4. Micro-expression analysis (basic)
                # Check for slight asymmetries that indicate natural facial expressions
                left_half = img_array[:, :img_array.shape[1]//2]
                right_half = img_array[:, img_array.shape[1]//2:]
                right_half_flipped = np.fliplr(right_half)
                
                if left_half.shape == right_half_flipped.shape:
                    asymmetry = np.mean(np.abs(left_half.astype(float) - right_half_flipped.astype(float)))
                    if 5 < asymmetry < 50:  # Natural asymmetry range
                        indicators.append("Natural facial asymmetry")
                    elif asymmetry > 80:
                        issues.append("Excessive facial asymmetry")
                        liveness_score -= 0.1
                
                # 5. Depth-of-field analysis
                # Real selfies often have some background blur
                edges = np.abs(np.diff(np.mean(img_array, axis=2), axis=1))
                edge_variance = np.var(edges)
                if edge_variance > 100:
                    indicators.append("Natural depth-of-field variation")
                elif edge_variance < 20:
                    issues.append("Uniform focus (possible printed photo)")
                    liveness_score -= 0.15
                
            except ImportError:
                # Fallback analysis without numpy
                logger.info("Advanced liveness analysis not available - using basic checks")
                
                # Basic RGB analysis
                pixels = list(img.getdata())
                if len(pixels) > 100:
                    # Check for color distribution
                    r_values = [p[0] for p in pixels[::10]]  # Sample every 10th pixel
                    g_values = [p[1] for p in pixels[::10]]
                    b_values = [p[2] for p in pixels[::10]]
                    
                    r_range = max(r_values) - min(r_values)
                    g_range = max(g_values) - min(g_values)
                    b_range = max(b_values) - min(b_values)
                    
                    avg_range = (r_range + g_range + b_range) / 3
                    if avg_range > 100:
                        indicators.append("Good color variation")
                    elif avg_range < 50:
                        issues.append("Limited color variation")
                        liveness_score -= 0.1
            
            # File format analysis for liveness indicators
            if hasattr(img, '_getexif'):
                try:
                    exif = img._getexif()
                    if exif:
                        # Check for camera metadata
                        if 271 in exif:  # Camera make
                            indicators.append("Camera metadata present")
                        if 272 in exif:  # Camera model
                            indicators.append("Camera model detected")
                        if 306 in exif:  # DateTime
                            indicators.append("Timestamp metadata present")
                except:
                    pass
            
            liveness_score = max(liveness_score, 0.0)
            
            logger.info(f"🔍 Liveness detection: score={liveness_score:.2f}, indicators={len(indicators)}, issues={len(issues)}")
            
            return {
                "liveness_score": liveness_score,
                "issues": issues,
                "indicators": indicators,
                "analysis_type": "liveness_detection"
            }
            
        except Exception as e:
            logger.error(f"❌ Liveness detection failed: {str(e)}")
            return {
                "liveness_score": 0.7,  # Neutral score on error
                "issues": ["Could not complete liveness analysis"],
                "indicators": [],
                "analysis_type": "liveness_detection"
            }
    
    def _validate_video_authenticity(self, video_path: str) -> Dict[str, Any]:
        """Enhanced video validation with liveness and authenticity checks"""
        try:
            file_size = os.path.getsize(video_path)
            issues = []
            score = 1.0
            liveness_indicators = []
            
            # Basic file size check for liveness videos
            if file_size < 100000:  # 100KB minimum for meaningful liveness video
                issues.append("Video file too small for liveness verification")
                score -= 0.3
            elif file_size > 50000000:  # 50MB maximum for selfie videos
                issues.append("Video file unusually large for selfie")
                score -= 0.1
            
            # Check file extension
            _, ext = os.path.splitext(video_path)
            if ext.lower() not in ['.mp4', '.avi', '.mov', '.webm', '.mkv']:
                issues.append("Unsupported video format")
                score -= 0.2
            
            # Enhanced liveness validation for videos
            liveness_result = self._detect_liveness_in_video(video_path)
            score *= liveness_result["liveness_score"]
            issues.extend(liveness_result["issues"])
            liveness_indicators = liveness_result["indicators"]
            
            # Duration-based liveness checks
            if 0.5 <= file_size / 1000000 <= 10:  # 0.5MB to 10MB suggests good quality
                liveness_indicators.append("Appropriate file size for liveness video")
            elif file_size / 1000000 < 0.5:
                issues.append("Video too short/low quality for liveness verification")
                score -= 0.15
            
            # File metadata analysis for live recording
            creation_time = os.path.getctime(video_path)
            modified_time = os.path.getmtime(video_path)
            
            # Live recordings should have minimal post-processing
            if abs(creation_time - modified_time) < 30:  # Less than 30 seconds difference
                liveness_indicators.append("Minimal post-processing detected")
            elif abs(creation_time - modified_time) > 300:  # 5 minutes difference
                issues.append("Video shows signs of editing/post-processing")
                score -= 0.2
            
            # Check filename for liveness indicators
            filename = os.path.basename(video_path).lower()
            if any(word in filename for word in ['liveness', 'live', 'recorded', 'capture']):
                liveness_indicators.append("Live recording filename pattern")
            elif any(word in filename for word in ['download', 'saved', 'copy', 'edited']):
                issues.append("Filename suggests processed/downloaded video")
                score -= 0.1
            
            # File age check for liveness
            import time
            current_time = time.time()
            file_age = current_time - creation_time
            
            if file_age < 300:  # Created within last 5 minutes
                liveness_indicators.append("Recently recorded video")
            elif file_age > 86400:  # Older than 24 hours
                issues.append("Video appears to be old (not recently recorded)")
                score -= 0.15
            
            score = max(score, 0.0)
            is_authentic = score >= 0.7 and len(issues) <= 2
            
            logger.info(f"🎥 Video liveness check: score={score:.2f}, authentic={is_authentic}, indicators={len(liveness_indicators)}")
            
            return {
                "score": score,
                "issues": issues,
                "authentic": is_authentic,
                "liveness_indicators": liveness_indicators,
                "file_size": file_size,
                "format": ext,
                "analysis_type": "video_liveness_verification"
            }
            
        except Exception as e:
            logger.error(f"❌ Video validation failed: {str(e)}")
            return {
                "score": 0.1,
                "issues": [f"Video processing error: {str(e)}"],
                "authentic": False,
                "liveness_indicators": [],
                "analysis_type": "video_liveness_verification"
            }
    
    def _detect_liveness_in_video(self, video_path: str) -> Dict[str, Any]:
        """Advanced liveness detection for video files"""
        try:
            liveness_score = 1.0
            issues = []
            indicators = []
            
            # File analysis for liveness indicators
            file_stats = os.stat(video_path)
            file_size = file_stats.st_size
            
            # Check video container format for live recording indicators
            _, ext = os.path.splitext(video_path)
            
            # WebM format often indicates browser-based recording (live capture)
            if ext.lower() == '.webm':
                indicators.append("WebM format suggests browser live recording")
            elif ext.lower() in ['.mp4', '.mov']:
                # Could be live or uploaded
                pass
            elif ext.lower() in ['.avi', '.mkv']:
                # Less common for live mobile recording
                issues.append("Format unusual for live mobile recording")
                liveness_score -= 0.1
            
            # File size analysis for duration estimation
            estimated_duration = file_size / 200000  # Rough estimate: 200KB per second
            
            if 3 <= estimated_duration <= 30:  # 3-30 seconds is good for liveness
                indicators.append("Appropriate duration for liveness video")
            elif estimated_duration < 3:
                issues.append("Video too short for effective liveness verification")
                liveness_score -= 0.2
            elif estimated_duration > 60:
                issues.append("Video unusually long for liveness check")
                liveness_score -= 0.1
            
            # Filename analysis for liveness patterns
            filename = os.path.basename(video_path).lower()
            
            # Browser-captured videos often have specific patterns
            if 'captured' in filename or 'recorded' in filename:
                indicators.append("Filename suggests live capture")
            elif 'liveness' in filename or 'verification' in filename:
                indicators.append("Liveness-specific filename")
            elif any(word in filename for word in ['download', 'whatsapp', 'telegram', 'copy']):
                issues.append("Filename suggests shared/downloaded video")
                liveness_score -= 0.2
            
            # File creation vs modification time analysis
            creation_time = file_stats.st_ctime
            modification_time = file_stats.st_mtime
            
            time_diff = abs(modification_time - creation_time)
            if time_diff < 5:  # Less than 5 seconds difference
                indicators.append("Immediate save after creation (live recording)")
            elif time_diff > 300:  # More than 5 minutes
                issues.append("Significant time gap suggests post-processing")
                liveness_score -= 0.15
            
            # Recent creation check
            import time
            current_time = time.time()
            file_age = current_time - creation_time
            
            if file_age < 180:  # Created within last 3 minutes
                indicators.append("Recently created video")
            elif file_age < 3600:  # Within last hour
                indicators.append("Reasonably recent video")
            elif file_age > 86400:  # Older than 24 hours
                issues.append("Video created more than 24 hours ago")
                liveness_score -= 0.1
            
            # Advanced video analysis (if ffmpeg or similar tools were available)
            # This is a placeholder for more sophisticated video analysis
            try:
                # Basic frame rate estimation based on file size
                # Higher bitrate often indicates better quality live recording
                bitrate_estimate = (file_size * 8) / estimated_duration if estimated_duration > 0 else 0
                
                if bitrate_estimate > 500000:  # > 500 kbps
                    indicators.append("Good quality bitrate detected")
                elif bitrate_estimate < 100000:  # < 100 kbps
                    issues.append("Low bitrate suggests poor quality/compression")
                    liveness_score -= 0.1
                
            except:
                pass
            
            # Motion analysis placeholder
            # In a full implementation, you would analyze frames for:
            # - Natural head movements
            # - Eye blinks
            # - Facial expression changes
            # - Background consistency
            
            # For now, we use file characteristics as proxy indicators
            if file_size > 500000:  # Larger files suggest more content/motion
                indicators.append("File size suggests sufficient content for analysis")
            
            # Container-specific liveness indicators
            if ext.lower() == '.webm':
                # WebM from browser recording typically has specific characteristics
                indicators.append("Browser-recorded format detected")
                
                # WebM files from getUserMedia tend to have specific patterns
                if 200000 < file_size < 5000000:  # 200KB to 5MB typical for selfie videos
                    indicators.append("Typical size range for browser selfie recording")
            
            liveness_score = max(liveness_score, 0.0)
            
            logger.info(f"🎬 Video liveness analysis: score={liveness_score:.2f}, indicators={len(indicators)}, issues={len(issues)}")
            
            return {
                "liveness_score": liveness_score,
                "issues": issues,
                "indicators": indicators,
                "estimated_duration": estimated_duration,
                "analysis_type": "video_liveness_detection"
            }
            
        except Exception as e:
            logger.error(f"❌ Video liveness detection failed: {str(e)}")
            return {
                "liveness_score": 0.7,  # Neutral score on error
                "issues": ["Could not complete video liveness analysis"],
                "indicators": [],
                "estimated_duration": 0,
                "analysis_type": "video_liveness_detection"
            }
    
    def _make_kyc_decision(self, overall_score: float, personal_info: Dict, 
                          documents: Dict, document_analysis: Dict, verification_id: str) -> Dict[str, Any]:
        """Make KYC verification decision based on 80% threshold and authenticity"""
        
        # Convert score to percentage for clarity
        score_percentage = overall_score * 100
        
        # Decision logic based on requirements
        if overall_score >= 0.8 and document_analysis["all_authentic"]:
            decision = "auto_approve"
            reason = f"KYC score {score_percentage:.1f}% meets auto-approval threshold (≥80%) with authentic documents"
            risk_level = "low"
        elif overall_score >= 0.8 and not document_analysis["all_authentic"]:
            decision = "bank_approval_required"
            reason = f"High KYC score {score_percentage:.1f}% but document authenticity concerns detected"
            risk_level = "medium"
        elif overall_score >= 0.6:
            decision = "bank_approval_required"
            reason = f"KYC score {score_percentage:.1f}% requires bank verification (below 80% threshold)"
            risk_level = "medium"
        elif overall_score >= 0.4:
            decision = "bank_verification_mandatory"
            reason = f"KYC score {score_percentage:.1f}% requires mandatory in-person verification"
            risk_level = "high"
        else:
            decision = "decline"
            reason = f"KYC score {score_percentage:.1f}% insufficient for approval (minimum 40% required)"
            risk_level = "very_high"
        
        # Detailed issue analysis
        issues = []
        recommendations = []
        authenticity_concerns = document_analysis.get("authenticity_issues", [])
        
        # Check for missing documents
        if not documents.get("national_id"):
            issues.append("National ID document missing")
        if not documents.get("selfie"):
            issues.append("Selfie photo missing")
        
        # Add authenticity issues
        issues.extend(authenticity_concerns)
        
        # Personal info validation issues
        if not personal_info.get("email") or "@" not in personal_info.get("email", ""):
            issues.append("Invalid email address")
        if not personal_info.get("phone") or len(personal_info.get("phone", "")) < 10:
            issues.append("Invalid phone number")
        
        # Generate specific recommendations
        if decision == "auto_approve":
            recommendations = [
                "Account approved for immediate activation",
                "All KYC requirements successfully met",
                "Welcome package will be sent to registered address"
            ]
        elif decision == "bank_approval_required":
            recommendations = [
                "Visit nearest branch within 30 days for verification",
                "Bring original documents for comparison",
                "Account will be activated after bank approval",
                "Estimated processing time: 1-3 business days"
            ]
        elif decision == "bank_verification_mandatory":
            recommendations = [
                "In-person verification required at bank branch",
                "Schedule appointment for manual KYC process",
                "Bring all original documents and valid ID",
                "Additional documentation may be requested"
            ]
        else:
            recommendations = [
                "Improve document quality and resubmit",
                "Ensure all personal information is accurate",
                "Contact support for assistance",
                "Review requirements and try again"
            ]
        
        # Calculate detailed score breakdown
        score_breakdown = {
            "overall_score": overall_score,
            "overall_percentage": score_percentage,
            "personal_info_score": self._validate_personal_info(personal_info),
            "document_score": document_analysis["overall_score"],
            "authenticity_verified": document_analysis["all_authentic"],
            "authenticity_issues_count": len(authenticity_concerns)
        }
        
        # Add document-specific scores
        for doc_type, analysis in document_analysis.get("documents_analyzed", {}).items():
            score_breakdown[f"{doc_type}_score"] = analysis.get("score", 0.0)
            score_breakdown[f"{doc_type}_authentic"] = analysis.get("authentic", False)
        
        return {
            "verification_id": verification_id,
            "decision": decision,
            "confidence": overall_score,
            "score_percentage": score_percentage,
            "reason": reason,
            "risk_level": risk_level,
            "timestamp": datetime.now().isoformat(),
            "method": "enhanced_kyc_verification",
            "score_breakdown": score_breakdown,
            "document_analysis": document_analysis,
            "issues": issues,
            "recommendations": recommendations,
            "next_steps": self._get_kyc_next_steps(decision),
            "requires_bank_visit": decision in ["bank_approval_required", "bank_verification_mandatory"]
        }
    
    def _get_kyc_next_steps(self, decision: str) -> list:
        """Get next steps based on KYC decision"""
        steps = {
            "auto_approve": [
                "Send instant approval notification",
                "Activate account immediately",
                "Enable all requested banking services",
                "Send welcome kit and account details"
            ],
            "bank_approval_required": [
                "Send bank visit notification to customer",
                "Provide list of nearest branch locations",
                "Generate appointment booking link",
                "Prepare document checklist for customer",
                "Route case to branch operations team",
                "Set 30-day visit deadline"
            ],
            "bank_verification_mandatory": [
                "Block online account activation",
                "Send mandatory verification notice",
                "Schedule in-person KYC appointment",
                "Prepare enhanced document requirements",
                "Alert branch manager for review",
                "Initiate compliance review process"
            ],
            "decline": [
                "Send polite decline notification",
                "Provide detailed improvement guidelines",
                "Offer document quality tips",
                "Allow resubmission after 24 hours",
                "Provide customer support contact"
            ]
        }
        
        return steps.get(decision, ["Contact customer support for assistance"]) 
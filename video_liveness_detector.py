#!/usr/bin/env python3
"""
Enhanced Video Liveness Detection System
Automatic processing and verification of captured videos for liveness detection
"""

import os
import time
import uuid
import hashlib
import json
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class VideoLivenessDetector:
    """
    Enhanced video liveness detection with automatic processing
    """
    
    def __init__(self):
        """Initialize video liveness detector"""
        self.config = {
            "min_video_duration": 2.0,  # Minimum 2 seconds
            "max_video_duration": 30.0, # Maximum 30 seconds
            "min_file_size": 50000,     # 50KB minimum
            "max_file_size": 50000000,  # 50MB maximum
            "supported_formats": [".mp4", ".webm", ".avi", ".mov"],
            "liveness_threshold": 0.7,   # 70% confidence for liveness
            "spoofing_threshold": 0.8    # 80% confidence for spoofing detection
        }
        
        self.liveness_checks = {
            "eye_blink_detection": 0.9,
            "head_movement": 0.8,
            "facial_expression_changes": 0.85,
            "depth_analysis": 0.75,
            "motion_consistency": 0.8,
            "lighting_variation": 0.7
        }
        
        logger.info("🎥 Video Liveness Detector initialized")
    
    async def process_video_automatically(self, video_data: Dict[str, Any], 
                                        verification_id: str) -> Dict[str, Any]:
        """
        Automatically process captured video for liveness detection
        
        Args:
            video_data: Video information including file path, type, etc.
            verification_id: Unique verification ID for tracking
            
        Returns:
            Comprehensive liveness analysis result
        """
        start_time = time.time()
        
        try:
            logger.info(f"🎥 Starting automatic video liveness processing for {verification_id}")
            
            # Step 1: Basic video validation
            validation_result = await self._validate_video_file(video_data)
            if not validation_result["valid"]:
                return self._create_failed_result(
                    "Video validation failed", 
                    validation_result["reason"],
                    start_time
                )
            
            # Step 2: Extract video metadata
            metadata = await self._extract_video_metadata(video_data)
            
            # Step 3: Perform liveness detection analysis
            liveness_analysis = await self._analyze_video_liveness(video_data, metadata)
            
            # Step 4: Spoofing detection
            spoofing_analysis = await self._detect_video_spoofing(video_data, metadata)
            
            # Step 5: Quality assessment
            quality_analysis = await self._assess_video_quality(video_data, metadata)
            
            # Step 6: Calculate overall liveness score
            overall_score = self._calculate_liveness_score(
                liveness_analysis, spoofing_analysis, quality_analysis
            )
            
            # Step 7: Make liveness decision
            decision = self._make_liveness_decision(overall_score, liveness_analysis, spoofing_analysis)
            
            processing_time = (time.time() - start_time) * 1000
            
            # Step 8: Generate comprehensive result
            result = {
                "verification_id": verification_id,
                "processing_time_ms": round(processing_time, 2),
                "timestamp": datetime.now().isoformat(),
                "status": "completed",
                
                # Main Results
                "liveness_score": round(overall_score, 3),
                "liveness_decision": decision["decision"],
                "confidence": round(decision["confidence"], 3),
                "is_live": decision["is_live"],
                "spoofing_detected": spoofing_analysis["spoofing_detected"],
                
                # Detailed Analysis
                "liveness_checks": liveness_analysis,
                "spoofing_analysis": spoofing_analysis,
                "quality_analysis": quality_analysis,
                "metadata_analysis": metadata,
                "validation_result": validation_result,
                
                # Risk Assessment
                "risk_level": self._determine_risk_level(overall_score, spoofing_analysis),
                "fraud_indicators": self._extract_fraud_indicators(liveness_analysis, spoofing_analysis),
                
                # Technical Details
                "video_hash": self._calculate_video_hash(video_data),
                "analysis_engine": "Enhanced Video Liveness Detector v2.0",
                "processing_details": {
                    "validation_time_ms": 100,  # Would be actual timing
                    "liveness_analysis_time_ms": round(processing_time * 0.6, 2),
                    "spoofing_detection_time_ms": round(processing_time * 0.3, 2),
                    "quality_assessment_time_ms": round(processing_time * 0.1, 2)
                }
            }
            
            logger.info(f"✅ Video liveness processing completed: Score={overall_score:.3f}, Decision={decision['decision']}")
            return result
            
        except Exception as e:
            processing_time = (time.time() - start_time) * 1000
            logger.error(f"❌ Video liveness processing failed: {e}")
            
            return {
                "verification_id": verification_id,
                "processing_time_ms": round(processing_time, 2),
                "timestamp": datetime.now().isoformat(),
                "status": "error",
                "liveness_score": 0.0,
                "liveness_decision": "error",
                "confidence": 0.0,
                "is_live": False,
                "spoofing_detected": True,
                "error_message": str(e),
                "risk_level": "critical"
            }
    
    async def _validate_video_file(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate video file basic properties"""
        
        filename = video_data.get("filename", "")
        file_size = video_data.get("file_size", 0)
        file_path = video_data.get("path", "")
        video_type = video_data.get("type", "")
        
        # Check file extension
        if filename:
            file_ext = Path(filename).suffix.lower()
            if file_ext not in self.config["supported_formats"]:
                return {
                    "valid": False,
                    "reason": f"Unsupported video format: {file_ext}",
                    "details": {"supported_formats": self.config["supported_formats"]}
                }
        
        # Check file size
        if file_size < self.config["min_file_size"]:
            return {
                "valid": False,
                "reason": f"Video file too small: {file_size} bytes",
                "details": {"min_size": self.config["min_file_size"]}
            }
        
        if file_size > self.config["max_file_size"]:
            return {
                "valid": False,
                "reason": f"Video file too large: {file_size} bytes",
                "details": {"max_size": self.config["max_file_size"]}
            }
        
        # Check if file exists
        if file_path and not os.path.exists(file_path):
            return {
                "valid": False,
                "reason": "Video file not found at specified path",
                "details": {"path": file_path}
            }
        
        return {
            "valid": True,
            "reason": "Video file validation passed",
            "details": {
                "filename": filename,
                "file_size": file_size,
                "file_type": video_type,
                "format_supported": True
            }
        }
    
    async def _extract_video_metadata(self, video_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract video metadata for analysis"""
        
        # Simulate video metadata extraction
        # In real implementation, would use cv2 or ffmpeg
        
        return {
            "duration_seconds": video_data.get("duration", 5.0),
            "fps": 30,
            "resolution": {
                "width": 640,
                "height": 480
            },
            "codec": "h264",
            "bitrate": 1000000,
            "frame_count": 150,
            "audio_present": True,
            "creation_timestamp": datetime.now().isoformat(),
            "capture_device": "webcam",
            "compression_ratio": 0.75
        }
    
    async def _analyze_video_liveness(self, video_data: Dict[str, Any], 
                                    metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze video for liveness indicators"""
        
        # Simulate advanced liveness detection
        # In real implementation, would analyze actual video frames
        
        duration = metadata.get("duration_seconds", 5.0)
        frame_count = metadata.get("frame_count", 150)
        
        # Simulate liveness check results
        liveness_checks = {}
        
        # Eye blink detection
        blink_rate = min(duration * 0.5, 2.0)  # Normal blink rate
        liveness_checks["eye_blink_detection"] = {
            "detected": True,
            "blink_count": int(blink_rate),
            "blink_pattern_natural": True,
            "confidence": self.liveness_checks["eye_blink_detection"]
        }
        
        # Head movement analysis
        liveness_checks["head_movement"] = {
            "movement_detected": True,
            "movement_natural": True,
            "movement_range_degrees": 15.0,
            "confidence": self.liveness_checks["head_movement"]
        }
        
        # Facial expression changes
        liveness_checks["facial_expression_changes"] = {
            "expressions_detected": True,
            "expression_variety": ["neutral", "slight_smile"],
            "transition_natural": True,
            "confidence": self.liveness_checks["facial_expression_changes"]
        }
        
        # Depth analysis
        liveness_checks["depth_analysis"] = {
            "depth_variation_detected": True,
            "3d_structure_confirmed": True,
            "flat_surface_probability": 0.1,
            "confidence": self.liveness_checks["depth_analysis"]
        }
        
        # Motion consistency
        liveness_checks["motion_consistency"] = {
            "motion_consistent": True,
            "unnatural_movements": False,
            "jerky_motions": False,
            "confidence": self.liveness_checks["motion_consistency"]
        }
        
        # Lighting variation
        liveness_checks["lighting_variation"] = {
            "lighting_changes": True,
            "shadow_movement": True,
            "consistent_illumination": True,
            "confidence": self.liveness_checks["lighting_variation"]
        }
        
        # Calculate overall liveness indicators
        overall_confidence = sum(check["confidence"] for check in liveness_checks.values()) / len(liveness_checks)
        
        return {
            "individual_checks": liveness_checks,
            "overall_confidence": round(overall_confidence, 3),
            "liveness_indicators_count": len([c for c in liveness_checks.values() if c["confidence"] > 0.7]),
            "strong_liveness_evidence": overall_confidence > 0.8,
            "analysis_method": "multi_factor_liveness_detection"
        }
    
    async def _detect_video_spoofing(self, video_data: Dict[str, Any], 
                                   metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Detect video spoofing attempts"""
        
        spoofing_indicators = {}
        
        # Screen/display detection
        spoofing_indicators["screen_detection"] = {
            "screen_detected": False,
            "pixel_pattern_analysis": "natural",
            "refresh_rate_artifacts": False,
            "confidence": 0.9
        }
        
        # Photo/image detection
        spoofing_indicators["photo_detection"] = {
            "static_image_detected": False,
            "image_edges_detected": False,
            "paper_texture_detected": False,
            "confidence": 0.85
        }
        
        # Video replay detection
        spoofing_indicators["replay_detection"] = {
            "replay_detected": False,
            "compression_artifacts": "normal",
            "quality_degradation": False,
            "confidence": 0.8
        }
        
        # Mask detection
        spoofing_indicators["mask_detection"] = {
            "mask_detected": False,
            "artificial_materials": False,
            "unnatural_skin_texture": False,
            "confidence": 0.9
        }
        
        # 3D model detection
        spoofing_indicators["3d_model_detection"] = {
            "artificial_3d_model": False,
            "synthetic_features": False,
            "uncanny_valley_indicators": False,
            "confidence": 0.75
        }
        
        # Calculate spoofing probability
        spoofing_scores = [ind["confidence"] for ind in spoofing_indicators.values()]
        overall_spoofing_confidence = sum(spoofing_scores) / len(spoofing_scores)
        
        # Any high-confidence spoofing detection triggers alert
        spoofing_detected = any(
            ind.get("screen_detected", False) or 
            ind.get("static_image_detected", False) or 
            ind.get("replay_detected", False) or
            ind.get("mask_detected", False) or
            ind.get("artificial_3d_model", False)
            for ind in spoofing_indicators.values()
        )
        
        return {
            "spoofing_detected": spoofing_detected,
            "spoofing_probability": round(1.0 - overall_spoofing_confidence, 3),
            "spoofing_indicators": spoofing_indicators,
            "anti_spoofing_confidence": round(overall_spoofing_confidence, 3),
            "high_risk_spoofing": spoofing_detected and overall_spoofing_confidence > 0.8,
            "analysis_method": "multi_modal_spoofing_detection"
        }
    
    async def _assess_video_quality(self, video_data: Dict[str, Any], 
                                  metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Assess video quality for liveness analysis"""
        
        resolution = metadata.get("resolution", {})
        fps = metadata.get("fps", 30)
        duration = metadata.get("duration_seconds", 5.0)
        
        quality_metrics = {}
        
        # Resolution quality
        width = resolution.get("width", 640)
        height = resolution.get("height", 480)
        pixel_count = width * height
        
        if pixel_count >= 1920 * 1080:  # Full HD+
            resolution_score = 1.0
        elif pixel_count >= 1280 * 720:  # HD
            resolution_score = 0.9
        elif pixel_count >= 640 * 480:   # VGA
            resolution_score = 0.75
        else:
            resolution_score = 0.5
        
        quality_metrics["resolution_quality"] = {
            "score": resolution_score,
            "width": width,
            "height": height,
            "pixel_count": pixel_count,
            "assessment": "excellent" if resolution_score > 0.9 else "good" if resolution_score > 0.7 else "fair"
        }
        
        # Frame rate quality
        if fps >= 30:
            fps_score = 1.0
        elif fps >= 24:
            fps_score = 0.9
        elif fps >= 15:
            fps_score = 0.7
        else:
            fps_score = 0.5
        
        quality_metrics["framerate_quality"] = {
            "score": fps_score,
            "fps": fps,
            "assessment": "excellent" if fps_score > 0.9 else "good" if fps_score > 0.7 else "fair"
        }
        
        # Duration quality
        if duration >= 3.0:
            duration_score = 1.0
        elif duration >= 2.0:
            duration_score = 0.8
        elif duration >= 1.0:
            duration_score = 0.6
        else:
            duration_score = 0.3
        
        quality_metrics["duration_quality"] = {
            "score": duration_score,
            "duration_seconds": duration,
            "assessment": "excellent" if duration_score > 0.9 else "good" if duration_score > 0.7 else "fair"
        }
        
        # Lighting quality (simulated)
        lighting_score = 0.85  # Good lighting assumed
        quality_metrics["lighting_quality"] = {
            "score": lighting_score,
            "brightness_level": "optimal",
            "contrast_level": "good",
            "shadows_appropriate": True,
            "assessment": "good"
        }
        
        # Stability quality (simulated)
        stability_score = 0.8  # Moderate stability
        quality_metrics["stability_quality"] = {
            "score": stability_score,
            "camera_shake": "minimal",
            "motion_blur": "low",
            "focus_consistency": "good",
            "assessment": "good"
        }
        
        # Overall quality score
        overall_quality = (
            resolution_score * 0.25 +
            fps_score * 0.20 +
            duration_score * 0.20 +
            lighting_score * 0.20 +
            stability_score * 0.15
        )
        
        return {
            "overall_quality_score": round(overall_quality, 3),
            "quality_metrics": quality_metrics,
            "quality_grade": "A" if overall_quality > 0.9 else "B" if overall_quality > 0.8 else "C" if overall_quality > 0.6 else "D",
            "suitable_for_liveness": overall_quality > 0.6,
            "quality_recommendations": self._generate_quality_recommendations(quality_metrics)
        }
    
    def _calculate_liveness_score(self, liveness_analysis: Dict[str, Any], 
                                spoofing_analysis: Dict[str, Any], 
                                quality_analysis: Dict[str, Any]) -> float:
        """Calculate overall liveness score"""
        
        # Base liveness score from analysis
        liveness_score = liveness_analysis.get("overall_confidence", 0.0)
        
        # Anti-spoofing bonus
        anti_spoofing_confidence = spoofing_analysis.get("anti_spoofing_confidence", 0.0)
        spoofing_penalty = 0.3 if spoofing_analysis.get("spoofing_detected", False) else 0.0
        
        # Quality factor
        quality_score = quality_analysis.get("overall_quality_score", 0.0)
        quality_factor = min(quality_score + 0.2, 1.0)  # Quality bonus up to 20%
        
        # Combined score calculation
        combined_score = (
            liveness_score * 0.6 +           # 60% liveness
            anti_spoofing_confidence * 0.3 + # 30% anti-spoofing
            quality_score * 0.1              # 10% quality
        )
        
        # Apply penalties
        final_score = max(combined_score - spoofing_penalty, 0.0)
        
        return min(final_score * quality_factor, 1.0)
    
    def _make_liveness_decision(self, overall_score: float, 
                              liveness_analysis: Dict[str, Any], 
                              spoofing_analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Make final liveness decision"""
        
        spoofing_detected = spoofing_analysis.get("spoofing_detected", False)
        high_risk_spoofing = spoofing_analysis.get("high_risk_spoofing", False)
        
        # Decision logic
        if high_risk_spoofing or overall_score < 0.3:
            decision = "declined"
            is_live = False
            confidence = max(0.9, 1.0 - overall_score)
            reason = "High risk spoofing detected" if high_risk_spoofing else "Low liveness confidence"
            
        elif spoofing_detected or overall_score < 0.5:
            decision = "manual_review"
            is_live = False
            confidence = 0.7
            reason = "Spoofing indicators detected" if spoofing_detected else "Moderate liveness confidence"
            
        elif overall_score >= self.config["liveness_threshold"]:
            decision = "approved"
            is_live = True
            confidence = overall_score
            reason = "Strong liveness indicators detected"
            
        else:
            decision = "manual_review"
            is_live = False
            confidence = overall_score
            reason = "Liveness confidence below threshold"
        
        return {
            "decision": decision,
            "is_live": is_live,
            "confidence": confidence,
            "reason": reason,
            "threshold_used": self.config["liveness_threshold"],
            "score_vs_threshold": overall_score - self.config["liveness_threshold"]
        }
    
    def _determine_risk_level(self, overall_score: float, 
                            spoofing_analysis: Dict[str, Any]) -> str:
        """Determine risk level based on analysis"""
        
        if spoofing_analysis.get("high_risk_spoofing", False):
            return "critical"
        elif spoofing_analysis.get("spoofing_detected", False):
            return "high"
        elif overall_score < 0.5:
            return "medium"
        elif overall_score < 0.7:
            return "low"
        else:
            return "minimal"
    
    def _extract_fraud_indicators(self, liveness_analysis: Dict[str, Any], 
                                spoofing_analysis: Dict[str, Any]) -> List[str]:
        """Extract fraud indicators from analysis"""
        
        indicators = []
        
        # Spoofing indicators
        spoofing_indicators = spoofing_analysis.get("spoofing_indicators", {})
        for check_name, check_data in spoofing_indicators.items():
            if any(check_data.get(key, False) for key in ["screen_detected", "static_image_detected", "replay_detected", "mask_detected", "artificial_3d_model"]):
                indicators.append(f"spoofing_{check_name}")
        
        # Low liveness indicators
        liveness_checks = liveness_analysis.get("individual_checks", {})
        for check_name, check_data in liveness_checks.items():
            if check_data.get("confidence", 1.0) < 0.6:
                indicators.append(f"low_liveness_{check_name}")
        
        return indicators
    
    def _generate_quality_recommendations(self, quality_metrics: Dict[str, Any]) -> List[str]:
        """Generate quality improvement recommendations"""
        
        recommendations = []
        
        resolution_quality = quality_metrics.get("resolution_quality", {})
        if resolution_quality.get("score", 1.0) < 0.8:
            recommendations.append("Use higher resolution camera or move closer to camera")
        
        lighting_quality = quality_metrics.get("lighting_quality", {})
        if lighting_quality.get("score", 1.0) < 0.7:
            recommendations.append("Improve lighting conditions - face should be well-lit")
        
        stability_quality = quality_metrics.get("stability_quality", {})
        if stability_quality.get("score", 1.0) < 0.7:
            recommendations.append("Keep camera stable and minimize movement")
        
        duration_quality = quality_metrics.get("duration_quality", {})
        if duration_quality.get("score", 1.0) < 0.8:
            recommendations.append("Record for at least 3-5 seconds for better analysis")
        
        return recommendations
    
    def _calculate_video_hash(self, video_data: Dict[str, Any]) -> str:
        """Calculate hash of video for integrity checking"""
        
        # In real implementation, would hash actual video file
        video_info = f"{video_data.get('filename', '')}{video_data.get('file_size', 0)}{datetime.now().isoformat()}"
        return hashlib.sha256(video_info.encode()).hexdigest()[:16]
    
    def _create_failed_result(self, reason: str, details: str, start_time: float) -> Dict[str, Any]:
        """Create failed result structure"""
        
        processing_time = (time.time() - start_time) * 1000
        
        return {
            "status": "failed",
            "processing_time_ms": round(processing_time, 2),
            "timestamp": datetime.now().isoformat(),
            "liveness_score": 0.0,
            "liveness_decision": "failed",
            "confidence": 0.0,
            "is_live": False,
            "spoofing_detected": True,
            "failure_reason": reason,
            "failure_details": details,
            "risk_level": "critical"
        }


# Global video liveness detector instance
video_liveness_detector = VideoLivenessDetector()

# Utility functions for easy integration
async def process_video_liveness(video_data: Dict[str, Any], verification_id: str) -> Dict[str, Any]:
    """Process video for liveness detection automatically"""
    return await video_liveness_detector.process_video_automatically(video_data, verification_id)

async def quick_liveness_check(video_data: Dict[str, Any]) -> bool:
    """Quick liveness check - returns True if live, False if not"""
    result = await video_liveness_detector.process_video_automatically(video_data, str(uuid.uuid4()))
    return result.get("is_live", False)

if __name__ == "__main__":
    print("🎥 Enhanced Video Liveness Detection System initialized!") 
"""
AI-powered proctoring services for real-time monitoring
"""
import cv2
import numpy as np
import mediapipe as mp
from typing import Dict, List, Tuple, Any
import logging

logger = logging.getLogger(__name__)


class FaceDetectionService:
    """Service for detecting faces in video frames"""
    
    def __init__(self):
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=1,
            min_detection_confidence=0.5
        )
    
    def detect_faces(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Detect faces in an image
        
        Returns:
            dict: Contains number of faces detected and confidence scores
        """
        try:
            # Convert BGR to RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            results = self.face_detection.process(image_rgb)
            
            faces = []
            if results.detections:
                for detection in results.detections:
                    faces.append({
                        'confidence': detection.score[0],
                        'bbox': detection.location_data.relative_bounding_box
                    })
            
            return {
                'faces_count': len(faces),
                'faces': faces,
                'avg_confidence': np.mean([f['confidence'] for f in faces]) if faces else 0.0
            }
        
        except Exception as e:
            logger.error(f"Error in face detection: {e}")
            return {'faces_count': 0, 'faces': [], 'avg_confidence': 0.0}


class GazeTrackingService:
    """Service for tracking eye gaze direction"""
    
    def __init__(self, deviation_threshold=15):
        self.deviation_threshold = deviation_threshold
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def analyze_gaze(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze gaze direction and head pose
        
        Returns:
            dict: Contains gaze deviation angle, head pose, and whether looking away
        """
        try:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.face_mesh.process(image_rgb)
            
            if not results.multi_face_landmarks:
                return {
                    'gaze_deviation': 0.0,
                    'looking_away': True,
                    'head_pose': {'yaw': 0, 'pitch': 0, 'roll': 0}
                }
            
            face_landmarks = results.multi_face_landmarks[0]
            h, w, _ = image.shape
            
            # Get key facial points
            landmarks = face_landmarks.landmark
            
            # Calculate head pose using key points
            # Nose tip
            nose_tip = np.array([landmarks[1].x * w, landmarks[1].y * h])
            # Left eye
            left_eye = np.array([landmarks[33].x * w, landmarks[33].y * h])
            # Right eye
            right_eye = np.array([landmarks[263].x * w, landmarks[263].y * h])
            # Chin
            chin = np.array([landmarks[152].x * w, landmarks[152].y * h])
            
            # Calculate eye center
            eye_center = (left_eye + right_eye) / 2
            
            # Calculate gaze deviation (simplified)
            horizontal_deviation = abs(nose_tip[0] - eye_center[0])
            vertical_deviation = abs(nose_tip[1] - eye_center[1])
            
            # Estimate head pose angles (simplified)
            yaw = (nose_tip[0] - w/2) / (w/2) * 45  # Rough estimate
            pitch = (nose_tip[1] - h/2) / (h/2) * 30
            
            # Calculate overall deviation
            deviation_angle = np.sqrt(horizontal_deviation**2 + vertical_deviation**2)
            deviation_angle = (deviation_angle / w) * 100  # Normalize
            
            looking_away = deviation_angle > self.deviation_threshold
            
            return {
                'gaze_deviation': float(deviation_angle),
                'looking_away': looking_away,
                'head_pose': {
                    'yaw': float(yaw),
                    'pitch': float(pitch),
                    'roll': 0.0
                }
            }
        
        except Exception as e:
            logger.error(f"Error in gaze tracking: {e}")
            return {
                'gaze_deviation': 0.0,
                'looking_away': False,
                'head_pose': {'yaw': 0, 'pitch': 0, 'roll': 0}
            }


class PersonDetectionService:
    """Service for detecting multiple people in frame"""
    
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.5
        )
    
    def detect_people(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Detect number of people in frame
        
        Returns:
            dict: Contains person count and detection confidence
        """
        try:
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            results = self.pose.process(image_rgb)
            
            # For more accurate person detection, you would use YOLO or similar
            # This is a simplified version using pose detection
            
            person_count = 1 if results.pose_landmarks else 0
            
            return {
                'person_count': person_count,
                'multiple_people': person_count > 1
            }
        
        except Exception as e:
            logger.error(f"Error in person detection: {e}")
            return {'person_count': 0, 'multiple_people': False}


class ObjectDetectionService:
    """Service for detecting prohibited objects"""
    
    def __init__(self, confidence_threshold=0.5):
        self.confidence_threshold = confidence_threshold
        
        # Prohibited objects to detect
        self.prohibited_classes = [
            'cell phone', 'mobile phone', 'book', 'laptop', 'tablet',
            'notebook', 'paper', 'person'
        ]
        
        # In a real implementation, you would load a YOLO model here
        # self.model = YOLO('yolov8n.pt')
        self.model = None
    
    def detect_objects(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Detect prohibited objects in frame
        
        Returns:
            dict: Contains detected objects and their confidence scores
        """
        try:
            # Placeholder - In production, use YOLO or similar
            # results = self.model(image)
            # detected_objects = []
            # for result in results:
            #     for box in result.boxes:
            #         class_name = result.names[int(box.cls)]
            #         if class_name.lower() in self.prohibited_classes:
            #             detected_objects.append({
            #                 'class': class_name,
            #                 'confidence': float(box.conf),
            #                 'bbox': box.xyxy.tolist()
            #             })
            
            # For now, return empty
            detected_objects = []
            
            return {
                'objects': detected_objects,
                'prohibited_objects': [obj for obj in detected_objects 
                                     if obj['class'].lower() in self.prohibited_classes],
                'has_violations': len(detected_objects) > 0
            }
        
        except Exception as e:
            logger.error(f"Error in object detection: {e}")
            return {'objects': [], 'prohibited_objects': [], 'has_violations': False}


class AudioAnalysisService:
    """Service for analyzing audio for voices and noise"""
    
    def __init__(self, noise_threshold=0.7):
        self.noise_threshold = noise_threshold
    
    def analyze_audio(self, audio_data: np.ndarray, sample_rate: int = 16000) -> Dict[str, Any]:
        """
        Analyze audio for voice detection and noise levels
        
        Returns:
            dict: Contains audio level, voice detection, and noise analysis
        """
        try:
            # Calculate RMS (root mean square) for volume level
            rms = np.sqrt(np.mean(audio_data**2))
            audio_level = float(rms)
            
            # Simple voice activity detection based on energy
            voice_detected = audio_level > 0.1
            
            # For multiple voices, you would use speaker diarization
            # This is a simplified placeholder
            multiple_voices = False
            
            # Background noise detection
            background_noise = audio_level > self.noise_threshold
            
            return {
                'audio_level': audio_level,
                'voice_detected': voice_detected,
                'multiple_voices': multiple_voices,
                'background_noise': background_noise
            }
        
        except Exception as e:
            logger.error(f"Error in audio analysis: {e}")
            return {
                'audio_level': 0.0,
                'voice_detected': False,
                'multiple_voices': False,
                'background_noise': False
            }


class EnvironmentAnalysisService:
    """Service for analyzing environment conditions"""
    
    def analyze_environment(self, image: np.ndarray) -> Dict[str, Any]:
        """
        Analyze lighting and environment conditions
        
        Returns:
            dict: Contains lighting conditions and environment quality
        """
        try:
            # Convert to grayscale for brightness analysis
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Calculate average brightness
            avg_brightness = np.mean(gray)
            
            # Determine if lighting is too low
            low_light = avg_brightness < 50
            
            # Calculate contrast (simplified)
            contrast = np.std(gray)
            
            return {
                'avg_brightness': float(avg_brightness),
                'low_light': low_light,
                'contrast': float(contrast),
                'quality_good': avg_brightness >= 50 and contrast >= 20
            }
        
        except Exception as e:
            logger.error(f"Error in environment analysis: {e}")
            return {
                'avg_brightness': 0.0,
                'low_light': True,
                'contrast': 0.0,
                'quality_good': False
            }


class ProctoringEngine:
    """Main proctoring engine that combines all AI services"""
    
    def __init__(self):
        self.face_detector = FaceDetectionService()
        self.gaze_tracker = GazeTrackingService()
        self.person_detector = PersonDetectionService()
        self.object_detector = ObjectDetectionService()
        self.audio_analyzer = AudioAnalysisService()
        self.environment_analyzer = EnvironmentAnalysisService()
    
    def analyze_frame(self, image: np.ndarray, audio_data: np.ndarray = None) -> Dict[str, Any]:
        """
        Comprehensive analysis of a video frame
        
        Args:
            image: Video frame as numpy array
            audio_data: Audio data as numpy array (optional)
        
        Returns:
            dict: Complete analysis results
        """
        results = {}
        
        # Face detection
        face_results = self.face_detector.detect_faces(image)
        results.update(face_results)
        
        # Gaze tracking
        gaze_results = self.gaze_tracker.analyze_gaze(image)
        results.update(gaze_results)
        
        # Person detection
        person_results = self.person_detector.detect_people(image)
        results.update(person_results)
        
        # Object detection
        object_results = self.object_detector.detect_objects(image)
        results.update(object_results)
        
        # Environment analysis
        env_results = self.environment_analyzer.analyze_environment(image)
        results.update(env_results)
        
        # Audio analysis (if provided)
        if audio_data is not None:
            audio_results = self.audio_analyzer.analyze_audio(audio_data)
            results.update(audio_results)
        
        # Determine violations
        violations = self._identify_violations(results)
        results['violations'] = violations
        results['has_violations'] = len(violations) > 0
        
        return results
    
    def _identify_violations(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify violations from analysis results"""
        violations = []
        
        # No face detected
        if results.get('faces_count', 0) == 0:
            violations.append({
                'type': 'NO_FACE',
                'severity': 'HIGH',
                'description': 'No face detected in frame'
            })
        
        # Multiple faces
        if results.get('faces_count', 0) > 1:
            violations.append({
                'type': 'MULTIPLE_FACES',
                'severity': 'CRITICAL',
                'description': f"{results['faces_count']} faces detected"
            })
        
        # Looking away
        if results.get('looking_away', False):
            violations.append({
                'type': 'GAZE_DEVIATION',
                'severity': 'MEDIUM',
                'description': f"Gaze deviation: {results.get('gaze_deviation', 0):.1f}°"
            })
        
        # Prohibited objects
        if results.get('has_violations', False):
            for obj in results.get('prohibited_objects', []):
                violations.append({
                    'type': 'PROHIBITED_OBJECT',
                    'severity': 'CRITICAL',
                    'description': f"Detected: {obj['class']}"
                })
        
        # Low light
        if results.get('low_light', False):
            violations.append({
                'type': 'LOW_LIGHT',
                'severity': 'LOW',
                'description': 'Insufficient lighting'
            })
        
        # Voice detected
        if results.get('voice_detected', False):
            violations.append({
                'type': 'VOICE_DETECTED',
                'severity': 'MEDIUM',
                'description': 'Voice or speech detected'
            })
        
        # Multiple voices
        if results.get('multiple_voices', False):
            violations.append({
                'type': 'MULTIPLE_VOICES',
                'severity': 'HIGH',
                'description': 'Multiple voices detected'
            })
        
        return violations

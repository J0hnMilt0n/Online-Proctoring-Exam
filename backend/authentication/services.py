import face_recognition
import cv2
import numpy as np
from PIL import Image
import io
import pickle


class FaceVerificationService:
    """Service for face verification using face_recognition library"""
    
    def __init__(self, tolerance=0.6):
        self.tolerance = tolerance
    
    def verify_face(self, face_image, user):
        """
        Verify face against stored face encoding
        
        Args:
            face_image: Uploaded image file
            user: User object
            
        Returns:
            dict: Verification result with status and confidence
        """
        try:
            # Load the uploaded image
            image = Image.open(face_image)
            image_array = np.array(image)
            
            # Convert to RGB if needed
            if len(image_array.shape) == 2:
                image_array = cv2.cvtColor(image_array, cv2.COLOR_GRAY2RGB)
            elif image_array.shape[2] == 4:
                image_array = cv2.cvtColor(image_array, cv2.COLOR_RGBA2RGB)
            
            # Detect faces in the image
            face_locations = face_recognition.face_locations(image_array)
            
            if len(face_locations) == 0:
                return {
                    'verified': False,
                    'reason': 'No face detected in the image'
                }
            
            if len(face_locations) > 1:
                return {
                    'verified': False,
                    'reason': 'Multiple faces detected. Please ensure only one person is in the frame.'
                }
            
            # Get face encoding
            face_encodings = face_recognition.face_encodings(image_array, face_locations)
            new_encoding = face_encodings[0]
            
            # If this is the first time, save the encoding
            if not user.face_encoding:
                return {
                    'verified': True,
                    'encoding': pickle.dumps(new_encoding),
                    'confidence': 1.0,
                    'metadata': {
                        'face_location': face_locations[0],
                        'first_enrollment': True
                    }
                }
            
            # Compare with stored encoding
            stored_encoding = pickle.loads(user.face_encoding)
            face_distance = face_recognition.face_distance([stored_encoding], new_encoding)[0]
            confidence = 1 - face_distance
            
            matches = face_recognition.compare_faces(
                [stored_encoding], 
                new_encoding, 
                tolerance=self.tolerance
            )
            
            if matches[0]:
                return {
                    'verified': True,
                    'encoding': pickle.dumps(new_encoding),
                    'confidence': float(confidence),
                    'metadata': {
                        'face_location': face_locations[0],
                        'face_distance': float(face_distance)
                    }
                }
            else:
                return {
                    'verified': False,
                    'reason': f'Face does not match. Confidence: {confidence:.2%}',
                    'confidence': float(confidence)
                }
                
        except Exception as e:
            return {
                'verified': False,
                'reason': f'Error during face verification: {str(e)}'
            }
    
    def detect_multiple_faces(self, image_array):
        """Detect if multiple faces are present"""
        face_locations = face_recognition.face_locations(image_array)
        return len(face_locations) > 1, len(face_locations)


class IDVerificationService:
    """Service for ID document verification"""
    
    def verify_id_document(self, id_document, user):
        """
        Verify ID document
        
        Args:
            id_document: Uploaded ID document file
            user: User object
            
        Returns:
            dict: Verification result
        """
        try:
            # Load the document
            image = Image.open(id_document)
            image_array = np.array(image)
            
            # Basic validation: check image quality
            height, width = image_array.shape[:2]
            
            if height < 300 or width < 300:
                return {
                    'verified': False,
                    'reason': 'Image resolution too low. Please upload a clearer image.'
                }
            
            # Check if image is too blurry using Laplacian variance
            if len(image_array.shape) == 3:
                gray = cv2.cvtColor(image_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = image_array
            
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            
            if laplacian_var < 100:  # Threshold for blur detection
                return {
                    'verified': False,
                    'reason': 'Image is too blurry. Please upload a clearer image.'
                }
            
            # Try to detect a face in the ID
            face_locations = face_recognition.face_locations(image_array)
            
            if len(face_locations) == 0:
                return {
                    'verified': False,
                    'reason': 'No face detected in ID document. Please ensure the ID is clearly visible.'
                }
            
            # For now, we'll accept the ID if it has a face and meets quality standards
            # In production, you would integrate with OCR and official ID verification APIs
            
            return {
                'verified': True,
                'confidence': 0.85,  # Simulated confidence score
                'metadata': {
                    'image_dimensions': (width, height),
                    'clarity_score': float(laplacian_var),
                    'faces_detected': len(face_locations)
                }
            }
            
        except Exception as e:
            return {
                'verified': False,
                'reason': f'Error during ID verification: {str(e)}'
            }

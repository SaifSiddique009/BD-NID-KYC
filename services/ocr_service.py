from google.cloud import vision
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class OCRService:
    """Handles OCR operations using Google Cloud Vision API"""
    
    def __init__(self):
        """
        Initialize the OCR service with Google Cloud Vision client
        
        The credentials are loaded from the GOOGLE_APPLICATION_CREDENTIALS
        environment variable which points to the JSON key file
        """
        try:
            # Verify credentials file exists
            creds_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
            if not creds_path or not os.path.exists(creds_path):
                raise Exception(f"Credentials file not found at: {creds_path}")
            
            # Initialize Vision API client
            self.client = vision.ImageAnnotatorClient()
            
        except Exception as e:
            raise Exception(f"Failed to initialize OCR service: {str(e)}")
    
    def extract_text(self, image_bytes):
        """
        Extract text from image using Google Cloud Vision API
        
        Args:
            image_bytes: Image bytes to process
            
        Returns:
            str: Extracted text from the image
        """
        try:
            # Create Vision API Image object
            image = vision.Image(content=image_bytes)
            
            # Perform text detection (document_text_detection is best for documents)
            response = self.client.document_text_detection(image=image)
            
            # Check for errors
            if response.error.message:
                raise Exception(f"Vision API error: {response.error.message}")
            
            # Extract full text
            if response.full_text_annotation:
                extracted_text = response.full_text_annotation.text
            else:
                extracted_text = ""
            
            # If no text found, return empty string
            if not extracted_text.strip():
                return ""
            
            return extracted_text
            
        except Exception as e:
            raise Exception(f"Error extracting text from image: {str(e)}")
    
    def get_text_with_confidence(self, image_bytes):
        """
        Extract text with confidence scores (optional method for debugging)
        
        Args:
            image_bytes: Image bytes to process
            
        Returns:
            list: List of dictionaries with text and confidence
        """
        try:
            image = vision.Image(content=image_bytes)
            response = self.client.text_detection(image=image)
            
            if response.error.message:
                raise Exception(f"Vision API error: {response.error.message}")
            
            texts = []
            for text in response.text_annotations:
                texts.append({
                    'text': text.description,
                    'confidence': text.confidence if hasattr(text, 'confidence') else None
                })
            
            return texts
            
        except Exception as e:
            raise Exception(f"Error extracting text with confidence: {str(e)}")
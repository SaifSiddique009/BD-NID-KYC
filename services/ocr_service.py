from google.cloud import vision
import os
import json
import base64
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class OCRService:
    """Handles OCR operations using Google Cloud Vision API"""
    
    def __init__(self):
        """
        Initialize the OCR service with Google Cloud Vision client
        
        The credentials can be loaded either from:
        1. GCP_CREDENTIALS_BASE64 environment variable (Render deployment) - PRIORITY
        2. GOOGLE_APPLICATION_CREDENTIALS file (local development) - FALLBACK
        """
        try:
            # Check if we have base64 credentials (deployment) - CHECK THIS FIRST
            base64_creds = os.getenv('GCP_CREDENTIALS_BASE64')
            
            if base64_creds and base64_creds.strip():
                # Deployment mode: decode base64 credentials
                try:
                    credentials_json = base64.b64decode(base64_creds).decode('utf-8')
                    credentials_dict = json.loads(credentials_json)
                    
                    # Create credentials from dictionary
                    from google.oauth2 import service_account
                    credentials = service_account.Credentials.from_service_account_info(credentials_dict)
                    
                    # Initialize Vision API client with credentials
                    self.client = vision.ImageAnnotatorClient(credentials=credentials)
                    print("✅ OCR Service initialized with base64 credentials")
                except Exception as e:
                    raise Exception(f"Failed to decode base64 credentials: {str(e)}")
            else:
                # Local development mode: use credentials file
                creds_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
                if not creds_path or not os.path.exists(creds_path):
                    raise Exception(f"Neither GCP_CREDENTIALS_BASE64 nor valid GOOGLE_APPLICATION_CREDENTIALS found. Please set one of these environment variables.")
                
                # Initialize Vision API client (uses GOOGLE_APPLICATION_CREDENTIALS automatically)
                self.client = vision.ImageAnnotatorClient()
                print("✅ OCR Service initialized with credentials file")
            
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
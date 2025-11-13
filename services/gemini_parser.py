import google.generativeai as genai
import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class GeminiParser:
    """Handles text parsing using Google Gemini API"""
    
    def __init__(self):
        """
        Initialize Gemini API with API key from environment
        """
        try:
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                raise Exception("GEMINI_API_KEY not found in environment variables")
            
            # Configure Gemini API
            genai.configure(api_key=api_key)
            
            # Use Gemini 1.5 Flash (free tier, fast, efficient)
            self.model = genai.GenerativeModel('gemini-2.5-flash-preview-05-20')
            
        except Exception as e:
            raise Exception(f"Failed to initialize Gemini parser: {str(e)}")
    
    def parse_nid_text(self, ocr_text):
        """
        Parse unstructured OCR text into structured JSON format
        
        Args:
            ocr_text: Raw text extracted from NID image by OCR
            
        Returns:
            dict: Structured NID data
        """
        try:
            # Create detailed prompt for Gemini
            prompt = f"""
    You are an expert data extraction AI for Bangladesh National ID cards.
    Your task is to analyze the following unstructured text and convert it into a clean, structured JSON object.

    Follow these rules precisely:
    1.  The JSON keys must be exactly: "nid_number", "name_en", "name_bn", "father_name_bn", "mother_name_bn", "date_of_birth", "blood_group", "issue_date", "address_bn".
    2.  Dates ("date_of_birth", "issue_date") must be in DD-MM-YYYY format. Convert them if necessary. For example, "25 May 1990" should become "25-05-1990".
    3.  The NID number is often 10 or 13 digits on the card, but should be converted to a 17-digit number by prefixing the 4-digit birth year if it's 13 digits long. If it's 10 digits, it's a Smart NID, do not change it. If the text says "NID No", use the number that follows.
    4.  "blood_group" should be one of the standard 8 values (e.g., "A+", "O-").
    5.  "address_bn" should be a single string, combining village, post office, thana, and district. Use spaces or commas as separators.
    6.  If a field is not found in the text, its value should be an empty string "".
    7.  The final output must be ONLY the JSON object, with no extra text, explanations, or markdown formatting like ```json.

    Here is the raw text to process:
    ---
    {ocr_text}
    ---
"""
            
            # Generate response from Gemini
            response = self.model.generate_content(prompt)
            
            # Extract text from response
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            # Parse JSON
            parsed_data = json.loads(response_text)
            
            # Validate and clean the data
            cleaned_data = self._validate_and_clean(parsed_data)
            
            return cleaned_data
            
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse Gemini response as JSON: {str(e)}\nResponse: {response_text}")
        except Exception as e:
            raise Exception(f"Error parsing NID text with Gemini: {str(e)}")
    
    def _validate_and_clean(self, data):
        """
        Validate and clean the parsed data
        
        Args:
            data: Parsed JSON data from Gemini
            
        Returns:
            dict: Cleaned and validated data
        """
        # Define expected fields with defaults
        expected_fields = {
            'nid_number': '',
            'name_en': '',
            'name_bn': '',
            'father_name_bn': '',
            'mother_name_bn': '',
            'date_of_birth': '',
            'blood_group': '',
            'issue_date': '',
            'address_bn': ''
        }
        
        # Create cleaned data with all expected fields
        cleaned = {}
        for field, default in expected_fields.items():
            value = data.get(field, default)
            # Convert None to empty string
            cleaned[field] = str(value).strip() if value else ''
        
        # Validate blood group
        valid_blood_groups = ['A+', 'B+', 'O+', 'AB+', 'A-', 'B-', 'O-', 'AB-', '']
        if cleaned['blood_group'] not in valid_blood_groups:
            cleaned['blood_group'] = ''
        
        # Clean NID number (remove spaces and dashes)
        if cleaned['nid_number']:
            cleaned['nid_number'] = ''.join(filter(str.isdigit, cleaned['nid_number']))
        
        return cleaned
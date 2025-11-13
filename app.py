import streamlit as st
from services.image_processor import ImageProcessor
from services.ocr_service import OCRService
from services.gemini_parser import GeminiParser
from services.database import DatabaseService
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Bangladesh NID KYC System",
    page_icon="🆔",
    layout="wide"
)

# Initialize services (with caching to avoid re-initialization)
@st.cache_resource
def initialize_services():
    """Initialize all services once and cache them"""
    try:
        image_processor = ImageProcessor()
        ocr_service = OCRService()
        gemini_parser = GeminiParser()
        database_service = DatabaseService()
        return image_processor, ocr_service, gemini_parser, database_service
    except Exception as e:
        st.error(f"Failed to initialize services: {str(e)}")
        st.stop()

# Initialize services
image_processor, ocr_service, gemini_parser, database_service = initialize_services()

# Title and description
st.title("🆔 Bangladesh NID KYC System")
st.markdown("Upload front and back images of Bangladesh National ID card to extract and save information.")

# Create two columns for image upload
col1, col2 = st.columns(2)

with col1:
    st.subheader("📄 NID Front Image")
    front_image = st.file_uploader(
        "Upload front side of NID",
        type=['jpg', 'jpeg', 'png'],
        key="front"
    )

with col2:
    st.subheader("📄 NID Back Image")
    back_image = st.file_uploader(
        "Upload back side of NID",
        type=['jpg', 'jpeg', 'png'],
        key="back"
    )

# Extract button (disabled until both images uploaded)
st.markdown("---")
extract_button_disabled = not (front_image and back_image)

if st.button("🔍 Extract Information", disabled=extract_button_disabled, type="primary", use_container_width=True):
    try:
        # Create placeholder for progress messages
        progress_placeholder = st.empty()
        
        # Step 1: Validate images
        with progress_placeholder.container():
            with st.spinner("Processing images..."):
                front_bytes = front_image.read()
                back_bytes = back_image.read()
                
                # Validate front image
                is_valid, error = image_processor.validate_image(front_bytes)
                if not is_valid:
                    progress_placeholder.empty()
                    st.error(f"Front image validation failed: {error}")
                    st.stop()
                
                # Validate back image
                is_valid, error = image_processor.validate_image(back_bytes)
                if not is_valid:
                    progress_placeholder.empty()
                    st.error(f"Back image validation failed: {error}")
                    st.stop()
        
        # Step 2: Combine images
        with progress_placeholder.container():
            with st.spinner("Processing images..."):
                combined_image = image_processor.combine_images(front_bytes, back_bytes)
        
        # Step 3: Extract text with OCR
        with progress_placeholder.container():
            with st.spinner("Processing images..."):
                ocr_text = ocr_service.extract_text(combined_image)
                
                if not ocr_text.strip():
                    progress_placeholder.empty()
                    st.error("No text could be extracted from the images. Please ensure images are clear and readable.")
                    st.stop()
        
        # Step 4: Parse text with Gemini
        with progress_placeholder.container():
            with st.spinner("Processing images..."):
                nid_data = gemini_parser.parse_nid_text(ocr_text)
        
        # Clear progress messages
        progress_placeholder.empty()
        
        # Store data in session state for form
        st.session_state['nid_data'] = nid_data
        st.session_state['extracted'] = True
        
        st.success("✅ Information extracted successfully!")
        st.rerun()
            
    except Exception as e:
        progress_placeholder.empty()
        st.error(f"Error during extraction: {str(e)}")
        st.session_state['extracted'] = False

# Show form if data has been extracted
if st.session_state.get('extracted', False) and 'nid_data' in st.session_state:
    st.markdown("---")
    st.subheader("📝 Extracted Information")
    st.markdown("Review and edit the information below, then click **Save to Database**.")
    
    # Get data from session state
    nid_data = st.session_state['nid_data']
    
    # Create form for editing
    with st.form("nid_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            nid_number = st.text_input("NID Number (17 digits) *", value=nid_data.get('nid_number', ''), max_chars=17)
            name_en = st.text_input("Name (English)", value=nid_data.get('name_en', ''))
            name_bn = st.text_input("Name (Bengali)", value=nid_data.get('name_bn', ''))
            father_name_bn = st.text_input("Father's Name (Bengali)", value=nid_data.get('father_name_bn', ''))
            mother_name_bn = st.text_input("Mother's Name (Bengali)", value=nid_data.get('mother_name_bn', ''))
        
        with col2:
            date_of_birth = st.text_input("Date of Birth (DD-MM-YYYY)", value=nid_data.get('date_of_birth', ''))
            blood_group = st.selectbox(
                "Blood Group (Optional)",
                options=['', 'A+', 'B+', 'O+', 'AB+', 'A-', 'B-', 'O-', 'AB-'],
                index=0 if not nid_data.get('blood_group') else ['', 'A+', 'B+', 'O+', 'AB+', 'A-', 'B-', 'O-', 'AB-'].index(nid_data.get('blood_group', '')) if nid_data.get('blood_group') in ['', 'A+', 'B+', 'O+', 'AB+', 'A-', 'B-', 'O-', 'AB-'] else 0
            )
            issue_date = st.text_input("Issue Date (DD-MM-YYYY)", value=nid_data.get('issue_date', ''))
            address_bn = st.text_area("Address (Bengali)", value=nid_data.get('address_bn', ''), height=150)
        
        # Submit button
        submitted = st.form_submit_button("💾 Save to Database", type="primary", use_container_width=True)
        
        if submitted:
            # Validate required fields
            if not nid_number or len(nid_number) < 10:
                st.error("NID Number is required and must be at least 10 digits!")
            else:
                try:
                    # Prepare data for saving
                    save_data = {
                        'nid_number': nid_number,
                        'name_en': name_en,
                        'name_bn': name_bn,
                        'father_name_bn': father_name_bn,
                        'mother_name_bn': mother_name_bn,
                        'date_of_birth': date_of_birth,
                        'blood_group': blood_group if blood_group else '',
                        'issue_date': issue_date,
                        'address_bn': address_bn
                    }
                    
                    # Save to database
                    with st.spinner("Saving to database..."):
                        result = database_service.save_nid_record(save_data)
                    
                    st.success(f"✅ NID record saved successfully! ID: {result.get('id')}")
                    
                    # Clear session state
                    st.session_state['extracted'] = False
                    st.session_state.pop('nid_data', None)
                    
                    # Show success message
                    # st.balloons()
                    st.info("Upload new images to process another NID card.")
                    
                except Exception as e:
                    if "already exists" in str(e):
                        st.error(f"❌ This NID number already exists in the database!")
                    else:
                        st.error(f"Error saving to database: {str(e)}")

# Sidebar with information
with st.sidebar:
    st.header("ℹ️ About")
    st.markdown("""
    This system extracts information from Bangladesh National ID cards using:
    - **Google Cloud Vision API** for OCR
    - **Google Gemini AI** for text parsing
    - **Supabase** for data storage
    
    ### How to use:
    1. Upload front and back images of NID
    2. Click "Extract Information"
    3. Review and edit the extracted data
    4. Click "Save to Database"
    
    ### Features:
    - ✅ Automatic text extraction
    - ✅ AI-powered data parsing
    - ✅ Duplicate NID detection
    - ✅ Editable fields
    - ✅ Secure cloud storage
    
    ### Powered by:
    - 🔹 Streamlit    
    - 🔹 Google Cloud Vision
    - 🔹 Google Gemini AI          
    - 🔹 Supabase           
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: gray;'>Bangladesh NID KYC System v1.0 | Built by Saif Siddique</div>",
    unsafe_allow_html=True
)
from PIL import Image
import io

class ImageProcessor:
    """Handles image processing operations for NID cards"""
    
    def __init__(self, max_height=1600):
        """
        Initialize the image processor
        
        Args:
            max_height: Maximum height for the combined image (in pixels)
        """
        self.max_height = max_height
    
    def combine_images(self, front_image_bytes, back_image_bytes):
        """
        Combine front and back NID images vertically (top and bottom)
        
        Args:
            front_image_bytes: Bytes of the front image
            back_image_bytes: Bytes of the back image
            
        Returns:
            Bytes of the combined image (JPEG format)
        """
        try:
            # Open images from bytes
            front_img = Image.open(io.BytesIO(front_image_bytes))
            back_img = Image.open(io.BytesIO(back_image_bytes))
            
            # Convert to RGB if necessary (handles PNG transparency)
            if front_img.mode != 'RGB':
                front_img = front_img.convert('RGB')
            if back_img.mode != 'RGB':
                back_img = back_img.convert('RGB')
            
            # Resize images to same width while maintaining aspect ratio
            target_width = min(front_img.width, back_img.width, 800)
            
            # Calculate new heights based on aspect ratios
            front_aspect = front_img.height / front_img.width
            back_aspect = back_img.height / back_img.width
            
            front_new_height = int(target_width * front_aspect)
            back_new_height = int(target_width * back_aspect)
            
            # Resize images
            front_resized = front_img.resize((target_width, front_new_height), Image.Resampling.LANCZOS)
            back_resized = back_img.resize((target_width, back_new_height), Image.Resampling.LANCZOS)
            
            # Create a new image with combined height
            total_height = front_new_height + back_new_height
            combined_img = Image.new('RGB', (target_width, total_height), 'white')
            
            # Paste images vertically (front on top, back on bottom)
            combined_img.paste(front_resized, (0, 0))
            combined_img.paste(back_resized, (0, front_new_height))
            
            # Save to bytes with optimization
            output_buffer = io.BytesIO()
            combined_img.save(output_buffer, format='JPEG', quality=85, optimize=True)
            output_bytes = output_buffer.getvalue()
            
            return output_bytes
            
        except Exception as e:
            raise Exception(f"Error combining images: {str(e)}")
    
    def validate_image(self, image_bytes, max_size_mb=5):
        """
        Validate image file
        
        Args:
            image_bytes: Image bytes to validate
            max_size_mb: Maximum allowed size in MB
            
        Returns:
            tuple: (is_valid, error_message)
        """
        try:
            # Check file size
            size_mb = len(image_bytes) / (1024 * 1024)
            if size_mb > max_size_mb:
                return False, f"Image size ({size_mb:.2f} MB) exceeds maximum allowed size ({max_size_mb} MB)"
            
            # Try to open the image
            img = Image.open(io.BytesIO(image_bytes))
            
            # Check if it's a valid image format
            if img.format not in ['JPEG', 'JPG', 'PNG']:
                return False, f"Invalid image format: {img.format}. Please use JPEG or PNG"
            
            # Check minimum dimensions
            if img.width < 200 or img.height < 200:
                return False, "Image dimensions too small. Minimum 200x200 pixels required"
            
            return True, None
            
        except Exception as e:
            return False, f"Invalid image file: {str(e)}"
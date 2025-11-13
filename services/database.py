from supabase import create_client, Client
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

class DatabaseService:
    """Handles database operations with Supabase"""
    
    def __init__(self):
        """
        Initialize Supabase client with credentials from environment
        """
        try:
            supabase_url = os.getenv('SUPABASE_URL')
            supabase_key = os.getenv('SUPABASE_KEY')
            
            if not supabase_url or not supabase_key:
                raise Exception("SUPABASE_URL or SUPABASE_KEY not found in environment variables")
            
            # Create Supabase client
            self.client: Client = create_client(supabase_url, supabase_key)
            
        except Exception as e:
            raise Exception(f"Failed to initialize database service: {str(e)}")
    
    def check_nid_exists(self, nid_number):
        """
        Check if an NID number already exists in the database
        
        Args:
            nid_number: NID number to check
            
        Returns:
            bool: True if NID exists, False otherwise
        """
        try:
            # Query database for matching NID number
            response = self.client.table('nid_records').select('nid_number').eq('nid_number', nid_number).execute()
            
            # Check if any records found
            return len(response.data) > 0
            
        except Exception as e:
            raise Exception(f"Error checking NID existence: {str(e)}")
    
    def get_next_id(self):
        """
        Get the next available ID by finding gaps in the sequence
        
        Returns:
            int: Next available ID
        """
        try:
            # Get all existing IDs, sorted
            response = self.client.table('nid_records').select('id').order('id').execute()
            
            if not response.data:
                return 1
            
            existing_ids = [record['id'] for record in response.data]
            
            # Find the first gap in the sequence
            expected_id = 1
            for existing_id in existing_ids:
                if existing_id != expected_id:
                    return expected_id
                expected_id += 1
            
            # No gaps found, return next sequential ID
            return existing_ids[-1] + 1
            
        except Exception as e:
            # If error occurs, let database handle auto-increment
            return None
    
    def save_nid_record(self, nid_data):
        """
        Save NID record to database
        
        Args:
            nid_data: Dictionary containing NID information
            
        Returns:
            dict: Response from database with inserted record
        """
        try:
            # Check if NID already exists
            if self.check_nid_exists(nid_data.get('nid_number', '')):
                raise Exception(f"NID number {nid_data.get('nid_number')} already exists in database")
            
            # Get next available ID
            next_id = self.get_next_id()
            
            # Prepare data for insertion
            record = {
                'nid_number': nid_data.get('nid_number', ''),
                'name_en': nid_data.get('name_en', ''),
                'name_bn': nid_data.get('name_bn', ''),
                'father_name_bn': nid_data.get('father_name_bn', ''),
                'mother_name_bn': nid_data.get('mother_name_bn', ''),
                'date_of_birth': nid_data.get('date_of_birth', ''),
                'blood_group': nid_data.get('blood_group', ''),
                'issue_date': nid_data.get('issue_date', ''),
                'address_bn': nid_data.get('address_bn', ''),
                'updated_at': datetime.utcnow().isoformat()
            }
            
            # Add ID if we found a gap
            if next_id:
                record['id'] = next_id
            
            # Insert into database
            response = self.client.table('nid_records').insert(record).execute()
            
            return response.data[0] if response.data else None
            
        except Exception as e:
            raise Exception(f"Error saving NID record: {str(e)}")
    
    def get_nid_record(self, nid_number):
        """
        Retrieve NID record by NID number
        
        Args:
            nid_number: NID number to retrieve
            
        Returns:
            dict: NID record or None if not found
        """
        try:
            response = self.client.table('nid_records').select('*').eq('nid_number', nid_number).execute()
            
            return response.data[0] if response.data else None
            
        except Exception as e:
            raise Exception(f"Error retrieving NID record: {str(e)}")
    
    def get_all_records(self, limit=100):
        """
        Get all NID records (with limit)
        
        Args:
            limit: Maximum number of records to return
            
        Returns:
            list: List of NID records
        """
        try:
            response = self.client.table('nid_records').select('*').limit(limit).order('created_at', desc=True).execute()
            
            return response.data
            
        except Exception as e:
            raise Exception(f"Error retrieving records: {str(e)}")
    
    def update_nid_record(self, nid_number, updated_data):
        """
        Update existing NID record
        
        Args:
            nid_number: NID number to update
            updated_data: Dictionary with fields to update
            
        Returns:
            dict: Updated record
        """
        try:
            # Add updated_at timestamp
            updated_data['updated_at'] = datetime.utcnow().isoformat()
            
            # Update in database
            response = self.client.table('nid_records').update(updated_data).eq('nid_number', nid_number).execute()
            
            return response.data[0] if response.data else None
            
        except Exception as e:
            raise Exception(f"Error updating NID record: {str(e)}")
    
    def delete_nid_record(self, nid_number):
        """
        Delete NID record
        
        Args:
            nid_number: NID number to delete
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            response = self.client.table('nid_records').delete().eq('nid_number', nid_number).execute()
            
            return True
            
        except Exception as e:
            raise Exception(f"Error deleting NID record: {str(e)}")
    
    def test_connection(self):
        """
        Test database connection
        
        Returns:
            bool: True if connection successful
        """
        try:
            # Try to query the table
            response = self.client.table('nid_records').select('count').limit(1).execute()
            return True
            
        except Exception as e:
            raise Exception(f"Database connection test failed: {str(e)}")
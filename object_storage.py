import os
import json
import uuid
from google.cloud import storage
from google.auth import identity_pool

REPLIT_SIDECAR_ENDPOINT = "http://127.0.0.1:1106"

def get_storage_client():
    """Create a Google Cloud Storage client configured for Replit's object storage."""
    credentials_config = {
        "type": "external_account",
        "audience": "replit",
        "subject_token_type": "access_token",
        "token_url": f"{REPLIT_SIDECAR_ENDPOINT}/token",
        "credential_source": {
            "url": f"{REPLIT_SIDECAR_ENDPOINT}/credential",
            "format": {
                "type": "json",
                "subject_token_field_name": "access_token",
            },
        },
    }
    
    credentials = identity_pool.Credentials.from_info(credentials_config)
    return storage.Client(credentials=credentials, project="")


class ObjectStorageService:
    """Service for interacting with Replit's object storage."""
    
    def __init__(self):
        self.client = get_storage_client()
    
    def get_bucket(self, bucket_name):
        """Get a bucket by name."""
        return self.client.bucket(bucket_name)
    
    def upload_file(self, bucket_name, file_path, data, content_type=None):
        """Upload a file to the specified bucket."""
        bucket = self.get_bucket(bucket_name)
        blob = bucket.blob(file_path)
        
        if content_type:
            blob.content_type = content_type
        
        if isinstance(data, bytes):
            blob.upload_from_string(data)
        else:
            blob.upload_from_string(data.encode('utf-8'))
        
        return blob.name
    
    def download_file(self, bucket_name, file_path):
        """Download a file from the specified bucket."""
        bucket = self.get_bucket(bucket_name)
        blob = bucket.blob(file_path)
        return blob.download_as_bytes()
    
    def list_files(self, bucket_name, prefix=None):
        """List files in a bucket."""
        bucket = self.get_bucket(bucket_name)
        blobs = bucket.list_blobs(prefix=prefix)
        return [blob.name for blob in blobs]
    
    def delete_file(self, bucket_name, file_path):
        """Delete a file from the specified bucket."""
        bucket = self.get_bucket(bucket_name)
        blob = bucket.blob(file_path)
        blob.delete()
    
    def file_exists(self, bucket_name, file_path):
        """Check if a file exists in the bucket."""
        bucket = self.get_bucket(bucket_name)
        blob = bucket.blob(file_path)
        return blob.exists()
    
    def get_signed_url(self, bucket_name, file_path, method="GET", expiration=3600):
        """Generate a signed URL for accessing a file."""
        import requests
        
        request_data = {
            "bucket_name": bucket_name,
            "object_name": file_path,
            "method": method,
            "expires_at": (
                __import__('datetime').datetime.now(__import__('datetime').timezone.utc) + 
                __import__('datetime').timedelta(seconds=expiration)
            ).isoformat()
        }
        
        response = requests.post(
            f"{REPLIT_SIDECAR_ENDPOINT}/object-storage/signed-object-url",
            headers={"Content-Type": "application/json"},
            json=request_data
        )
        
        if not response.ok:
            raise Exception(f"Failed to get signed URL: {response.status_code}")
        
        return response.json().get("signed_url")

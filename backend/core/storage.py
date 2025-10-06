import os
import boto3
from django.conf import settings
from botocore.exceptions import ClientError
import logging

logger = logging.getLogger(__name__)


class StorageService:
    """
    Storage service that uses MinIO for local development and S3 for production.
    """
    
    def __init__(self):
        self.use_local_s3 = os.getenv('USE_LOCAL_S3', 'true').lower() == 'true'
        
        if self.use_local_s3:
            # Configure for MinIO (local S3-compatible storage)
            self.client = boto3.client(
                's3',
                endpoint_url=os.getenv('LOCAL_S3_ENDPOINT', 'http://localhost:9000'),
                aws_access_key_id=os.getenv('LOCAL_S3_ACCESS_KEY', 'minioadmin'),
                aws_secret_access_key=os.getenv('LOCAL_S3_SECRET_KEY', 'minioadmin'),
                region_name='us-east-1'  # MinIO default
            )
            self.bucket_name = 'pdf-processor-local'
        else:
            # Configure for AWS S3
            self.client = boto3.client('s3')
            self.bucket_name = settings.AWS_STORAGE_BUCKET_NAME
        
        # Ensure bucket exists
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        """Create bucket if it doesn't exist"""
        try:
            self.client.head_bucket(Bucket=self.bucket_name)
            logger.info(f"Bucket {self.bucket_name} exists")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                try:
                    if self.use_local_s3:
                        # For MinIO, create bucket without location constraint
                        self.client.create_bucket(Bucket=self.bucket_name)
                    else:
                        # For AWS S3, create with proper location constraint
                        self.client.create_bucket(
                            Bucket=self.bucket_name,
                            CreateBucketConfiguration={
                                'LocationConstraint': os.getenv('AWS_REGION', 'us-west-2')
                            }
                        )
                    logger.info(f"Created bucket: {self.bucket_name}")
                except ClientError as create_error:
                    logger.error(f"Failed to create bucket: {create_error}")
                    raise
            else:
                logger.error(f"Error checking bucket: {e}")
                raise
    
    def upload_file(self, file_obj, key: str) -> str:
        """Upload file to storage and return the key"""
        try:
            self.client.upload_fileobj(file_obj, self.bucket_name, key)
            logger.info(f"Uploaded file to {self.bucket_name}/{key}")
            return key
        except ClientError as e:
            logger.error(f"Failed to upload file: {e}")
            raise
    
    def download_file(self, key: str):
        """Download file from storage"""
        try:
            response = self.client.get_object(Bucket=self.bucket_name, Key=key)
            return response['Body']
        except ClientError as e:
            logger.error(f"Failed to download file {key}: {e}")
            raise
    
    def delete_file(self, key: str):
        """Delete file from storage"""
        try:
            self.client.delete_object(Bucket=self.bucket_name, Key=key)
            logger.info(f"Deleted file: {self.bucket_name}/{key}")
        except ClientError as e:
            logger.error(f"Failed to delete file {key}: {e}")
            raise
    
    def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate presigned URL for file access"""
        try:
            url = self.client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': key},
                ExpiresIn=expires_in
            )
            return url
        except ClientError as e:
            logger.error(f"Failed to generate presigned URL for {key}: {e}")
            raise
    
    def list_files(self, prefix: str = ''):
        """List files with optional prefix"""
        try:
            response = self.client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            return response.get('Contents', [])
        except ClientError as e:
            logger.error(f"Failed to list files: {e}")
            raise
    
    @property
    def bucket(self) -> str:
        """Get the current bucket name"""
        return self.bucket_name


# Global instance
storage_service = StorageService()

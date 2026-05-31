import os
import shutil
from typing import BinaryIO
from backend.app.domain.interfaces.storage import StorageProvider

class S3StorageProvider(StorageProvider):
    def __init__(self, aws_access_key_id: str, aws_secret_access_key: str, region_name: str):
        self.aws_access_key_id = aws_access_key_id
        self.aws_secret_access_key = aws_secret_access_key
        self.region_name = region_name
        
        # Local fallback directory
        self.local_dir = os.path.join("backend", "storage_files", "s3")
        os.makedirs(self.local_dir, exist_ok=True)

    def upload_file(self, bucket_name: str, object_name: str, data: BinaryIO, length: int, content_type: str = "application/octet-stream") -> str:
        bucket_path = os.path.join(self.local_dir, bucket_name)
        os.makedirs(bucket_path, exist_ok=True)
        
        dest_path = os.path.join(bucket_path, object_name)
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        
        with open(dest_path, "wb") as f:
            shutil.copyfileobj(data, f)
            
        print(f"[AWS S3] File '{object_name}' uploaded to bucket '{bucket_name}' (Simulated). Region: {self.region_name}")
        return f"s3://{bucket_name}/{object_name}"

    def download_file(self, bucket_name: str, object_name: str) -> bytes:
        file_path = os.path.join(self.local_dir, bucket_name, object_name)
        if os.path.exists(file_path):
            with open(file_path, "rb") as f:
                return f.read()
        return b""

    def delete_file(self, bucket_name: str, object_name: str) -> bool:
        file_path = os.path.join(self.local_dir, bucket_name, object_name)
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"[AWS S3] File '{object_name}' deleted from bucket '{bucket_name}' (Simulated).")
            return True
        return False

import os
import shutil
from typing import BinaryIO
from backend.app.domain.interfaces.storage import StorageProvider

class MinioStorageProvider(StorageProvider):
    def __init__(self, endpoint: str, access_key: str, secret_key: str, secure: bool):
        self.endpoint = endpoint
        self.access_key = access_key
        self.secret_key = secret_key
        self.secure = secure
        
        # Local fallback directory
        self.local_dir = os.path.join("backend", "storage_files", "minio")
        os.makedirs(self.local_dir, exist_ok=True)

    def upload_file(self, bucket_name: str, object_name: str, data: BinaryIO, length: int, content_type: str = "application/octet-stream") -> str:
        # Create a bucket folder in local fallback
        bucket_path = os.path.join(self.local_dir, bucket_name)
        os.makedirs(bucket_path, exist_ok=True)
        
        dest_path = os.path.join(bucket_path, object_name)
        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
        
        with open(dest_path, "wb") as f:
            shutil.copyfileobj(data, f)
            
        print(f"[MinIO] File '{object_name}' uploaded to bucket '{bucket_name}' (Simulated). Local path: {dest_path}")
        return f"minio://{self.endpoint}/{bucket_name}/{object_name}"

    def download_file(self, bucket_name: str, object_name: str) -> bytes:
        file_path = os.path.join(self.local_dir, bucket_name, object_name)
        if os.path.exists(file_path):
            with open(file_path, "rb") as f:
                return f.read()
        print(f"[MinIO] File '{object_name}' not found in bucket '{bucket_name}' (Simulated download failed).")
        return b""

    def delete_file(self, bucket_name: str, object_name: str) -> bool:
        file_path = os.path.join(self.local_dir, bucket_name, object_name)
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"[MinIO] File '{object_name}' deleted from bucket '{bucket_name}' (Simulated).")
            return True
        return False

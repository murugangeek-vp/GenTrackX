from sqlalchemy.orm import Session
from backend.app.infrastructure.db.settings_service import SettingsService
from backend.app.infrastructure.storage.minio import MinioStorageProvider
from backend.app.infrastructure.storage.s3 import S3StorageProvider
from backend.app.infrastructure.storage.azure import AzureBlobStorageProvider
from backend.app.infrastructure.storage.gcs import GCSStorageProvider
from backend.app.domain.interfaces.storage import StorageProvider

def get_storage_provider(db: Session) -> StorageProvider:
    provider_name = SettingsService.get_setting(db, "STORAGE_PROVIDER").lower()
    
    if provider_name == "s3":
        key = SettingsService.get_setting(db, "AWS_ACCESS_KEY_ID")
        secret = SettingsService.get_setting(db, "AWS_SECRET_ACCESS_KEY")
        region = SettingsService.get_setting(db, "AWS_REGION") or "us-east-1"
        return S3StorageProvider(key, secret, region)
        
    elif provider_name == "azure":
        conn_str = SettingsService.get_setting(db, "AZURE_STORAGE_CONNECTION_STRING")
        return AzureBlobStorageProvider(conn_str)
        
    elif provider_name == "gcs":
        creds = SettingsService.get_setting(db, "GCS_CREDENTIALS_JSON")
        return GCSStorageProvider(creds)
        
    else:  # Default is minio
        endpoint = SettingsService.get_setting(db, "MINIO_ENDPOINT") or "localhost:9000"
        key = SettingsService.get_setting(db, "MINIO_ACCESS_KEY") or "minioadmin"
        secret = SettingsService.get_setting(db, "MINIO_SECRET_KEY") or "minioadmin"
        secure_str = SettingsService.get_setting(db, "MINIO_SECURE") or "false"
        secure = secure_str.lower() in ("true", "1", "yes")
        return MinioStorageProvider(endpoint, key, secret, secure)

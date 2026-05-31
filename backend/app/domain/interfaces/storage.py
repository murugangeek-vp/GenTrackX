from abc import ABC, abstractmethod
from typing import BinaryIO

class StorageProvider(ABC):
    @abstractmethod
    def upload_file(self, bucket_name: str, object_name: str, data: BinaryIO, length: int, content_type: str = "application/octet-stream") -> str:
        """Uploads a file to the storage provider and returns the file URL/path."""
        pass

    @abstractmethod
    def download_file(self, bucket_name: str, object_name: str) -> bytes:
        """Downloads a file's binary content from the storage provider."""
        pass

    @abstractmethod
    def delete_file(self, bucket_name: str, object_name: str) -> bool:
        """Deletes a file from the storage provider."""
        pass

from abc import ABC, abstractmethod
from typing import List, Dict, Any

class VectorStoreProvider(ABC):
    @abstractmethod
    def add_vectors(self, collection_name: str, vectors: List[List[float]], payloads: List[Dict[str, Any]], ids: List[str]) -> bool:
        """Adds a list of embeddings with their corresponding metadata payloads and IDs to the vector store."""
        pass

    @abstractmethod
    def search_similarity(self, collection_name: str, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """Searches the vector store for the closest embeddings and returns their metadata payloads."""
        pass

    @abstractmethod
    def delete_collection(self, collection_name: str) -> bool:
        """Deletes a collection or index from the vector store."""
        pass

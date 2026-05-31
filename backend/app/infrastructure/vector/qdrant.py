from typing import List, Dict, Any
from backend.app.domain.interfaces.vector import VectorStoreProvider
from backend.app.infrastructure.vector.faiss import FaissVectorStoreProvider

class QdrantVectorStoreProvider(VectorStoreProvider):
    def __init__(self, url: str):
        self.url = url
        # Use our local FAISS engine as the database simulation
        self.engine = FaissVectorStoreProvider()

    def add_vectors(self, collection_name: str, vectors: List[List[float]], payloads: List[Dict[str, Any]], ids: List[str]) -> bool:
        print(f"[Qdrant] Connecting to {self.url} (Simulated). Routing to local vector store.")
        return self.engine.add_vectors(collection_name, vectors, payloads, ids)

    def search_similarity(self, collection_name: str, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        print(f"[Qdrant] Search on {self.url} (Simulated).")
        return self.engine.search_similarity(collection_name, query_vector, limit)

    def delete_collection(self, collection_name: str) -> bool:
        print(f"[Qdrant] Delete collection on {self.url} (Simulated).")
        return self.engine.delete_collection(collection_name)

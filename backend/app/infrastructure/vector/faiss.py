import os
import json
import numpy as np
from typing import List, Dict, Any
from backend.app.domain.interfaces.vector import VectorStoreProvider

class FaissVectorStoreProvider(VectorStoreProvider):
    def __init__(self):
        self.local_dir = os.path.join("backend", "storage_files", "faiss")
        os.makedirs(self.local_dir, exist_ok=True)

    def _get_collection_path(self, collection_name: str) -> str:
        return os.path.join(self.local_dir, f"{collection_name}.json")

    def _load_collection(self, collection_name: str) -> Dict[str, Any]:
        path = self._get_collection_path(collection_name)
        if os.path.exists(path):
            try:
                with open(path, "r") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"vectors": [], "payloads": [], "ids": []}

    def _save_collection(self, collection_name: str, data: Dict[str, Any]) -> None:
        path = self._get_collection_path(collection_name)
        with open(path, "w") as f:
            json.dump(data, f)

    def add_vectors(self, collection_name: str, vectors: List[List[float]], payloads: List[Dict[str, Any]], ids: List[str]) -> bool:
        data = self._load_collection(collection_name)
        
        # Append or update
        for v, p, vid in zip(vectors, payloads, ids):
            if vid in data["ids"]:
                idx = data["ids"].index(vid)
                data["vectors"][idx] = v
                data["payloads"][idx] = p
            else:
                data["vectors"].append(v)
                data["payloads"].append(p)
                data["ids"].append(vid)
                
        self._save_collection(collection_name, data)
        print(f"[FAISS] Added {len(vectors)} vectors to collection '{collection_name}' (Simulated FAISS index update).")
        return True

    def search_similarity(self, collection_name: str, query_vector: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        data = self._load_collection(collection_name)
        if not data["vectors"]:
            print(f"[FAISS] Search on '{collection_name}': Collection is empty.")
            return []

        # Convert to numpy arrays for distance calculation
        vectors = np.array(data["vectors"])
        q_vec = np.array(query_vector)

        # Compute cosine similarity
        norms = np.linalg.norm(vectors, axis=1)
        q_norm = np.linalg.norm(q_vec)
        
        if q_norm == 0 or (norms == 0).any():
            similarities = np.zeros(len(vectors))
        else:
            similarities = np.dot(vectors, q_vec) / (norms * q_norm)

        # Sort descending and get indices
        top_indices = np.argsort(similarities)[::-1][:limit]
        
        results = []
        for idx in top_indices:
            payload = data["payloads"][int(idx)].copy()
            payload["_score"] = float(similarities[idx])
            payload["_id"] = data["ids"][int(idx)]
            results.append(payload)
            
        print(f"[FAISS] Similarity search on '{collection_name}' returned {len(results)} matches.")
        return results

    def delete_collection(self, collection_name: str) -> bool:
        path = self._get_collection_path(collection_name)
        if os.path.exists(path):
            os.remove(path)
            print(f"[FAISS] Deleted collection '{collection_name}'.")
            return True
        return False

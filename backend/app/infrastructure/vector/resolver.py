from sqlalchemy.orm import Session
from backend.app.infrastructure.db.settings_service import SettingsService
from backend.app.infrastructure.vector.faiss import FaissVectorStoreProvider
from backend.app.infrastructure.vector.qdrant import QdrantVectorStoreProvider
from backend.app.infrastructure.vector.pinecone import PineconeVectorStoreProvider
from backend.app.domain.interfaces.vector import VectorStoreProvider

def get_vector_store(db: Session) -> VectorStoreProvider:
    provider_name = SettingsService.get_setting(db, "DEFAULT_VECTOR_STORE").lower()
    
    if provider_name == "qdrant":
        qdrant_url = SettingsService.get_setting(db, "QDRANT_URL") or "http://localhost:6333"
        return QdrantVectorStoreProvider(qdrant_url)
        
    elif provider_name == "pinecone":
        api_key = SettingsService.get_setting(db, "PINECONE_API_KEY")
        env = SettingsService.get_setting(db, "PINECONE_ENVIRONMENT") or "us-east-1"
        return PineconeVectorStoreProvider(api_key, env)
        
    else:  # Default is faiss
        return FaissVectorStoreProvider()

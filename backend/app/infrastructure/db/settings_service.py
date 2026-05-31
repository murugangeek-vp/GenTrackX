from sqlalchemy.orm import Session
from backend.app.infrastructure.db.models import Settings
from backend.app.core.config import settings as env_settings

class SettingsService:
    @staticmethod
    def get_setting(db: Session, key: str) -> str:
        """Get setting value from database overrides first, then fallback to environment variables."""
        db_setting = db.query(Settings).filter(Settings.key == key).first()
        if db_setting:
            return db_setting.value
        
        # Fallback to config settings (using uppercase mapping or direct attribute check)
        env_attr = key.upper()
        if hasattr(env_settings, env_attr):
            val = getattr(env_settings, env_attr)
            return str(val) if val is not None else ""
        
        return ""

    @staticmethod
    def set_setting(db: Session, key: str, value: str, description: str = None) -> None:
        """Create or update a setting override in the database."""
        db_setting = db.query(Settings).filter(Settings.key == key).first()
        if db_setting:
            db_setting.value = value
            if description:
                db_setting.description = description
        else:
            db_setting = Settings(key=key, value=value, description=description)
            db.add(db_setting)
        db.commit()

    @staticmethod
    def get_all_settings(db: Session) -> dict:
        """Returns a dict of all current settings values (combined env + db overrides)."""
        keys = [
            "DEFAULT_LLM_PROVIDER", "OLLAMA_API_URL", "OLLAMA_MODEL",
            "OPENAI_API_KEY", "GEMINI_API_KEY", "CLAUDE_API_KEY",
            "DEFAULT_VECTOR_STORE", "QDRANT_URL", "PINECONE_API_KEY", "PINECONE_ENVIRONMENT",
            "STORAGE_PROVIDER", "MINIO_ENDPOINT", "MINIO_ACCESS_KEY", "MINIO_SECRET_KEY", "MINIO_SECURE",
            "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION", "S3_BUCKET_NAME",
            "AZURE_STORAGE_CONNECTION_STRING", "AZURE_CONTAINER_NAME",
            "GCS_BUCKET_NAME", "GCS_CREDENTIALS_JSON"
        ]
        
        all_settings = {}
        for key in keys:
            all_settings[key] = SettingsService.get_setting(db, key)
        return all_settings

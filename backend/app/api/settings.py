from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.settings_service import SettingsService
from backend.app.core.security import RoleChecker
from backend.app.infrastructure.db.models import User
from pydantic import BaseModel
from typing import Dict

router = APIRouter(prefix="/admin", tags=["Admin Settings"])
admin_check = RoleChecker(["Admin", "Super Admin"])

class SettingUpdate(BaseModel):
    key: str
    value: str
    description: str = None

@router.get("/settings")
def get_settings(db: Session = Depends(get_db), current_user: User = Depends(admin_check)):
    """Returns all merged settings (defaults from .env + overrides from database)."""
    return SettingsService.get_all_settings(db)

@router.post("/settings")
def update_setting(update: SettingUpdate, db: Session = Depends(get_db), current_user: User = Depends(admin_check)):
    """Creates or updates a setting override in the database."""
    # Validate provider names if keys are active selectors
    key_upper = update.key.upper()
    val_lower = update.value.lower()
    
    if key_upper == "DEFAULT_LLM_PROVIDER" and val_lower not in ("ollama", "openai", "gemini", "claude"):
        raise HTTPException(status_code=400, detail="Invalid LLM Provider. Must be: ollama, openai, gemini, claude")
        
    if key_upper == "DEFAULT_VECTOR_STORE" and val_lower not in ("faiss", "qdrant", "pinecone"):
        raise HTTPException(status_code=400, detail="Invalid Vector Store. Must be: faiss, qdrant, pinecone")
        
    if key_upper == "STORAGE_PROVIDER" and val_lower not in ("minio", "s3", "azure", "gcs"):
        raise HTTPException(status_code=400, detail="Invalid Storage Provider. Must be: minio, s3, azure, gcs")

    SettingsService.set_setting(db, key_upper, update.value, update.description)
    return {"status": "success", "message": f"Setting '{key_upper}' updated to '{update.value}' successfully."}

@router.post("/settings/batch")
def update_settings_batch(updates: Dict[str, str], db: Session = Depends(get_db), current_user: User = Depends(admin_check)):
    """Updates multiple settings at once."""
    for key, value in updates.items():
        key_upper = key.upper()
        # Basic validations
        if key_upper == "DEFAULT_LLM_PROVIDER" and value.lower() not in ("ollama", "openai", "gemini", "claude"):
            continue
        if key_upper == "DEFAULT_VECTOR_STORE" and value.lower() not in ("faiss", "qdrant", "pinecone"):
            continue
        if key_upper == "STORAGE_PROVIDER" and value.lower() not in ("minio", "s3", "azure", "gcs"):
            continue
            
        SettingsService.set_setting(db, key_upper, value)
        
    return {"status": "success", "message": "Batch settings updated successfully."}

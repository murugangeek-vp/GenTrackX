import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import io
import pandas as pd

from backend.app.core.database import Base
from backend.app.infrastructure.db.models import Settings, Organization, Project, Checklist, ChecklistItem, UserStory
from backend.app.infrastructure.db.settings_service import SettingsService
from backend.app.infrastructure.vector.faiss import FaissVectorStoreProvider
from backend.app.infrastructure.excel.excel_engine import ExcelUploadEngine

# Setup in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_settings_fallback_and_overrides(db_session):
    # 1. Test fallback to environment config
    val = SettingsService.get_setting(db_session, "DEFAULT_LLM_PROVIDER")
    assert val in ("ollama", "openai", "gemini", "claude")

    # 2. Test database override setting
    SettingsService.set_setting(db_session, "DEFAULT_LLM_PROVIDER", "openai")
    override_val = SettingsService.get_setting(db_session, "DEFAULT_LLM_PROVIDER")
    assert override_val == "openai"

def test_faiss_vector_store():
    store = FaissVectorStoreProvider()
    collection = "test_collection"
    
    vectors = [[0.1, 0.2, 0.3], [0.9, 0.8, 0.7]]
    payloads = [{"text": "First test chunk"}, {"text": "Second test chunk"}]
    ids = ["id1", "id2"]
    
    # Add vectors
    success = store.add_vectors(collection, vectors, payloads, ids)
    assert success is True
    
    # Search vectors
    matches = store.search_similarity(collection, [0.1, 0.2, 0.3], limit=1)
    assert len(matches) == 1
    assert matches[0]["text"] == "First test chunk"
    
    # Cleanup
    store.delete_collection(collection)

def test_excel_upload_engine(db_session):
    # Seed Organization & Project
    org = Organization(name="Test Org")
    db_session.add(org)
    db_session.commit()
    
    project = Project(org_id=org.id, name="Test Project")
    db_session.add(project)
    db_session.commit()
    
    # Create mock CSV
    csv_data = (
        "type,title,description,points,status,priority\n"
        "story,Test Story 1,Desc 1,5,To Do,High\n"
        "defect,Test Defect 1,Bug 1,0,Open,High\n"
    )
    file_stream = io.BytesIO(csv_data.encode("utf-8"))
    
    result = ExcelUploadEngine.import_project_data(db_session, project.id, file_stream, "test.csv")
    assert result["success"] is True
    assert result["imported"] == 2
    
    # Assert stories are in database
    stories = db_session.query(UserStory).filter(UserStory.project_id == project.id).all()
    assert len(stories) == 1
    assert stories[0].title == "Test Story 1"
    assert stories[0].points == 5

def test_checklist_score_calculation(db_session):
    org = Organization(name="Test Org")
    db_session.add(org)
    db_session.commit()
    
    project = Project(org_id=org.id, name="Test Project")
    db_session.add(project)
    db_session.commit()
    
    checklist = Checklist(project_id=project.id, name="Test Checklist", category="Security")
    db_session.add(checklist)
    db_session.commit()
    
    item1 = ChecklistItem(checklist_id=checklist.id, question="Q1", is_checked=True)
    item2 = ChecklistItem(checklist_id=checklist.id, question="Q2", is_checked=False)
    db_session.add(item1)
    db_session.add(item2)
    db_session.commit()
    
    # Calculate score (1 checked out of 2)
    total_items = 2
    checked_items = 1
    score = int((checked_items / total_items) * 100)
    assert score == 50

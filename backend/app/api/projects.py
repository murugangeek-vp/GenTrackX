from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.models import Organization, Project, Sprint, UserStory, Task, Defect, Risk, User
from backend.app.core.security import get_current_user
from backend.app.infrastructure.excel.excel_engine import ExcelUploadEngine
from backend.app.infrastructure.mocks import MockRabbitMQ
from pydantic import BaseModel
from typing import List, Optional
import io

router = APIRouter(prefix="/projects", tags=["Project Management"])

class OrgCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ProjectCreate(BaseModel):
    org_id: int
    name: str
    description: Optional[str] = None
    tech_stack: Optional[str] = None
    rag_strategy: Optional[str] = None
    agent_strategy: Optional[str] = None

class SprintCreate(BaseModel):
    name: str
    target_velocity: int = 30

class StoryCreate(BaseModel):
    sprint_id: Optional[int] = None
    title: str
    description: Optional[str] = None
    points: int = 3
    priority: str = "Medium"

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assignee_id: Optional[int] = None

class RiskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    likelihood: str = "Medium"
    impact: str = "Medium"
    mitigation: Optional[str] = None

# Organizations endpoints
@router.post("/organizations")
def create_organization(org: OrgCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_org = Organization(name=org.name, description=org.description)
    db.add(db_org)
    db.commit()
    db.refresh(db_org)
    return db_org

@router.get("/organizations")
def list_organizations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Organization).all()

# Projects endpoints
@router.post("")
def create_project(proj: ProjectCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # Check org exists
    org = db.query(Organization).filter(Organization.id == proj.org_id).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
        
    db_proj = Project(
        org_id=proj.org_id,
        name=proj.name,
        description=proj.description,
        tech_stack=proj.tech_stack,
        rag_strategy=proj.rag_strategy,
        agent_strategy=proj.agent_strategy
    )
    db.add(db_proj)
    db.commit()
    db.refresh(db_proj)
    return db_proj

@router.get("")
def list_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Project).all()

@router.get("/{project_id}")
def get_project_details(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    return proj

# Sprints endpoints
@router.post("/{project_id}/sprints")
def create_sprint(project_id: int, sprint: SprintCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_sprint = Sprint(
        project_id=project_id,
        name=sprint.name,
        target_velocity=sprint.target_velocity,
        status="Planning"
    )
    db.add(db_sprint)
    db.commit()
    db.refresh(db_sprint)
    return db_sprint

@router.get("/{project_id}/sprints")
def list_sprints(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Sprint).filter(Sprint.project_id == project_id).all()

# Stories endpoints
@router.post("/{project_id}/stories")
def create_user_story(project_id: int, story: StoryCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_story = UserStory(
        project_id=project_id,
        sprint_id=story.sprint_id,
        title=story.title,
        description=story.description,
        points=story.points,
        priority=story.priority,
        status="To Do"
    )
    db.add(db_story)
    db.commit()
    db.refresh(db_story)
    return db_story

@router.get("/{project_id}/stories")
def list_stories(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(UserStory).filter(UserStory.project_id == project_id).all()

# Tasks endpoints
@router.post("/stories/{story_id}/tasks")
def create_task(story_id: int, task: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    story = db.query(UserStory).filter(UserStory.id == story_id).first()
    if not story:
        raise HTTPException(status_code=404, detail="User story not found")
        
    db_task = Task(
        story_id=story_id,
        title=task.title,
        description=task.description,
        assignee_id=task.assignee_id,
        status="To Do"
    )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@router.get("/stories/{story_id}/tasks")
def list_tasks(story_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Task).filter(Task.story_id == story_id).all()

# Excel/CSV data upload endpoint
@router.post("/{project_id}/upload")
async def upload_excel_data(project_id: int, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    contents = await file.read()
    file_stream = io.BytesIO(contents)
    
    result = ExcelUploadEngine.import_project_data(db, project_id, file_stream, file.filename)
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["message"])
        
    # Queue task notification via simulated RabbitMQ
    MockRabbitMQ.publish_message("project_notifications", {
        "event": "data_imported",
        "project_id": project_id,
        "filename": file.filename,
        "items_imported": result["imported"]
    })
    
    return result

# Risks endpoints
@router.post("/{project_id}/risks")
def create_risk(project_id: int, risk: RiskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    db_risk = Risk(
        project_id=project_id,
        title=risk.title,
        description=risk.description,
        likelihood=risk.likelihood,
        impact=risk.impact,
        mitigation=risk.mitigation,
        status="Open"
    )
    db.add(db_risk)
    db.commit()
    db.refresh(db_risk)
    return db_risk

@router.get("/{project_id}/risks")
def list_risks(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Risk).filter(Risk.project_id == project_id).all()

# Defects endpoints
@router.get("/{project_id}/defects")
def list_defects(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Defect).filter(Defect.project_id == project_id).all()

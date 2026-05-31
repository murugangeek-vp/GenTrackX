from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.models import Project, Checklist, ChecklistItem, User
from backend.app.core.security import get_current_user
from backend.app.infrastructure.mocks import MockTemporalWorkflow
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/reviews", tags=["Architecture Review Board"])

class ChecklistSubmit(BaseModel):
    project_id: int
    name: str
    category: str
    questions: List[str]  # Questions to seed

class ScoreResponse(BaseModel):
    checklist_id: int
    score: int
    decision: str
    workflow_id: str

@router.post("/seed")
def seed_review_checklist(req: ChecklistSubmit, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    proj = db.query(Project).filter(Project.id == req.project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    db_checklist = Checklist(
        project_id=req.project_id,
        name=req.name,
        category=req.category,
        status="Pending Review"
    )
    db.add(db_checklist)
    db.commit()
    db.refresh(db_checklist)
    
    # Add questions
    for q in req.questions:
        item = ChecklistItem(
            checklist_id=db_checklist.id,
            question=q,
            is_checked=False,
            score_weight=10
        )
        db.add(item)
        
    db.commit()
    db.refresh(db_checklist)
    return db_checklist

@router.get("/{project_id}")
def list_project_checklists(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Checklist).filter(Checklist.project_id == project_id).all()

@router.post("/toggle-item/{item_id}")
def toggle_checklist_item(item_id: int, is_checked: bool, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = db.query(ChecklistItem).filter(ChecklistItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Checklist item not found")
        
    item.is_checked = is_checked
    db.commit()
    
    # Recalculate review score
    checklist = item.checklist
    total_items = len(checklist.items)
    checked_items = sum(1 for idx in checklist.items if idx.is_checked)
    
    # Recalculate compliance score
    score = int((checked_items / total_items) * 100) if total_items > 0 else 100
    
    decision = "Pending Review"
    if score >= 90:
        decision = "Approved"
    elif score >= 70:
        decision = "Conditional Approval"
    else:
        decision = "Rework Required"
        
    checklist.status = decision
    
    # Update project score
    proj = checklist.project
    proj.compliance_score = score
    
    db.commit()
    return {
        "checklist_id": checklist.id,
        "item_id": item.id,
        "is_checked": item.is_checked,
        "current_score": score,
        "decision": decision
    }

@router.post("/submit-review/{checklist_id}")
def submit_architecture_review(checklist_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    checklist = db.query(Checklist).filter(Checklist.id == checklist_id).first()
    if not checklist:
        raise HTTPException(status_code=404, detail="Checklist not found")
        
    # Calculate score
    total_items = len(checklist.items)
    if total_items == 0:
        raise HTTPException(status_code=400, detail="Cannot review an empty checklist")
        
    checked_items = sum(1 for item in checklist.items if item.is_checked)
    score = int((checked_items / total_items) * 100)
    
    decision = "Pending Review"
    if score >= 90:
        decision = "Approved"
    elif score >= 70:
        decision = "Conditional Approval"
    else:
        decision = "Rework Required"
        
    checklist.status = decision
    
    # Trigger Temporal Workflow for notifications/review process
    workflow_id = MockTemporalWorkflow.start_architecture_review_workflow(
        project_id=checklist.project_id,
        review_id=checklist.id,
        architect_name=current_user.username
    )
    
    # Update project score
    proj = checklist.project
    proj.compliance_score = score
    if decision == "Rework Required":
        proj.health_status = "Red"
    elif decision == "Conditional Approval":
        proj.health_status = "Amber"
    else:
        proj.health_status = "Green"
        
    db.commit()
    
    return {
        "checklist_id": checklist.id,
        "score": score,
        "decision": decision,
        "workflow_id": workflow_id
    }

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.models import Incident, Project, User
from backend.app.core.security import get_current_user
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/support", tags=["Incident & Support Management"])

class IncidentCreate(BaseModel):
    project_id: int
    title: str
    description: str
    severity: str = "P3"  # P1, P2, P3, P4

class RCAUpdate(BaseModel):
    rca: str
    status: str = "Resolved"  # Resolved, Closed
    sla_breached: bool = False

@router.post("/incidents")
def create_incident(inc: IncidentCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    proj = db.query(Project).filter(Project.id == inc.project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # SLA Breached calculation simulation: if P1, mark it randomly to show breach indicators
    sla_breached = False
    if inc.severity == "P1" and "delay" in inc.description.lower():
        sla_breached = True

    db_inc = Incident(
        project_id=inc.project_id,
        title=inc.title,
        description=inc.description,
        severity=inc.severity,
        status="Open",
        sla_breached=sla_breached
    )
    db.add(db_inc)
    db.commit()
    db.refresh(db_inc)
    
    # If high severity incident, degrade project health status
    if inc.severity in ("P1", "P2"):
        proj.health_status = "Red"
        db.commit()
        
    return db_inc

@router.get("/incidents/{project_id}")
def list_incidents(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Incident).filter(Incident.project_id == project_id).all()

@router.post("/incidents/{incident_id}/rca")
def update_incident_rca(incident_id: int, update: RCAUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    inc = db.query(Incident).filter(Incident.id == incident_id).first()
    if not inc:
        raise HTTPException(status_code=404, detail="Incident not found")
        
    inc.rca = update.rca
    inc.status = update.status
    inc.sla_breached = update.sla_breached
    db.commit()
    
    # Check if there are any other open P1/P2 incidents
    open_incidents = db.query(Incident).filter(
        Incident.project_id == inc.project_id,
        Incident.severity.in_(["P1", "P2"]),
        Incident.status.in_(["Open", "Under Investigation"])
    ).count()
    
    if open_incidents == 0:
        # Revert project health to Amber or Green
        proj = inc.project
        proj.health_status = "Green"
        db.commit()
        
    return inc

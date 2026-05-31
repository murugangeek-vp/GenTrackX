from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.models import Project, User
from backend.app.core.security import get_current_user
from backend.app.infrastructure.llm.router import get_llm_client
from backend.app.infrastructure.rag.rag_system import RAGSystem
from pydantic import BaseModel
import re

router = APIRouter(prefix="/requirements", tags=["Requirements Engineering"])

class RequirementSubmit(BaseModel):
    project_id: int
    doc_name: str
    content: str  # The raw text containing Business Goals, Functional, Security, etc.

@router.post("/submit")
def submit_requirements(req: RequirementSubmit, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    proj = db.query(Project).filter(Project.id == req.project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    # 1. Ingest into RAG Vector Store
    rag = RAGSystem(db)
    chunks_indexed = rag.ingest_document(req.project_id, req.doc_name, req.content)
    
    # 2. Call LLM to generate recommendations
    llm = get_llm_client(db)
    prompt = (
        "Analyze the following business and technical requirements for a software project and generate:\n"
        "1. Suggested Tech Stack\n"
        "2. RAG Strategy\n"
        "3. Agentic AI Strategy\n"
        "4. Cost Estimation (Infrastructure cost in USD/month)\n\n"
        f"Requirements Document Content:\n{req.content}\n"
    )
    ai_response = llm.generate(prompt)
    
    # 3. Parse recommendations to populate project fields (mock parsing from AI response)
    # Extract estimated cost if present, e.g. "Cost: $150/month" or matching digits
    cost_match = re.search(r'(?:cost|price|estimate)\D*(\d{1,3}(?:,\d{3})*(?:\.\d+)?)\s*(?:usd|dollars|\/month|per month)?', ai_response, re.IGNORECASE)
    estimated_cost = 0.0
    if cost_match:
        try:
            val_str = cost_match.group(1).replace(",", "")
            estimated_cost = float(val_str)
        except ValueError:
            estimated_cost = 250.0  # Fallback guess

    # Try to extract Tech Stack section
    tech_match = re.search(r'Tech Stack\D*(.*?)(?=\n\n|\n\d|\Z)', ai_response, re.DOTALL | re.IGNORECASE)
    tech_stack = tech_match.group(1).strip() if tech_match else "React, Node, Python, SQLite"
    # Trim to 200 chars for DB storage
    tech_stack = (tech_stack[:195] + '...') if len(tech_stack) > 200 else tech_stack
    
    # Update project metrics
    proj.tech_stack = tech_stack
    proj.estimated_cost = estimated_cost
    
    db.commit()
    db.refresh(proj)
    
    return {
        "project_id": proj.id,
        "document_name": req.doc_name,
        "chunks_indexed": chunks_indexed,
        "ai_analysis": ai_response,
        "parsed_tech_stack": proj.tech_stack,
        "parsed_estimated_cost": proj.estimated_cost
    }

@router.get("/generate-docs/{project_id}")
def generate_sdlc_documents(project_id: int, doc_type: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Generates standard project documents (BRD, FRD, SRS) using RAG context."""
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
        
    rag = RAGSystem(db)
    query = f"Generate standard {doc_type} documentation for the project {proj.name} detailing functional scope and constraints."
    
    # Generate RAG-augmented response
    generated_doc = rag.generate_with_rag(project_id, query)
    
    return {
        "project_name": proj.name,
        "document_type": doc_type,
        "content": generated_doc
    }

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.models import Project, UserStory, Task, User
from backend.app.core.security import get_current_user
from backend.app.infrastructure.llm.router import get_llm_client
from backend.app.infrastructure.rag.rag_system import RAGSystem
from pydantic import BaseModel
from typing import Optional, List, Dict
import re

router = APIRouter(prefix="/copilot", tags=["AI Copilot Chat Assistant"])

class ChatRequest(BaseModel):
    project_id: Optional[int] = None
    prompt: str

class ChatResponse(BaseModel):
    response: str
    actions_executed: List[str]
    new_task_id: Optional[int] = None

@router.post("/chat", response_model=ChatResponse)
def copilot_chat(request: ChatRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    actions = []
    task_id = None
    prompt_lower = request.prompt.lower()
    
    # 1. Intercept Action: "Create task/action item for <title>"
    if "create task" in prompt_lower or "create action item" in prompt_lower:
        if not request.project_id:
            raise HTTPException(status_code=400, detail="project_id is required to create a task via Copilot")
            
        # Parse task name
        match = re.search(r'(?:create task|create action item)\s+(?:for|named|called)?\s*["\']?([^"\']+)["\']?', request.prompt, re.IGNORECASE)
        task_title = match.group(1).strip() if match else "New Action Item"
        
        # Check for user story parent or create a default one
        parent_story = db.query(UserStory).filter(
            UserStory.project_id == request.project_id,
            UserStory.title == "AI Generated Action Items"
        ).first()
        
        if not parent_story:
            parent_story = UserStory(
                project_id=request.project_id,
                title="AI Generated Action Items",
                description="Parent folder for action items created via AI Copilot",
                points=1,
                status="To Do"
            )
            db.add(parent_story)
            db.commit()
            db.refresh(parent_story)
            
        # Create Task
        db_task = Task(
            story_id=parent_story.id,
            title=task_title,
            description="Created automatically via AI Copilot Chat assistant command.",
            status="To Do",
            assignee_id=current_user.id
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        
        actions.append(f"Created task '{task_title}' (ID: {db_task.id}) assigned to you.")
        task_id = db_task.id

    # 2. Intercept Action: "Schedule meeting" or "schedule review"
    elif "schedule review" in prompt_lower or "schedule meeting" in prompt_lower:
        actions.append("Scheduled Architecture Review Board discussion for next Friday at 2:00 PM EST. Calendar invitations sent (simulated).")

    # 3. Retrieve context and call LLM
    llm = get_llm_client(db)
    
    if request.project_id:
        # Retrieve documentation context from vector store using RAG
        rag = RAGSystem(db)
        context = rag.query_knowledge_base(request.project_id, request.prompt)
        
        system_instruction = (
            "You are EAARW Copilot, an expert AI Solution Architect. "
            "Help the project team with questions regarding tech stack, risks, checklist, status, or issues. "
            "Rely heavily on the provided document context."
        )
        
        full_prompt = (
            f"Context from Knowledge Base:\n\n{context}\n\n"
            f"User Prompt: {request.prompt}\n\n"
            f"Response:"
        )
        # Call routed generator (automatically handles small vs complex tasks)
        ai_response = llm.generate(full_prompt, system_instruction)
    else:
        # Generic non-project chat
        system_instruction = "You are EAARW Copilot, an AI assistant helping teams configure and deploy their enterprise platforms."
        ai_response = llm.generate(request.prompt, system_instruction)
        
    return ChatResponse(
        response=ai_response,
        actions_executed=actions,
        new_task_id=task_id
    )

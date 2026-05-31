import sys
import os

# Add workspace folder to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

from backend.app.core.database import SessionLocal, Base, engine
from backend.app.core.security import get_password_hash
from backend.app.infrastructure.db.models import User, Organization, Project, Sprint, UserStory, Checklist, ChecklistItem

def seed_database():
    print("Initializing Database schema...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    try:
        # 1. Seed Organization
        org = db.query(Organization).filter(Organization.name == "Murugan Geek Tech").first()
        if not org:
            org = Organization(name="Murugan Geek Tech", description="Enterprise GenAI Consulting Division")
            db.add(org)
            db.commit()
            db.refresh(org)
            print("  - Seeded Organization: Murugan Geek Tech")
        else:
            print("  - Organization 'Murugan Geek Tech' already exists.")

        # 2. Seed Test Users (Admin, Architect, Manager, Developer, QA, Support)
        test_users = [
            ("admin", "admin@eaarw.com", "admin123", "Admin"),
            ("architect", "architect@eaarw.com", "arch123", "Architect"),
            ("manager", "manager@eaarw.com", "mgr123", "Manager"),
            ("developer", "developer@eaarw.com", "dev123", "Developer"),
            ("qa", "qa@eaarw.com", "qa123", "QA"),
            ("support", "support@eaarw.com", "sup123", "Support")
        ]
        
        for username, email, pwd, role in test_users:
            user = db.query(User).filter(User.username == username).first()
            if not user:
                user = User(
                    username=username,
                    email=email,
                    hashed_password=get_password_hash(pwd),
                    role=role
                )
                db.add(user)
                print(f"  - Seeded User '{username}' [Role: {role}, Temp Pass: {pwd}]")
        db.commit()

        # 3. Seed Default Project
        proj = db.query(Project).filter(Project.name == "Agentic AI Architecture Board").first()
        if not proj:
            proj = Project(
                org_id=org.id,
                name="Agentic AI Architecture Board",
                description="Governance workbook tracker for enterprise agentic solutions.",
                compliance_score=100,
                health_status="Green",
                tech_stack="FastAPI, React, SQLite",
                estimated_cost=250.00
            )
            db.add(proj)
            db.commit()
            db.refresh(proj)
            print(f"  - Seeded Project: {proj.name}")
            
            # Seed Sprints
            sprint = Sprint(project_id=proj.id, name="Sprint 1 - Foundations", status="Active", target_velocity=30)
            db.add(sprint)
            db.commit()
            db.refresh(sprint)
            
            # Seed User Stories
            story1 = UserStory(project_id=proj.id, sprint_id=sprint.id, title="Configure Model Router dynamic settings", points=5, status="In Progress")
            story2 = UserStory(project_id=proj.id, sprint_id=sprint.id, title="Implement RAG similarity indexing with FAISS fallback", points=8, status="To Do")
            db.add(story1)
            db.add(story2)
            
            # Seed default compliance checklist
            chk = Checklist(project_id=proj.id, name="EAARW AI Governance Assessment", category="Architecture", status="Pending Review")
            db.add(chk)
            db.commit()
            db.refresh(chk)
            
            item1 = ChecklistItem(checklist_id=chk.id, question="Has dynamic LLM Router fallback logic been validated?", is_checked=True)
            item2 = ChecklistItem(checklist_id=chk.id, question="Are prompt injection and toxicity guards configured?", is_checked=False)
            db.add(item1)
            db.add(item2)
            db.commit()
            
        else:
            print("  - Project already seeded.")
            
        print("Database seeding completed successfully.")
        
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()

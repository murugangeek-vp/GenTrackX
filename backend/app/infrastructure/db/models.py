from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Float, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from backend.app.core.database import Base

class Settings(Base):
    __tablename__ = "settings"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True, nullable=False)
    value = Column(String, nullable=False)
    description = Column(String, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Organization(Base):
    __tablename__ = "organizations"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    projects = relationship("Project", back_populates="organization", cascade="all, delete-orphan")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Developer")  # Admin, Architect, Manager, Owner, Master, Developer, QA, Support, Business
    created_at = Column(DateTime, default=datetime.utcnow)

class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    name = Column(String, index=True, nullable=False)
    description = Column(String, nullable=True)
    compliance_score = Column(Integer, default=100)
    health_status = Column(String, default="Green")  # Green, Amber, Red
    tech_stack = Column(String, default="FastAPI, React, SQLite")
    rag_strategy = Column(String, default="Chunking + Cosine Similarity")
    agent_strategy = Column(String, default="ReAct Framework")
    estimated_cost = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    organization = relationship("Organization", back_populates="projects")
    sprints = relationship("Sprint", back_populates="project", cascade="all, delete-orphan")
    risks = relationship("Risk", back_populates="project", cascade="all, delete-orphan")
    checklists = relationship("Checklist", back_populates="project", cascade="all, delete-orphan")
    incidents = relationship("Incident", back_populates="project", cascade="all, delete-orphan")

class Sprint(Base):
    __tablename__ = "sprints"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String, nullable=False)
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    status = Column(String, default="Planning")  # Planning, Active, Completed
    target_velocity = Column(Integer, default=30)
    actual_velocity = Column(Integer, default=0)

    project = relationship("Project", back_populates="sprints")
    stories = relationship("UserStory", back_populates="sprint", cascade="all, delete-orphan")

class UserStory(Base):
    __tablename__ = "user_stories"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    sprint_id = Column(Integer, ForeignKey("sprints.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    points = Column(Integer, default=0)
    status = Column(String, default="To Do")  # To Do, In Progress, QA, Done
    priority = Column(String, default="Medium")  # High, Medium, Low

    sprint = relationship("Sprint", back_populates="stories")
    tasks = relationship("Task", back_populates="story", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    story_id = Column(Integer, ForeignKey("user_stories.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    status = Column(String, default="To Do")  # To Do, In Progress, Done
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    story = relationship("UserStory", back_populates="tasks")

class Defect(Base):
    __tablename__ = "defects"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    sprint_id = Column(Integer, ForeignKey("sprints.id"), nullable=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    severity = Column(String, default="Medium")  # Critical, High, Medium, Low
    status = Column(String, default="Open")  # Open, In Progress, Retest, Closed

class Risk(Base):
    __tablename__ = "risks"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    likelihood = Column(String, default="Medium")  # High, Medium, Low
    impact = Column(String, default="Medium")  # High, Medium, Low
    mitigation = Column(String, nullable=True)
    status = Column(String, default="Open")  # Open, Mitigated, Closed

    project = relationship("Project", back_populates="risks")

class Checklist(Base):
    __tablename__ = "checklists"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)  # Architecture, Security, Deployment, Readiness
    status = Column(String, default="Pending Review")  # Pending Review, Approved, Rework Required

    project = relationship("Project", back_populates="checklists")
    items = relationship("ChecklistItem", back_populates="checklist", cascade="all, delete-orphan")

class ChecklistItem(Base):
    __tablename__ = "checklist_items"
    id = Column(Integer, primary_key=True, index=True)
    checklist_id = Column(Integer, ForeignKey("checklists.id"), nullable=False)
    question = Column(String, nullable=False)
    is_checked = Column(Boolean, default=False)
    score_weight = Column(Integer, default=10)

    checklist = relationship("Checklist", back_populates="items")

class Incident(Base):
    __tablename__ = "incidents"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    severity = Column(String, default="P3")  # P1, P2, P3, P4
    status = Column(String, default="Open")  # Open, Under Investigation, Resolved, Closed
    rca = Column(String, nullable=True)
    sla_breached = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    project = relationship("Project", back_populates="incidents")

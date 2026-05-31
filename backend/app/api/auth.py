from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from backend.app.core.database import get_db
from backend.app.infrastructure.db.models import User
from backend.app.core.security import verify_password, get_password_hash, create_access_token, get_current_user
from backend.app.infrastructure.mocks import MockKeycloakSSO
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["Authentication"])

class UserRegister(BaseModel):
    username: str
    email: str
    password: str
    role: str = "Developer"

class SSORequest(BaseModel):
    username: str
    role: str = "Developer"

@router.post("/register")
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user_in.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    db_email = db.query(User).filter(User.email == user_in.email).first()
    if db_email:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_pwd = get_password_hash(user_in.password)
    user = User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=hashed_pwd,
        role=user_in.role
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username, "role": user.role, "message": "User registered successfully"}

@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}

@router.post("/sso")
def sso_login(request: SSORequest, db: Session = Depends(get_db)):
    # Simulates single sign-on redirect through Keycloak
    sso_data = MockKeycloakSSO.authenticate_user(request.username, request.role)
    
    # Auto-register SSO user if not present
    user = db.query(User).filter(User.username == request.username).first()
    if not user:
        hashed_pwd = get_password_hash("SSO_Fallback_Password_123!")
        user = User(
            username=request.username,
            email=f"{request.username}@enterprise-sso.com",
            hashed_password=hashed_pwd,
            role=request.role
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
    access_token = create_access_token(data={"sub": user.username})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "keycloak_details": sso_data
    }

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "role": current_user.role
    }

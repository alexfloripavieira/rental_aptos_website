from typing import Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from app.database import SessionLocal
from app.config import settings

# Security scheme
security = HTTPBearer()

def get_db() -> Generator:
    """
    Database dependency.
    Creates a new database session for each request.
    """
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get current user from JWT token.
    This is a placeholder - will be implemented when user authentication is added.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(credentials.credentials, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    # TODO: Get user from database when user model is implemented
    # For now, return a placeholder
    return {"username": username}

def get_current_active_user(current_user: dict = Depends(get_current_user)):
    """
    Get current active user.
    This will be expanded when user model is implemented.
    """
    # TODO: Check if user is active when user model exists
    return current_user
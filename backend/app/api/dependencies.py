from typing import Generator, Optional
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User
from app.services.auth_service import AuthenticationService

security = HTTPBearer()


def get_db() -> Generator:
    """Get database session dependency."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_auth_service(db: Session = Depends(get_db)) -> AuthenticationService:
    """Get authentication service dependency."""
    return AuthenticationService(db)


def get_current_user(
    db: Session = Depends(get_db),
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> User:
    """Get current authenticated user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Obter serviço de autenticação
        auth_service = AuthenticationService(db)

        # Verificar e decodificar token
        token = credentials.credentials
        user = auth_service.get_user_from_token(token)

        if not user:
            raise credentials_exception

        return user

    except Exception:
        raise credentials_exception


def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


def get_current_superuser(current_user: User = Depends(get_current_user)) -> User:
    """Get current superuser."""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=400, detail="The user doesn't have enough privileges"
        )
    return current_user


# Optional dependencies for query parameters
def get_skip_limit(skip: int = 0, limit: int = 100) -> tuple[int, int]:
    """Get pagination parameters with validation."""
    if skip < 0:
        skip = 0
    if limit <= 0 or limit > 100:
        limit = 100
    return skip, limit


def get_property_filter(property_id: Optional[UUID] = None) -> Optional[UUID]:
    """Get property filter parameter."""
    return property_id


def get_user_filter(user_id: Optional[UUID] = None) -> Optional[UUID]:
    """Get user filter parameter."""
    return user_id

from fastapi import APIRouter

from app.api.v1.endpoints import auth, contracts, properties, upload, users

api_router = APIRouter()

api_router.include_router(
    auth.router,
    prefix="/auth", 
    tags=["authentication"]
)

api_router.include_router(
    properties.router,
    prefix="/properties", 
    tags=["properties"]
)

api_router.include_router(
    upload.router,
    prefix="/upload", 
    tags=["file-upload"]
)

api_router.include_router(
    contracts.router,
    prefix="/contracts", 
    tags=["contracts"]
)

api_router.include_router(
    users.router,
    prefix="/users", 
    tags=["user-management"]
)
import pytest
from fastapi.testclient import TestClient
import os
import sys

# Add the app directory to Python path for testing
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from app.main import app
from app.config import settings

# Test client
client = TestClient(app)

def test_environment_variables():
    """Verificar se variáveis de ambiente básicas estão configuradas"""
    assert settings.DATABASE_URL is not None
    assert settings.SECRET_KEY != "your-secret-key-here"
    assert settings.PROJECT_NAME is not None
    assert settings.VERSION is not None

def test_app_creation():
    """Verificar se app FastAPI é criada corretamente"""
    assert app.title == settings.PROJECT_NAME
    assert app.version == settings.VERSION

def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    
    data = response.json()
    assert data["status"] == "healthy"
    assert data["project"] == settings.PROJECT_NAME
    assert data["version"] == settings.VERSION

def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "docs" in data
    assert "health" in data

def test_cors_configuration():
    """Test CORS is configured"""
    assert len(settings.ALLOWED_ORIGINS) > 0
    assert "http://localhost:3000" in settings.ALLOWED_ORIGINS

def test_upload_configuration():
    """Test file upload configuration"""
    assert settings.MAX_UPLOAD_SIZE > 0
    assert settings.UPLOAD_PATH is not None
    assert len(settings.ALLOWED_IMAGE_EXTENSIONS) > 0
    assert len(settings.ALLOWED_VIDEO_EXTENSIONS) > 0
    assert len(settings.ALLOWED_DOCUMENT_EXTENSIONS) > 0

def test_api_v1_docs():
    """Test API documentation endpoint"""
    response = client.get(f"{settings.API_V1_STR}/docs")
    assert response.status_code == 200

def test_api_v1_openapi():
    """Test OpenAPI schema endpoint"""
    response = client.get(f"{settings.API_V1_STR}/openapi.json")
    assert response.status_code == 200
    
    schema = response.json()
    assert "openapi" in schema
    assert "info" in schema
    assert schema["info"]["title"] == settings.PROJECT_NAME

@pytest.mark.integration
def test_database_configuration():
    """Test database configuration (integration test)"""
    from app.database import engine, SessionLocal
    
    # Test database connection can be created
    assert engine is not None
    
    # Test session can be created
    db = SessionLocal()
    assert db is not None
    db.close()

def test_security_configuration():
    """Test security configuration"""
    assert settings.SECRET_KEY is not None
    assert len(settings.SECRET_KEY) > 20  # Minimum security
    assert settings.ALGORITHM == "HS256"
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES > 0
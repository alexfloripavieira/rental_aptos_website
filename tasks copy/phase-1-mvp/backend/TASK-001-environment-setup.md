# TASK-001: Environment Setup - Backend FastAPI

**Fase**: Phase 1 MVP  
**Módulo**: Backend  
**Prioridade**: P0 (Critical)  
**Estimativa**: 4h  
**Status**: COMPLETED  

---

## 📋 Descrição

Configurar ambiente de desenvolvimento local para backend Python FastAPI com todas as dependências necessárias, containerização Docker e estrutura de projeto padronizada.

##  Critérios de Aceite

- [ ] Python 3.11+ instalado e configurado
- [ ] Virtual environment criado e ativado
- [ ] FastAPI instalado com dependências core
- [ ] Docker e docker-compose configurados
- [ ] Estrutura de diretórios criada conforme arquitetura
- [ ] Arquivo requirements.txt com todas as dependências
- [ ] Script de inicialização do projeto funcional
- [ ] Variáveis de ambiente configuradas (.env.example)
- [ ] Tests básicos executando com pytest

## 📦 Dependências

- **Nenhuma** (task inicial)

##  Recursos Necessários

- **Documentação**: [ARQUITETURA_REDESENHO_BRASILEIRO.md](../../ARQUITETURA_REDESENHO_BRASILEIRO.md)
- **Python 3.11+**: Para compatibilidade async/await otimizada
- **Docker**: Para containerização desenvolvimento

##  Arquivos a Criar

```
rental-website-backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   └── dependencies.py
├── requirements.txt
├── requirements-dev.txt
├── docker-compose.yml
├── Dockerfile
├── .env.example
├── .gitignore
├── pytest.ini
└── README.md
```

## 🛠️ Implementação

### Step 1: Estrutura Base
```bash
mkdir rental-website-backend
cd rental-website-backend
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows
```

### Step 2: Requirements.txt
```python
# Core FastAPI
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6

# Database
sqlalchemy==2.0.23
psycopg2-binary==2.9.7
alembic==1.12.1

# Validation & Serialization  
pydantic==2.5.0
pydantic-settings==2.0.3

# Password & Security
bcrypt==4.0.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4

# File Processing
Pillow==10.1.0
reportlab==4.0.7

# HTTP & API
requests==2.31.0
httpx==0.25.2

# Development
pytest==7.4.3
pytest-asyncio==0.21.1
```

### Step 3: Docker Configuration
```yaml
# docker-compose.yml
version: '3.8'
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: rental_website_db
      POSTGRES_USER: rental_user
      POSTGRES_PASSWORD: rental_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  backend:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://rental_user:rental_pass@db:5432/rental_website_db
    depends_on:
      - db
    volumes:
      - ./app:/app
      - ./uploads:/app/static/uploads

volumes:
  postgres_data:
```

### Step 4: Configuração Base
```python
# app/config.py
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://rental_user:rental_pass@localhost:5432/rental_website_db"
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Rental Website API"
    VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_PATH: str = "app/static/uploads"
    
    class Config:
        env_file = ".env"

settings = Settings()
```

##  Validação

### Tests de Environment
```python
# tests/test_environment.py
import pytest
from app.main import app
from app.config import settings

def test_environment_variables():
    """Verificar se variáveis de ambiente estão configuradas"""
    assert settings.DATABASE_URL is not None
    assert settings.SECRET_KEY != "your-secret-key-here"

def test_app_creation():
    """Verificar se app FastAPI é criada corretamente"""
    assert app.title == "Rental Website API"
    assert app.version == "1.0.0"

@pytest.mark.asyncio
async def test_health_endpoint():
    """Test health check endpoint"""
    from fastapi.testclient import TestClient
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
```

### Comandos de Verificação
```bash
# Verificar Python version
python --version  # Should be 3.11+

# Instalar dependências
pip install -r requirements.txt

# Executar tests
pytest tests/

# Iniciar servidor desenvolvimento
uvicorn app.main:app --reload --port 8000

# Verificar API docs
curl http://localhost:8000/api/v1/docs
```

##  Próximas Tasks

- **TASK-002**: Database Models (SQLAlchemy)
- **TASK-003**: Basic FastAPI Endpoints

##  Notas de Implementação

- Usar Python 3.11+ para async performance
- PostgreSQL asyncpg driver para melhor performance
- Estrutura modular para facilitar manutenção
- Environment variables para configuração flexível
- Docker para consistência entre desenvolvimento e produção
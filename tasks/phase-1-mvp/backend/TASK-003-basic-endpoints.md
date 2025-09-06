# TASK-003: Basic FastAPI Endpoints

**Fase**: Phase 1 MVP  
**Módulo**: Backend  
**Prioridade**: P0 (Critical)  
**Estimativa**: 8h  
**Status**: TODO  

---

## 📋 Descrição

Implementar endpoints básicos da API FastAPI para operações CRUD de propriedades, incluindo schemas Pydantic, handlers de erro, documentação automática e validações brasileiras.

##  Critérios de Aceite

- [ ] Schemas Pydantic para validação de dados
- [ ] Endpoints CRUD para propriedades (`/api/v1/properties/`)
- [ ] Endpoint de listagem com filtros e paginação
- [ ] Endpoint de busca textual
- [ ] Validações brasileiras (CPF, CEP, estados)
- [ ] Handler de erros padronizado
- [ ] Documentação OpenAPI/Swagger funcional
- [ ] Response models consistentes
- [ ] Logging estruturado para debugging
- [ ] Tests de integração para todos os endpoints

## 📦 Dependências

- **TASK-001**: Environment Setup (required)
- **TASK-002**: Database Models (required)

##  Recursos Necessários

- **Schema Reference**: [SISTEMA_CONTRATOS.md](../../SISTEMA_CONTRATOS.md) - Estrutura JSON
- **API Examples**: [ARQUITETURA_REDESENHO_BRASILEIRO.md](../../ARQUITETURA_REDESENHO_BRASILEIRO.md) - Seção "Schemas Pydantic"

##  Arquivos a Criar

```
app/
├── schemas/
│   ├── __init__.py
│   ├── property.py      # Schemas propriedades
│   ├── common.py        # Schemas comuns (paginação, etc)
│   └── responses.py     # Response models padronizados
├── api/
│   ├── __init__.py
│   ├── v1/
│   │   ├── __init__.py
│   │   ├── api.py       # Router principal
│   │   └── endpoints/
│   │       ├── __init__.py
│   │       └── properties.py    # Endpoints propriedades
├── utils/
│   ├── __init__.py
│   ├── validators.py    # Validadores brasileiros
│   └── responses.py     # Response helpers
└── middleware/
    ├── __init__.py
    └── error_handler.py # Global error handling
```

## 🛠️ Implementação

### Step 1: Schemas Pydantic
```python
# app/schemas/property.py
from pydantic import BaseModel, validator, Field
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime

class PropertyBase(BaseModel):
    numero_unidade: str = Field(..., min_length=1, max_length=10, description="Número da unidade")
    endereco_completo: str = Field(..., min_length=10, description="Endereço completo")
    bairro: str = Field(..., min_length=2, max_length=100)
    cidade: str = Field(..., min_length=2, max_length=100)
    estado: str = Field(..., min_length=2, max_length=2)
    cep: str = Field(..., regex=r'^\d{5}-\d{3}$', description="CEP no formato 12345-678")
    tipo_imovel: str = Field(default="condomínio residencial", max_length=100)
    descricao_completa: str = Field(..., min_length=50, description="Descrição detalhada")
    descricao_mobilia: Optional[str] = None
    
    # Características
    quartos: int = Field(default=1, ge=1, le=10)
    banheiros: int = Field(default=1, ge=1, le=10)
    area_m2: Optional[float] = Field(None, gt=0, le=1000)
    mobiliado: bool = True
    permite_pets: bool = False
    vaga_garagem: bool = False
    
    # Valores
    valor_aluguel: float = Field(..., gt=0, description="Valor do aluguel mensal")
    valor_condominio: Optional[float] = Field(None, ge=0)
    valor_iptu: Optional[float] = Field(None, ge=0)
    dia_vencimento_sugerido: int = Field(default=10, ge=1, le=31)

    @validator('cep')
    def validate_cep(cls, v):
        """Validar formato do CEP brasileiro"""
        if not v:
            raise ValueError('CEP é obrigatório')
        # Remove caracteres não numéricos
        digits_only = ''.join(filter(str.isdigit, v))
        if len(digits_only) != 8:
            raise ValueError('CEP deve ter 8 dígitos')
        return f"{digits_only[:5]}-{digits_only[5:]}"

    @validator('estado')
    def validate_estado(cls, v):
        """Validar estados brasileiros"""
        estados_validos = [
            'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 
            'MA', 'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 
            'RJ', 'RN', 'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
        ]
        if v.upper() not in estados_validos:
            raise ValueError(f'Estado inválido. Válidos: {", ".join(estados_validos)}')
        return v.upper()

class PropertyCreate(PropertyBase):
    """Schema para criação de propriedade"""
    proprietario_id: UUID = Field(..., description="ID do proprietário")

class PropertyUpdate(BaseModel):
    """Schema para atualização de propriedade (campos opcionais)"""
    numero_unidade: Optional[str] = None
    endereco_completo: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    descricao_completa: Optional[str] = None
    descricao_mobilia: Optional[str] = None
    quartos: Optional[int] = None
    banheiros: Optional[int] = None
    area_m2: Optional[float] = None
    mobiliado: Optional[bool] = None
    permite_pets: Optional[bool] = None
    vaga_garagem: Optional[bool] = None
    valor_aluguel: Optional[float] = None
    valor_condominio: Optional[float] = None
    valor_iptu: Optional[float] = None
    disponivel: Optional[bool] = None
    destacado: Optional[bool] = None

class PropertyResponse(PropertyBase):
    """Schema para resposta da API"""
    id: UUID
    proprietario_id: UUID
    disponivel: bool
    destacado: bool
    fotos: List[Dict[str, Any]] = []
    videos: List[Dict[str, Any]] = []
    documentos: List[Dict[str, Any]] = []
    created_at: datetime
    updated_at: Optional[datetime]
    
    # Campos calculados
    valor_caucao: float
    valor_caucao_50_pct: float

    class Config:
        from_attributes = True
```

### Step 2: Common Schemas
```python
# app/schemas/common.py
from pydantic import BaseModel, Field
from typing import List, Optional, Any, Generic, TypeVar

DataT = TypeVar('DataT')

class PaginationParams(BaseModel):
    """Parâmetros de paginação"""
    page: int = Field(default=1, ge=1)
    per_page: int = Field(default=20, ge=1, le=100)
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.per_page

class PropertyFilters(BaseModel):
    """Filtros para busca de propriedades"""
    cidade: Optional[str] = None
    bairro: Optional[str] = None
    valor_min: Optional[float] = Field(None, ge=0)
    valor_max: Optional[float] = Field(None, ge=0)
    quartos: Optional[int] = Field(None, ge=1)
    mobiliado: Optional[bool] = None
    permite_pets: Optional[bool] = None
    vaga_garagem: Optional[bool] = None
    disponivel: bool = True

class PaginatedResponse(BaseModel, Generic[DataT]):
    """Response paginado genérico"""
    items: List[DataT]
    total: int
    page: int
    per_page: int
    has_next: bool
    has_prev: bool
    
class ApiResponse(BaseModel, Generic[DataT]):
    """Response padronizado da API"""
    success: bool = True
    data: Optional[DataT] = None
    message: Optional[str] = None
    errors: Optional[List[str]] = None

class ErrorResponse(BaseModel):
    """Response de erro"""
    success: bool = False
    message: str
    errors: Optional[List[str]] = None
    code: Optional[str] = None
```

### Step 3: Properties Endpoints
```python
# app/api/v1/endpoints/properties.py
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from uuid import UUID

from app.database import get_db
from app.models.property import Property
from app.schemas.property import PropertyCreate, PropertyUpdate, PropertyResponse
from app.schemas.common import PaginationParams, PropertyFilters, PaginatedResponse, ApiResponse
from app.services.property_service import PropertyService
from app.utils.responses import create_response

router = APIRouter()

@router.get("/", response_model=PaginatedResponse[PropertyResponse])
async def list_properties(
    pagination: PaginationParams = Depends(),
    filters: PropertyFilters = Depends(),
    db: Session = Depends(get_db)
):
    """
    Listar propriedades com filtros e paginação
    
    - **page**: Página (padrão: 1)
    - **per_page**: Itens por página (padrão: 20, máx: 100)
    - **cidade**: Filtrar por cidade
    - **bairro**: Filtrar por bairro  
    - **valor_min**: Valor mínimo do aluguel
    - **valor_max**: Valor máximo do aluguel
    - **quartos**: Número mínimo de quartos
    - **mobiliado**: Propriedade mobiliada (true/false)
    - **permite_pets**: Permite pets (true/false)
    - **vaga_garagem**: Tem vaga de garagem (true/false)
    """
    service = PropertyService(db)
    
    result = service.get_properties(
        skip=pagination.offset,
        limit=pagination.per_page,
        filters=filters.dict(exclude_none=True)
    )
    
    return PaginatedResponse(
        items=[PropertyResponse.from_orm(prop) for prop in result['properties']],
        total=result['total'],
        page=result['page'],
        per_page=result['per_page'],
        has_next=result['has_next'],
        has_prev=result['has_prev']
    )

@router.get("/search", response_model=PaginatedResponse[PropertyResponse])
async def search_properties(
    q: str = Query(..., description="Termo de busca"),
    pagination: PaginationParams = Depends(),
    filters: PropertyFilters = Depends(),
    db: Session = Depends(get_db)
):
    """
    Busca textual em propriedades
    
    Busca por termo em: endereço, bairro, cidade, descrição
    """
    if len(q.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Termo de busca deve ter pelo menos 2 caracteres"
        )
    
    service = PropertyService(db)
    
    result = service.search_properties(
        query=q.strip(),
        filters=filters.dict(exclude_none=True),
        skip=pagination.offset,
        limit=pagination.per_page
    )
    
    return PaginatedResponse(
        items=[PropertyResponse.from_orm(prop) for prop in result['properties']],
        total=result['total'],
        page=result['page'],
        per_page=result['per_page'],
        has_next=result['has_next'],
        has_prev=result['has_prev']
    )

@router.get("/{property_id}", response_model=ApiResponse[PropertyResponse])
async def get_property(
    property_id: UUID,
    db: Session = Depends(get_db)
):
    """Obter propriedade por ID"""
    service = PropertyService(db)
    
    property = service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Propriedade não encontrada"
        )
    
    return create_response(
        data=PropertyResponse.from_orm(property),
        message="Propriedade encontrada com sucesso"
    )

@router.post("/", response_model=ApiResponse[PropertyResponse], status_code=status.HTTP_201_CREATED)
async def create_property(
    property_data: PropertyCreate,
    db: Session = Depends(get_db)
):
    """Criar nova propriedade"""
    service = PropertyService(db)
    
    try:
        property = service.create_property(property_data)
        return create_response(
            data=PropertyResponse.from_orm(property),
            message="Propriedade criada com sucesso"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.put("/{property_id}", response_model=ApiResponse[PropertyResponse])
async def update_property(
    property_id: UUID,
    property_data: PropertyUpdate,
    db: Session = Depends(get_db)
):
    """Atualizar propriedade existente"""
    service = PropertyService(db)
    
    property = service.update_property(property_id, property_data)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Propriedade não encontrada"
        )
    
    return create_response(
        data=PropertyResponse.from_orm(property),
        message="Propriedade atualizada com sucesso"
    )

@router.delete("/{property_id}", response_model=ApiResponse[None])
async def delete_property(
    property_id: UUID,
    db: Session = Depends(get_db)
):
    """Deletar propriedade"""
    service = PropertyService(db)
    
    success = service.delete_property(property_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Propriedade não encontrada"
        )
    
    return create_response(
        message="Propriedade deletada com sucesso"
    )

@router.get("/{property_id}/available", response_model=ApiResponse[bool])
async def check_availability(
    property_id: UUID,
    db: Session = Depends(get_db)
):
    """Verificar se propriedade está disponível"""
    service = PropertyService(db)
    
    property = service.get_property_by_id(property_id)
    if not property:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Propriedade não encontrada"
        )
    
    return create_response(
        data=property.disponivel,
        message=f"Propriedade {'disponível' if property.disponivel else 'indisponível'}"
    )
```

### Step 4: Response Utilities
```python
# app/utils/responses.py
from typing import Any, Optional, List
from app.schemas.common import ApiResponse

def create_response(
    data: Any = None,
    message: Optional[str] = None,
    success: bool = True
) -> ApiResponse:
    """Criar response padronizado"""
    return ApiResponse(
        success=success,
        data=data,
        message=message
    )

def create_error_response(
    message: str,
    errors: Optional[List[str]] = None,
    code: Optional[str] = None
) -> ApiResponse:
    """Criar response de erro"""
    return ApiResponse(
        success=False,
        message=message,
        errors=errors or []
    )
```

### Step 5: API Router Configuration
```python
# app/api/v1/api.py
from fastapi import APIRouter
from app.api.v1.endpoints import properties

api_router = APIRouter()

api_router.include_router(
    properties.router, 
    prefix="/properties", 
    tags=["properties"]
)

# app/main.py - adicionar as rotas
from app.api.v1.api import api_router

app.include_router(api_router, prefix="/api/v1")
```

##  Validação

### Tests dos Endpoints
```python
# tests/test_properties_api.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_list_properties():
    """Test listar propriedades"""
    response = client.get("/api/v1/properties/")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data

def test_get_property_not_found():
    """Test propriedade não encontrada"""
    fake_uuid = "123e4567-e89b-12d3-a456-426614174000"
    response = client.get(f"/api/v1/properties/{fake_uuid}")
    assert response.status_code == 404

def test_create_property_validation():
    """Test validação na criação"""
    invalid_data = {
        "numero_unidade": "",  # Invalid
        "endereco_completo": "Test",  # Too short
        "valor_aluguel": -100  # Invalid
    }
    response = client.post("/api/v1/properties/", json=invalid_data)
    assert response.status_code == 422  # Validation error

def test_search_properties():
    """Test busca de propriedades"""
    response = client.get("/api/v1/properties/search?q=apartamento")
    assert response.status_code == 200

def test_search_properties_short_term():
    """Test busca com termo muito curto"""
    response = client.get("/api/v1/properties/search?q=a")
    assert response.status_code == 400
```

### Comandos de Verificação
```bash
# Iniciar servidor
uvicorn app.main:app --reload --port 8000

# Testar endpoints
curl "http://localhost:8000/api/v1/properties/" | jq
curl "http://localhost:8000/api/v1/properties/search?q=apartamento" | jq

# Verificar documentação
open http://localhost:8000/api/v1/docs

# Executar tests
pytest tests/test_properties_api.py -v
```

##  Próximas Tasks

- **TASK-004**: File Upload System
- **TASK-005**: PDF Generation Service
- **TASK-006**: Brazilian APIs Integration

##  Notas de Implementação

- Usar Response models para consistência
- Validação rigorosa de dados brasileiros
- Paginação obrigatória para performance
- Error handling padronizado
- Logging para debugging e auditoria
- Documentation strings para Swagger/OpenAPI
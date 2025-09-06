# Arquitetura Redesenhada - React + FastAPI + Hosting Tradicional Brasileiro

**Projeto**: Platform de Locação Residencial - Hosting Tradicional  
**Data**: 2025-09-04  
**Versão**: 2.0 (Redesenhada)  
**Stack**: React + Python FastAPI + PostgreSQL + Hosting VPS Brasileiro  

---

## 🏗️ Visão Geral da Nova Arquitetura

### Padrão Arquitetural Redesenhado
```
React SPA (Build estático) ↔ Python FastAPI ↔ PostgreSQL Local
                         ↓
              Nginx (Proxy + Static Files + SSL)
                         ↓  
              Hosting VPS Brasileiro (Locaweb/Hostgator)
                         ↓
              APIs Externas (CEP/CPF via requests)
```

### Mudanças Principais da Arquitetura
```
 Next.js SSR      →  React SPA + SEO optimization
 Node.js/Fastify  →  Python FastAPI
 AWS S3/CloudFront →  Local filesystem + Nginx
 Vercel deploy    →  VPS tradicional FTP/SSH
 Cloud monitoring →  Server-based logs
```

### Vantagens da Nova Abordagem
-  **Redução de Custos**: 40-60% menor vs hosting em cloud
-  **Suporte em Português**: Provedores brasileiros com suporte local
-  **Deployment Simples**: FTP/cPanel familiar aos desenvolvedores brasileiros
-  **Compliance Local**: Dados residem no Brasil automaticamente
-  **Custos Previsíveis**: Taxa fixa mensal sem surpresas
-  **Stack Familiar**: Python + React populares no mercado brasileiro

---

## 🎨 Arquitetura Frontend - React Puro

### Stack Frontend Escolhida: **Create React App + TypeScript**

**Justificativa da Escolha**:
-  **Simplicidade**: Setup padrão sem configuração complexa
-  **Compatibilidade**: Build estático funciona em qualquer hosting
-  **SEO-friendly**: Meta tags dinâmicas + sitemap para indexação
-  **Performance**: Bundle optimization para hosting tradicional
-  **Deploy**: Simples upload de pasta build via FTP

### Estrutura do Projeto React
```typescript
rental-website-frontend/
├── public/
│   ├── index.html             # Template principal
│   ├── robots.txt             # SEO
│   ├── sitemap.xml           # SEO dinâmico
│   └── favicon.ico
├── src/
│   ├── components/           # Componentes reutilizáveis
│   │   ├── ui/              # Componentes base (Button, Input)
│   │   │   ├── Button/
│   │   │   │   ├── index.tsx
│   │   │   │   └── Button.module.css
│   │   │   ├── Input/
│   │   │   ├── Modal/
│   │   │   └── Loading/
│   │   ├── forms/           # Formulários especializados
│   │   │   ├── PropertyForm/
│   │   │   ├── TenantForm/
│   │   │   └── ContactForm/
│   │   ├── property/        # Componentes de propriedades
│   │   │   ├── PropertyCard/
│   │   │   ├── PropertyGallery/
│   │   │   ├── PropertyFilters/
│   │   │   └── PropertyDetails/
│   │   ├── contract/        # Componentes de contrato
│   │   │   ├── ContractForm/
│   │   │   ├── ContractPreview/
│   │   │   └── ContractStatus/
│   │   └── admin/           # Componentes admin
│   │       ├── Dashboard/
│   │       ├── PropertyTable/
│   │       └── UserManagement/
│   ├── pages/               # Páginas principais
│   │   ├── Home/            # Página inicial com busca
│   │   ├── Properties/      # Listagem de imóveis
│   │   ├── PropertyDetail/  # Detalhes do imóvel
│   │   ├── Contract/        # Geração de contrato
│   │   ├── Admin/          # Painel administrativo
│   │   └── NotFound/
│   ├── services/            # Integração com API
│   │   ├── api.ts          # Cliente HTTP (axios)
│   │   ├── propertyService.ts
│   │   ├── contractService.ts
│   │   ├── uploadService.ts
│   │   └── authService.ts
│   ├── store/               # Estado global
│   │   ├── propertyStore.ts # Zustand store
│   │   ├── contractStore.ts
│   │   ├── authStore.ts
│   │   └── uiStore.ts
│   ├── utils/               # Utilitários
│   │   ├── brazilian.ts     # Validações BR (CPF, CEP)
│   │   ├── formatters.ts    # Formatação moeda/data
│   │   ├── validators.ts    # Validações de form
│   │   └── constants.ts
│   ├── hooks/               # Custom hooks
│   │   ├── useApi.ts
│   │   ├── useDebounce.ts
│   │   ├── useLocalStorage.ts
│   │   └── useBrazilianData.ts
│   ├── styles/              # Estilos globais
│   │   ├── globals.css
│   │   ├── variables.css    # CSS custom properties
│   │   └── responsive.css
│   ├── App.tsx              # Componente principal
│   ├── index.tsx           # Entry point
│   └── routes.tsx          # Configuração rotas
├── package.json
├── tsconfig.json
└── .env.example
```

### Gerenciamento de Estado: **Zustand (Leve e Simples)**

**Justificativa**: Redux muito verboso, Context API limitado, Zustand perfeito para projeto médio.

```typescript
// store/propertyStore.ts
import { create } from 'zustand';
import { devtools } from 'zustand/middleware';

interface PropertyState {
  properties: Property[];
  selectedProperty: Property | null;
  filters: PropertyFilters;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  setProperties: (properties: Property[]) => void;
  selectProperty: (property: Property) => void;
  updateFilters: (filters: Partial<PropertyFilters>) => void;
  clearFilters: () => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
}

const usePropertyStore = create<PropertyState>()(
  devtools(
    (set, get) => ({
      properties: [],
      selectedProperty: null,
      filters: {
        cidade: '',
        bairro: '',
        valorMin: 0,
        valorMax: 10000,
        quartos: 0,
        mobiliado: undefined,
        permitePets: undefined
      },
      isLoading: false,
      error: null,

      setProperties: (properties) => 
        set({ properties, error: null }),
      
      selectProperty: (property) => 
        set({ selectedProperty: property }),
      
      updateFilters: (newFilters) => 
        set((state) => ({
          filters: { ...state.filters, ...newFilters }
        })),
      
      clearFilters: () => 
        set({
          filters: {
            cidade: '',
            bairro: '',
            valorMin: 0,
            valorMax: 10000,
            quartos: 0,
            mobiliado: undefined,
            permitePets: undefined
          }
        }),

      setLoading: (isLoading) => set({ isLoading }),
      setError: (error) => set({ error, isLoading: false })
    }),
    { name: 'property-store' }
  )
);

export default usePropertyStore;
```

### Roteamento: **React Router DOM v6**

```typescript
// routes.tsx
import { Routes, Route, Navigate } from 'react-router-dom';
import { Suspense, lazy } from 'react';
import LoadingSpinner from './components/ui/Loading';

// Lazy loading para otimização
const Home = lazy(() => import('./pages/Home'));
const Properties = lazy(() => import('./pages/Properties'));
const PropertyDetail = lazy(() => import('./pages/PropertyDetail'));
const Contract = lazy(() => import('./pages/Contract'));
const Admin = lazy(() => import('./pages/Admin'));

function AppRoutes() {
  return (
    <Suspense fallback={<LoadingSpinner />}>
      <Routes>
        {/* Rotas públicas */}
        <Route path="/" element={<Home />} />
        <Route path="/imoveis" element={<Properties />} />
        <Route path="/imovel/:id" element={<PropertyDetail />} />
        <Route path="/imovel/:id/contrato" element={<Contract />} />
        
        {/* Rotas administrativas */}
        <Route 
          path="/admin/*" 
          element={
            <RequireAuth>
              <Admin />
            </RequireAuth>
          } 
        />
        
        {/* 404 */}
        <Route path="/404" element={<NotFound />} />
        <Route path="*" element={<Navigate to="/404" replace />} />
      </Routes>
    </Suspense>
  );
}
```

### Integração com API Backend

```typescript
// services/api.ts
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 30000, // 30 segundos para uploads
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor para token JWT
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Interceptor para tratamento de erros
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// services/propertyService.ts
interface PropertyFilters {
  cidade?: string;
  bairro?: string;
  valorMin?: number;
  valorMax?: number;
  quartos?: number;
  mobiliado?: boolean;
  permitePets?: boolean;
}

class PropertyService {
  async getProperties(filters: PropertyFilters = {}) {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        params.append(key, value.toString());
      }
    });

    const response = await api.get(`/properties?${params}`);
    return response.data;
  }

  async getPropertyById(id: string) {
    const response = await api.get(`/properties/${id}`);
    return response.data;
  }

  async createProperty(propertyData: FormData) {
    const response = await api.post('/admin/properties', propertyData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  }

  async updateProperty(id: string, propertyData: FormData) {
    const response = await api.put(`/admin/properties/${id}`, propertyData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  }

  async deleteProperty(id: string) {
    await api.delete(`/admin/properties/${id}`);
  }

  async searchProperties(query: string, filters: PropertyFilters = {}) {
    const response = await api.get('/properties/search', {
      params: { q: query, ...filters }
    });
    return response.data;
  }
}

export default new PropertyService();
```

### Build e Deploy para Hosting Tradicional

```json
// package.json - Scripts otimizados
{
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build && npm run build:sitemap",
    "build:sitemap": "node scripts/generate-sitemap.js",
    "build:analyze": "npm run build && npx bundle-analyzer build/static/js/*.js",
    "deploy": "npm run build && node scripts/deploy-ftp.js",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  }
}
```

```javascript
// scripts/deploy-ftp.js - Deploy automático via FTP
const FTP = require('basic-ftp');
const path = require('path');
require('dotenv').config();

async function deployToFTP() {
  const client = new FTP.Client();
  
  try {
    console.log(' Conectando ao servidor FTP...');
    await client.access({
      host: process.env.FTP_HOST,
      user: process.env.FTP_USER,
      password: process.env.FTP_PASSWORD,
      secure: true
    });

    console.log(' Removendo arquivos antigos...');
    await client.clearWorkingDir();

    console.log(' Uploading arquivos do build...');
    await client.uploadFromDir(path.join(__dirname, '../build'));

    console.log(' Deploy concluído com sucesso!');
  } catch (error) {
    console.error(' Erro no deploy:', error);
    process.exit(1);
  } finally {
    client.close();
  }
}

deployToFTP();
```

---

## ⚙️ Arquitetura Backend - Python FastAPI

### Stack Backend: **Python 3.11 + FastAPI + SQLAlchemy**

**Justificativa da Escolha**:
-  **Performance**: FastAPI é uma das frameworks mais rápidas para Python
-  **Documentação Automática**: Swagger/OpenAPI gerado automaticamente
-  **Type Safety**: Validação automática com Pydantic
-  **Async Support**: Operações assíncronas nativas
-  **Python Ecosystem**: Vasto ecossistema para PDFs, imagens, etc.

### Estrutura do Projeto Python
```python
rental-website-backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app principal
│   ├── config.py           # Configurações e environment
│   ├── database.py         # Conexão PostgreSQL
│   ├── dependencies.py     # Dependências comuns
│   ├── api/                # Endpoints da API
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── api.py      # Router principal
│   │   │   └── endpoints/
│   │   │       ├── properties.py    # CRUD propriedades
│   │   │       ├── contracts.py     # Geração contratos
│   │   │       ├── admin.py         # Painel admin
│   │   │       ├── upload.py        # Upload arquivos
│   │   │       ├── auth.py          # Autenticação
│   │   │       └── brazilian.py     # APIs brasileiras
│   ├── models/             # Modelos SQLAlchemy
│   │   ├── __init__.py
│   │   ├── property.py     # Modelo propriedades
│   │   ├── contract.py     # Modelo contratos
│   │   ├── owner.py        # Modelo proprietários
│   │   ├── user.py         # Modelo usuários
│   │   └── file.py         # Modelo arquivos
│   ├── schemas/            # Pydantic schemas
│   │   ├── __init__.py
│   │   ├── property.py     # Schemas propriedades
│   │   ├── contract.py     # Schemas contratos
│   │   ├── user.py         # Schemas usuários
│   │   └── common.py       # Schemas comuns
│   ├── services/           # Lógica de negócio
│   │   ├── __init__.py
│   │   ├── property_service.py
│   │   ├── contract_service.py
│   │   ├── pdf_service.py
│   │   ├── file_service.py
│   │   ├── email_service.py
│   │   └── brazilian_service.py
│   ├── utils/              # Utilitários
│   │   ├── __init__.py
│   │   ├── security.py     # JWT, hash passwords
│   │   ├── validators.py   # Validadores brasileiros
│   │   ├── formatters.py   # Formatações
│   │   ├── file_handler.py # Manipulação arquivos
│   │   └── pdf_generator.py # Geração PDFs
│   ├── middleware/         # Middlewares personalizados
│   │   ├── __init__.py
│   │   ├── cors.py
│   │   ├── auth.py
│   │   └── logging.py
│   └── static/             # Arquivos estáticos
│       ├── uploads/        # Upload de arquivos
│       │   ├── properties/ # Fotos/vídeos propriedades
│       │   ├── contracts/  # PDFs contratos
│       │   └── documents/  # Documentos diversos
│       └── templates/      # Templates PDF
├── tests/                  # Testes
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_properties.py
│   ├── test_contracts.py
│   └── test_auth.py
├── scripts/               # Scripts utilitários
│   ├── init_db.py        # Inicializar banco
│   ├── migrate.py        # Migrações
│   └── seed_data.py      # Dados de exemplo
├── requirements.txt       # Dependências Python
├── requirements-dev.txt   # Dependências desenvolvimento
├── alembic.ini           # Configuração migrações
├── docker-compose.yml    # Desenvolvimento local
├── Dockerfile
└── .env.example
```

### Configuração Principal FastAPI

```python
# app/main.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import time

from .config import settings
from .database import engine, Base
from .api.v1.api import api_router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciar ciclo de vida da aplicação"""
    logger.info(" Iniciando aplicação...")
    
    # Criar tabelas se não existirem
    Base.metadata.create_all(bind=engine)
    
    yield
    
    logger.info("🛑 Encerrando aplicação...")

# Criar instância FastAPI
app = FastAPI(
    title="Rental Website API",
    description="API para plataforma de aluguel de apartamentos",
    version="1.0.0",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    lifespan=lifespan
)

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware de compressão
app.add_middleware(GZipMiddleware, minimum_size=1000)

# Middleware de logging de requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(
        f"{request.method} {request.url} - "
        f"Status: {response.status_code} - "
        f"Time: {process_time:.3f}s"
    )
    
    return response

# Servir arquivos estáticos
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Incluir rotas da API
app.include_router(api_router, prefix="/api/v1")

# Health check
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API está funcionando"}

# Handler de exceções global
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Erro não tratado: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Erro interno do servidor"}
    )
```

### Modelos SQLAlchemy

```python
# app/models/property.py
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from ..database import Base

class Property(Base):
    __tablename__ = "apartamentos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    proprietario_id = Column(UUID(as_uuid=True), ForeignKey("proprietarios.id"))
    numero_unidade = Column(String(10), nullable=False)
    endereco_completo = Column(Text, nullable=False)
    bairro = Column(String(100))
    cidade = Column(String(100))
    estado = Column(String(2))
    cep = Column(String(9))
    tipo_imovel = Column(String(100), default="condomínio residencial")
    
    # Descrições
    descricao_completa = Column(Text, nullable=False)
    descricao_mobilia = Column(Text)
    
    # Características
    quartos = Column(Integer, default=1)
    banheiros = Column(Integer, default=1)
    area_m2 = Column(Float)
    mobiliado = Column(Boolean, default=True)
    permite_pets = Column(Boolean, default=False)
    vaga_garagem = Column(Boolean, default=False)
    
    # Valores
    valor_aluguel = Column(Float, nullable=False)
    valor_condominio = Column(Float)
    valor_iptu = Column(Float)
    dia_vencimento_sugerido = Column(Integer, default=10)
    
    # Status
    disponivel = Column(Boolean, default=True)
    destacado = Column(Boolean, default=False)
    
    # Mídia (JSONB para flexibilidade)
    fotos = Column(JSONB, default=lambda: [])
    videos = Column(JSONB, default=lambda: [])
    documentos = Column(JSONB, default=lambda: [])
    
    # Timestamps
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    updated_by = Column(UUID(as_uuid=True))
    
    # Relacionamentos
    proprietario = relationship("Owner", back_populates="propriedades")
    contratos = relationship("Contract", back_populates="apartamento")

    def __repr__(self):
        return f"<Property(id={self.id}, unidade={self.numero_unidade})>"

# app/models/contract.py
class Contract(Base):
    __tablename__ = "contratos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    numero_contrato = Column(String(50), unique=True, nullable=False)
    apartamento_id = Column(UUID(as_uuid=True), ForeignKey("apartamentos.id"))
    
    # Dados do locatário em JSONB
    locatario_dados = Column(JSONB, nullable=False)
    
    # Datas
    data_inicio = Column(TIMESTAMP(timezone=True), nullable=False)
    data_fim = Column(TIMESTAMP(timezone=True), nullable=False)
    data_assinatura = Column(TIMESTAMP(timezone=True))
    
    # Valores
    valor_aluguel = Column(Float, nullable=False)
    valor_caucao = Column(Float, nullable=False)
    dia_vencimento = Column(Integer, nullable=False)
    
    # Status e documentos
    status = Column(
        String(50), 
        default="gerado",
        nullable=False
    )
    pdf_path = Column(String(500))
    pdf_assinado_path = Column(String(500))
    hash_documento = Column(String(255))
    assinado_digitalmente = Column(Boolean, default=False)
    
    # Observações
    observacoes = Column(Text)
    clausulas_especiais = Column(Text)
    
    # Timestamps
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True))
    updated_by = Column(UUID(as_uuid=True))
    
    # Relacionamentos
    apartamento = relationship("Property", back_populates="contratos")

    def __repr__(self):
        return f"<Contract(id={self.id}, numero={self.numero_contrato})>"
```

### Schemas Pydantic

```python
# app/schemas/property.py
from pydantic import BaseModel, validator, Field
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime

class PropertyBase(BaseModel):
    numero_unidade: str = Field(..., min_length=1, max_length=10)
    endereco_completo: str = Field(..., min_length=10)
    bairro: str = Field(..., min_length=2, max_length=100)
    cidade: str = Field(..., min_length=2, max_length=100)
    estado: str = Field(..., min_length=2, max_length=2)
    cep: str = Field(..., regex=r'^\d{5}-\d{3}$')
    tipo_imovel: str = "condomínio residencial"
    descricao_completa: str = Field(..., min_length=50)
    descricao_mobilia: Optional[str] = None
    quartos: int = Field(default=1, ge=1)
    banheiros: int = Field(default=1, ge=1)
    area_m2: Optional[float] = Field(None, gt=0)
    mobiliado: bool = True
    permite_pets: bool = False
    vaga_garagem: bool = False
    valor_aluguel: float = Field(..., gt=0)
    valor_condominio: Optional[float] = Field(None, ge=0)
    valor_iptu: Optional[float] = Field(None, ge=0)
    dia_vencimento_sugerido: int = Field(default=10, ge=1, le=31)

    @validator('cep')
    def validate_cep(cls, v):
        if not v or len(v.replace('-', '').replace(' ', '')) != 8:
            raise ValueError('CEP deve ter 8 dígitos')
        return v

    @validator('estado')
    def validate_estado(cls, v):
        estados_validos = [
            'AC', 'AL', 'AP', 'AM', 'BA', 'CE', 'DF', 'ES', 'GO', 
            'MA', 'MT', 'MS', 'MG', 'PA', 'PB', 'PR', 'PE', 'PI', 
            'RJ', 'RN', 'RS', 'RO', 'RR', 'SC', 'SP', 'SE', 'TO'
        ]
        if v.upper() not in estados_validos:
            raise ValueError('Estado inválido')
        return v.upper()

class PropertyCreate(PropertyBase):
    proprietario_id: UUID
    fotos: Optional[List[str]] = []
    videos: Optional[List[str]] = []

class PropertyUpdate(PropertyBase):
    numero_unidade: Optional[str] = None
    endereco_completo: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    descricao_completa: Optional[str] = None
    valor_aluguel: Optional[float] = None
    disponivel: Optional[bool] = None

class PropertyInDB(PropertyBase):
    id: UUID
    proprietario_id: UUID
    disponivel: bool
    destacado: bool
    fotos: List[Dict[str, Any]]
    videos: List[Dict[str, Any]]
    documentos: List[Dict[str, Any]]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True

class PropertyResponse(PropertyInDB):
    """Schema para resposta da API"""
    pass

class PropertyListResponse(BaseModel):
    properties: List[PropertyResponse]
    total: int
    page: int
    per_page: int
    has_next: bool
    has_prev: bool
```

### Serviços de Negócio

```python
# app/services/property_service.py
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any
from uuid import UUID

from ..models.property import Property
from ..schemas.property import PropertyCreate, PropertyUpdate
from ..utils.file_handler import FileHandler

class PropertyService:
    def __init__(self, db: Session):
        self.db = db
        self.file_handler = FileHandler()

    def get_properties(
        self, 
        skip: int = 0, 
        limit: int = 20,
        filters: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Buscar propriedades com filtros"""
        query = self.db.query(Property).filter(Property.disponivel == True)
        
        if filters:
            # Filtro por cidade
            if filters.get('cidade'):
                query = query.filter(
                    Property.cidade.ilike(f"%{filters['cidade']}%")
                )
            
            # Filtro por bairro
            if filters.get('bairro'):
                query = query.filter(
                    Property.bairro.ilike(f"%{filters['bairro']}%")
                )
            
            # Filtro por valor
            if filters.get('valor_min'):
                query = query.filter(Property.valor_aluguel >= filters['valor_min'])
            if filters.get('valor_max'):
                query = query.filter(Property.valor_aluguel <= filters['valor_max'])
            
            # Filtro por quartos
            if filters.get('quartos'):
                query = query.filter(Property.quartos >= filters['quartos'])
            
            # Filtro por características
            if filters.get('mobiliado') is not None:
                query = query.filter(Property.mobiliado == filters['mobiliado'])
            if filters.get('permite_pets') is not None:
                query = query.filter(Property.permite_pets == filters['permite_pets'])
            if filters.get('vaga_garagem') is not None:
                query = query.filter(Property.vaga_garagem == filters['vaga_garagem'])

        # Total de resultados
        total = query.count()
        
        # Aplicar paginação
        properties = query.offset(skip).limit(limit).all()
        
        return {
            'properties': properties,
            'total': total,
            'page': (skip // limit) + 1,
            'per_page': limit,
            'has_next': skip + limit < total,
            'has_prev': skip > 0
        }

    def get_property_by_id(self, property_id: UUID) -> Optional[Property]:
        """Buscar propriedade por ID"""
        return self.db.query(Property).filter(Property.id == property_id).first()

    def create_property(self, property_data: PropertyCreate) -> Property:
        """Criar nova propriedade"""
        db_property = Property(**property_data.dict())
        
        self.db.add(db_property)
        self.db.commit()
        self.db.refresh(db_property)
        
        return db_property

    def update_property(
        self, 
        property_id: UUID, 
        property_data: PropertyUpdate
    ) -> Optional[Property]:
        """Atualizar propriedade"""
        db_property = self.get_property_by_id(property_id)
        if not db_property:
            return None

        update_data = property_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_property, field, value)

        self.db.commit()
        self.db.refresh(db_property)
        
        return db_property

    def delete_property(self, property_id: UUID) -> bool:
        """Deletar propriedade"""
        db_property = self.get_property_by_id(property_id)
        if not db_property:
            return False

        # Remover arquivos associados
        self.file_handler.remove_property_files(property_id)
        
        self.db.delete(db_property)
        self.db.commit()
        
        return True

    def search_properties(
        self, 
        query: str, 
        filters: Dict[str, Any] = None,
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Busca textual em propriedades"""
        base_query = self.db.query(Property).filter(Property.disponivel == True)
        
        if query:
            # Busca em múltiplos campos
            search_filter = or_(
                Property.endereco_completo.ilike(f"%{query}%"),
                Property.bairro.ilike(f"%{query}%"),
                Property.cidade.ilike(f"%{query}%"),
                Property.descricao_completa.ilike(f"%{query}%"),
                Property.descricao_mobilia.ilike(f"%{query}%")
            )
            base_query = base_query.filter(search_filter)
        
        # Aplicar filtros adicionais
        if filters:
            # ... aplicar filtros como no método get_properties
            pass
        
        # Ordenação por relevância (propriedades destacadas primeiro)
        base_query = base_query.order_by(
            Property.destacado.desc(),
            Property.created_at.desc()
        )
        
        total = base_query.count()
        properties = base_query.offset(skip).limit(limit).all()
        
        return {
            'properties': properties,
            'total': total,
            'page': (skip // limit) + 1,
            'per_page': limit,
            'has_next': skip + limit < total,
            'has_prev': skip > 0,
            'query': query
        }
```

### Geração de PDFs em Python

```python
# app/utils/pdf_generator.py
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from io import BytesIO
from typing import Dict, Any
import os
import hashlib

class PDFContractGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()

    def setup_custom_styles(self):
        """Configurar estilos personalizados"""
        # Estilo para título
        self.styles.add(ParagraphStyle(
            name='Title',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.black
        ))
        
        # Estilo para cláusulas
        self.styles.add(ParagraphStyle(
            name='Clause',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            alignment=TA_JUSTIFY,
            leftIndent=0,
            rightIndent=0
        ))
        
        # Estilo para assinaturas
        self.styles.add(ParagraphStyle(
            name='Signature',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_CENTER
        ))

    def generate_contract(
        self, 
        contract_data: Dict[str, Any], 
        output_path: str
    ) -> str:
        """Gerar PDF do contrato"""
        
        # Criar documento
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Construir conteúdo
        story = []
        
        # Título
        story.append(Paragraph("CONTRATO DE LOCAÇÃO RESIDENCIAL", self.styles['Title']))
        story.append(Spacer(1, 20))
        
        # Dados do locador
        locador_text = self._build_locador_section(contract_data)
        story.append(Paragraph(locador_text, self.styles['Clause']))
        
        # Dados do locatário  
        locatario_text = self._build_locatario_section(contract_data)
        story.append(Paragraph(locatario_text, self.styles['Clause']))
        
        # Objeto do contrato
        objeto_text = self._build_objeto_section(contract_data)
        story.append(Paragraph(objeto_text, self.styles['Clause']))
        
        # Parágrafo introdutório
        intro_text = ("Por este particular instrumento, as partes supra qualificadas "
                     "resolvem, de comum acordo e de livre e espontânea vontade, "
                     "firmar um Contrato de Locação Residencial, tendo por objeto o "
                     "imóvel declinado no preâmbulo, a reger-se pelas seguintes "
                     "cláusulas e condições:")
        story.append(Paragraph(intro_text, self.styles['Clause']))
        story.append(Spacer(1, 15))
        
        # Cláusulas do contrato
        clausulas = self._build_clausulas(contract_data)
        for clausula in clausulas:
            story.append(Paragraph(clausula, self.styles['Clause']))
            story.append(Spacer(1, 10))
        
        # Parágrafo de encerramento
        encerramento_text = self._build_encerramento_section(contract_data)
        story.append(Paragraph(encerramento_text, self.styles['Clause']))
        story.append(Spacer(1, 30))
        
        # Assinaturas
        assinaturas = self._build_assinaturas_section(contract_data)
        for assinatura in assinaturas:
            story.append(Paragraph(assinatura, self.styles['Signature']))
            story.append(Spacer(1, 10))
        
        # Gerar PDF
        doc.build(story)
        
        # Calcular hash do arquivo
        file_hash = self._calculate_file_hash(output_path)
        
        return file_hash

    def _build_locador_section(self, data: Dict[str, Any]) -> str:
        """Construir seção do locador"""
        proprietario = data['proprietario']
        return (
            f"<b>LOCADOR:</b> {proprietario['nome_completo']}, "
            f"{proprietario['nacionalidade']}, {proprietario['estado_civil']}, "
            f"{proprietario['profissao']}, inscrito no CPF sob o nº "
            f"{proprietario['cpf']}, domiciliado à {proprietario['endereco_completo']}, "
            f"na cidade de {proprietario['cidade']} – {proprietario['estado']}, "
            f"CEP {proprietario['cep']}."
        )

    def _build_locatario_section(self, data: Dict[str, Any]) -> str:
        """Construir seção do locatário"""
        locatario = data['locatario']
        return (
            f"<b>LOCATÁRIO(A):</b> {locatario['nome_completo']}, "
            f"{locatario['nacionalidade']}, {locatario['profissao']}, "
            f"residente a {locatario['endereco_completo']} "
            f"CEP {locatario['cep']} - {locatario['cidade']} - "
            f"{locatario['estado']} com telefone número {locatario['telefone']} "
            f"inscrito no CPF {locatario['cpf']}, e RG {locatario['rg']} "
            f"e email: {locatario['email']}."
        )

    def _build_objeto_section(self, data: Dict[str, Any]) -> str:
        """Construir seção do objeto"""
        apartamento = data['apartamento']
        return (
            f"<b>OBJETO:</b> A UNIDADE RESIDENCIAL SOB N. {apartamento['numero_unidade']} "
            f"do {apartamento['tipo_imovel']} edificado na "
            f"{apartamento['endereco_completo']}, {apartamento['bairro']}, "
            f"{apartamento['cidade']}/{apartamento['estado']}, "
            f"CEP {apartamento['cep']}, com suas benfeitorias e instalações."
        )

    def _build_clausulas(self, data: Dict[str, Any]) -> list:
        """Construir cláusulas do contrato"""
        contrato = data['contrato']
        apartamento = data['apartamento']
        proprietario = data['proprietario']
        
        clausulas = []
        
        # PRIMEIRA - Prazo
        clausulas.append(
            f"<b>PRIMEIRA:</b> O prazo da locação é de doze (12) meses, "
            f"iniciando-se no dia {contrato['data_inicio_formatada']} e "
            f"findando-se em {contrato['data_fim_formatada']}, "
            f"renovando-se automaticamente no silêncio das partes."
        )
        
        # SEGUNDA - Aluguel
        clausulas.append(
            f"<b>SEGUNDA:</b> O aluguel convencionado é de "
            f"R$ {apartamento['valor_aluguel']:.2f} "
            f"({contrato['valor_aluguel_extenso']}) mensais, "
            f"devendo ser pago até o dia {contrato['dia_vencimento']} do mês vincendo, "
            f"diretamente à {proprietario['nome_completo']}, ou a quem esta "
            f"indica na chave pix email {proprietario['pix_pagamento']}."
        )
        
        # Adicionar parágrafos da segunda cláusula
        caucao_50pct = apartamento['valor_aluguel'] / 2
        clausulas.append(
            f"<b>§ PRIMEIRO:</b> Juntamente com a assinatura deste será pago ao LOCADOR "
            f"a quantia de R$ {caucao_50pct:.2f} referente a 50% do caução "
            f"previsto neste contrato sendo que será somente válido com a "
            f"apresentação do comprovante da transferência."
        )
        
        # SÉTIMA - Mobília
        if apartamento.get('descricao_mobilia'):
            clausulas.append(
                f"<b>SÉTIMA:</b> O imóvel objeto deste, foi entregue ao(à) LOCATÁRIO(A) "
                f"com {apartamento['descricao_mobilia']}. Obriga-se o(a) LOCATÁRIO(A) "
                f"a devolvê-lo, uma vez finda a locação, nas mesmas condições em que "
                f"o recebeu, razão pela qual, no momento da restituição das chaves, "
                f"proceder-se-á a uma nova vistoria."
            )
        
        # DÉCIMA SÉTIMA - Caução
        clausulas.append(
            f"<b>DÉCIMA SÉTIMA:</b> Como forma de garantia contratual e estado de "
            f"conservação do imóvel será pago em mãos do locador, servindo este "
            f"como recibo, a quantia caução de R$ {apartamento['valor_aluguel']:.2f}. "
            f"Ao fim do contrato, em se cumprindo todas as cláusulas, "
            f"a quantia será devolvida ao locatário."
        )
        
        return clausulas

    def _build_encerramento_section(self, data: Dict[str, Any]) -> str:
        """Construir seção de encerramento"""
        contrato = data['contrato']
        return (
            "E por estarem assim justas e contratadas, assinam o presente, "
            "em duas (02) vias, de igual teor e forma, na presença das "
            "testemunhas retro, para que surta seus legais e jurídicos efeitos, "
            "obrigando-se por si, seus herdeiros e/ou sucessores, ao fiel "
            "cumprimento de todas as suas cláusulas e condições.<br/><br/>"
            f"{contrato['cidade_assinatura']}, {contrato['data_assinatura_formatada']}."
        )

    def _build_assinaturas_section(self, data: Dict[str, Any]) -> list:
        """Construir seção de assinaturas"""
        return [
            "............................................<br/>Locador",
            "..............................................<br/>Locatário 01",
            ".............................................<br/>............................................."
        ]

    def _calculate_file_hash(self, file_path: str) -> str:
        """Calcular hash MD5 do arquivo"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
```

---

## 🗄️ Database Local PostgreSQL

### Setup PostgreSQL no Servidor VPS

```bash
# Script de instalação PostgreSQL no Ubuntu/Debian
#!/bin/bash

# Instalar PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib python3-psycopg2

# Configurar usuário PostgreSQL
sudo -u postgres createuser --createdb --pwprompt rental_user
sudo -u postgres createdb rental_website_db

# Configurar acesso remoto (se necessário)
sudo nano /etc/postgresql/14/main/postgresql.conf
# Alterar: listen_addresses = 'localhost'

sudo nano /etc/postgresql/14/main/pg_hba.conf  
# Adicionar: host rental_website_db rental_user 127.0.0.1/32 md5

# Reiniciar PostgreSQL
sudo systemctl restart postgresql
```

### Estratégia de Backup

```python
# scripts/backup_database.py
import subprocess
import datetime
import os
from pathlib import Path

class DatabaseBackup:
    def __init__(self):
        self.db_name = os.getenv('DB_NAME', 'rental_website_db')
        self.db_user = os.getenv('DB_USER', 'rental_user')
        self.backup_dir = Path('/var/backups/rental-website')
        self.backup_dir.mkdir(exist_ok=True)

    def create_backup(self):
        """Criar backup completo do banco"""
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f"backup_{timestamp}.sql"
        
        cmd = [
            'pg_dump',
            '-U', self.db_user,
            '-h', 'localhost',
            '--clean',
            '--if-exists',
            '--create',
            '--format=custom',
            '--no-password',
            '--file', str(backup_file),
            self.db_name
        ]
        
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(f" Backup criado: {backup_file}")
            
            # Comprimir backup
            subprocess.run(['gzip', str(backup_file)], check=True)
            print(f" Backup comprimido: {backup_file}.gz")
            
            # Limpar backups antigos (manter últimos 30 dias)
            self.cleanup_old_backups()
            
            return f"{backup_file}.gz"
            
        except subprocess.CalledProcessError as e:
            print(f" Erro no backup: {e}")
            return None

    def cleanup_old_backups(self):
        """Remover backups antigos"""
        cutoff_date = datetime.datetime.now() - datetime.timedelta(days=30)
        
        for backup_file in self.backup_dir.glob("backup_*.sql.gz"):
            file_date = datetime.datetime.fromtimestamp(backup_file.stat().st_mtime)
            if file_date < cutoff_date:
                backup_file.unlink()
                print(f"  Backup antigo removido: {backup_file}")

if __name__ == '__main__':
    backup = DatabaseBackup()
    backup.create_backup()
```

---

##  Storage Local sem Cloud

### Estratégia de Armazenamento Local

```python
# app/utils/file_handler.py
import os
import uuid
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional
from PIL import Image
import hashlib
from fastapi import UploadFile

class FileHandler:
    def __init__(self):
        self.base_path = Path("app/static/uploads")
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        # Criar estrutura de diretórios
        self.paths = {
            'properties': self.base_path / 'properties',
            'contracts': self.base_path / 'contracts', 
            'documents': self.base_path / 'documents',
            'temp': self.base_path / 'temp'
        }
        
        for path in self.paths.values():
            path.mkdir(parents=True, exist_ok=True)

    async def save_property_images(
        self, 
        property_id: str, 
        images: List[UploadFile]
    ) -> List[Dict[str, Any]]:
        """Salvar imagens de propriedade"""
        property_dir = self.paths['properties'] / property_id / 'images'
        property_dir.mkdir(parents=True, exist_ok=True)
        
        saved_images = []
        
        for image in images:
            try:
                # Gerar nome único
                file_extension = image.filename.split('.')[-1].lower()
                unique_filename = f"{uuid.uuid4()}.{file_extension}"
                
                # Caminho completo
                file_path = property_dir / unique_filename
                
                # Salvar arquivo original
                with open(file_path, "wb") as buffer:
                    content = await image.read()
                    buffer.write(content)
                
                # Gerar thumbnails
                thumbnails = await self._generate_thumbnails(file_path)
                
                # Calcular hash
                file_hash = self._calculate_hash(file_path)
                
                # Metadados da imagem
                image_info = {
                    'filename': unique_filename,
                    'original_name': image.filename,
                    'path': f"/static/uploads/properties/{property_id}/images/{unique_filename}",
                    'size': len(content),
                    'hash': file_hash,
                    'thumbnails': thumbnails,
                    'type': 'image',
                    'mime_type': image.content_type
                }
                
                saved_images.append(image_info)
                
            except Exception as e:
                print(f"Erro ao salvar imagem {image.filename}: {e}")
                continue
        
        return saved_images

    async def save_property_videos(
        self, 
        property_id: str, 
        videos: List[UploadFile]
    ) -> List[Dict[str, Any]]:
        """Salvar vídeos de propriedade"""
        property_dir = self.paths['properties'] / property_id / 'videos'
        property_dir.mkdir(parents=True, exist_ok=True)
        
        saved_videos = []
        
        for video in videos:
            try:
                # Gerar nome único
                file_extension = video.filename.split('.')[-1].lower()
                unique_filename = f"{uuid.uuid4()}.{file_extension}"
                
                # Caminho completo
                file_path = property_dir / unique_filename
                
                # Salvar arquivo
                with open(file_path, "wb") as buffer:
                    content = await video.read()
                    buffer.write(content)
                
                # Calcular hash
                file_hash = self._calculate_hash(file_path)
                
                # Metadados do vídeo
                video_info = {
                    'filename': unique_filename,
                    'original_name': video.filename,
                    'path': f"/static/uploads/properties/{property_id}/videos/{unique_filename}",
                    'size': len(content),
                    'hash': file_hash,
                    'type': 'video',
                    'mime_type': video.content_type
                }
                
                saved_videos.append(video_info)
                
            except Exception as e:
                print(f"Erro ao salvar vídeo {video.filename}: {e}")
                continue
        
        return saved_videos

    async def _generate_thumbnails(self, image_path: Path) -> Dict[str, str]:
        """Gerar thumbnails de diferentes tamanhos"""
        thumbnails = {}
        sizes = [150, 300, 600, 800]
        
        try:
            with Image.open(image_path) as img:
                # Converter para RGB se necessário
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                for size in sizes:
                    # Calcular dimensões mantendo proporção
                    img.thumbnail((size, size), Image.Resampling.LANCZOS)
                    
                    # Nome do thumbnail
                    thumb_name = f"thumb_{size}_{image_path.name}"
                    thumb_path = image_path.parent / thumb_name
                    
                    # Salvar thumbnail
                    img.save(thumb_path, 'JPEG', quality=85, optimize=True)
                    
                    thumbnails[f"thumb_{size}"] = f"{thumb_path.parent.name}/{thumb_name}"
                    
        except Exception as e:
            print(f"Erro ao gerar thumbnails: {e}")
        
        return thumbnails

    def save_contract_pdf(self, contract_id: str, pdf_content: bytes) -> str:
        """Salvar PDF do contrato"""
        contract_dir = self.paths['contracts'] / str(contract_id)
        contract_dir.mkdir(parents=True, exist_ok=True)
        
        pdf_filename = f"contrato_{contract_id}.pdf"
        pdf_path = contract_dir / pdf_filename
        
        with open(pdf_path, 'wb') as f:
            f.write(pdf_content)
        
        return f"/static/uploads/contracts/{contract_id}/{pdf_filename}"

    def remove_property_files(self, property_id: str):
        """Remover todos os arquivos de uma propriedade"""
        property_dir = self.paths['properties'] / property_id
        if property_dir.exists():
            shutil.rmtree(property_dir)

    def _calculate_hash(self, file_path: Path) -> str:
        """Calcular hash MD5 do arquivo"""
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def get_file_info(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Obter informações de um arquivo"""
        full_path = Path(file_path)
        if not full_path.exists():
            return None
        
        stat = full_path.stat()
        return {
            'size': stat.st_size,
            'created': stat.st_ctime,
            'modified': stat.st_mtime,
            'hash': self._calculate_hash(full_path)
        }
```

### Nginx para Servir Arquivos Estáticos

```nginx
# /etc/nginx/sites-available/rental-website
server {
    listen 80;
    server_name imoveis.example.com www.imoveis.example.com;
    
    # Redirecionar HTTP para HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name imoveis.example.com www.imoveis.example.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/imoveis.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/imoveis.example.com/privkey.pem;
    
    # Security Headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains";
    
    # Frontend React (arquivos estáticos)
    location / {
        root /var/www/rental-website/build;
        try_files $uri $uri/ /index.html;
        
        # Cache para arquivos estáticos
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # API Backend Python
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeout para uploads
        proxy_read_timeout 300;
        proxy_send_timeout 300;
        client_max_body_size 50M;
    }
    
    # Arquivos estáticos (uploads)
    location /static/uploads/ {
        alias /var/www/rental-website/backend/app/static/uploads/;
        
        # Cache para imagens
        expires 30d;
        add_header Cache-Control "public";
        
        # Gzip compression
        gzip on;
        gzip_types image/jpeg image/png image/gif;
    }
    
    # Documentação da API
    location /api/v1/docs {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
    }
}
```

---

## 🇧🇷 Opções de Hosting Brasileiros

### Análise de Provedores Brasileiros

#### **1. Locaweb Cloud Server (Recomendado)**
```yaml
Plano: Cloud Server SSD M
Especificações:
  - 2 vCPUs
  - 4GB RAM  
  - 80GB SSD
  - 1TB Transferência
  - PostgreSQL gerenciado
  - SSL Let's Encrypt gratuito
  
Vantagens:
   Datacenter em São Paulo
   Suporte 24/7 em português  
   Painel de controle intuitivo
   Backup automático disponível
   Escalabilidade fácil
  
Preço: R$ 349/mês
Setup: SSH completo, Docker suportado
```

#### **2. Hostgator Brasil VPS**
```yaml
Plano: VPS Básico
Especificações:
  - 2 vCPUs
  - 4GB RAM
  - 100GB SSD
  - Transferência ilimitada
  - CentOS/Ubuntu
  
Vantagens:
   Preço competitivo
   Suporte brasileiro
   Root access completo
   cPanel incluído
  
Desvantagens:
   PostgreSQL não gerenciado
   Backup manual
  
Preço: R$ 329/mês
Setup: SSH + cPanel
```

#### **3. UOL HOST Cloud**
```yaml
Plano: Cloud Flex
Especificações:
  - 2 vCPUs
  - 4GB RAM
  - 60GB SSD
  - 1TB Transferência
  - Ubuntu/CentOS
  
Vantagens:
   Tradicional no mercado brasileiro
   Infraestrutura robusta
   Suporte técnico qualificado
   Compliance brasileiro
  
Preço: R$ 499/mês
Setup: SSH + painel próprio
```

#### **4. KingHost VPS**
```yaml
Plano: VPS Linux 2
Especificações:  
  - 2 vCPUs
  - 4GB RAM
  - 80GB SSD
  - 2TB Transferência
  
Vantagens:
   Empresa brasileira há 20 anos
   Datacenter Tier III
   Suporte especializado
   Monitoramento 24/7
  
Preço: R$ 429/mês
Setup: SSH completo
```

### Comparação de Custos Anual

| Provedor | Mensal | Anual | Setup | Backup | SSL |
|----------|---------|--------|--------|---------|-----|
| Locaweb | R$ 349 | R$ 4.188 | Incluído | +R$ 50/mês | Gratuito |
| Hostgator | R$ 329 | R$ 3.948 | Incluído | Manual | Gratuito |
| UOL HOST | R$ 499 | R$ 5.988 | Incluído | +R$ 100/mês | Gratuito |
| KingHost | R$ 429 | R$ 5.148 | Incluído | +R$ 80/mês | Gratuito |

**Recomendação**: Locaweb pelo melhor custo-benefício e suporte completo.

---

##  Deploy e Configuração

### Script de Deploy Automatizado

```bash
#!/bin/bash
# deploy.sh - Script de deploy automático

# Configurações
SERVER_HOST="imoveis.example.com"
SERVER_USER="ubuntu"
BACKEND_PORT=8000
FRONTEND_BUILD_PATH="./frontend/build"
BACKEND_PATH="./backend"

echo " Iniciando deploy..."

# 1. Build do frontend React
echo "📦 Buildando frontend React..."
cd frontend
npm run build
cd ..

# 2. Upload frontend via rsync
echo " Upload frontend..."
rsync -avz --delete \
  $FRONTEND_BUILD_PATH/ \
  $SERVER_USER@$SERVER_HOST:/var/www/rental-website/build/

# 3. Upload backend Python
echo " Upload backend..."
rsync -avz --delete \
  --exclude '__pycache__' \
  --exclude '.env' \
  --exclude 'app/static/uploads' \
  $BACKEND_PATH/ \
  $SERVER_USER@$SERVER_HOST:/var/www/rental-website/backend/

# 4. Comandos no servidor
echo "⚙️ Configurando servidor..."
ssh $SERVER_USER@$SERVER_HOST << 'EOF'
cd /var/www/rental-website/backend

# Ativar ambiente virtual
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Executar migrações
python -m alembic upgrade head

# Reiniciar serviços
sudo systemctl restart rental-website
sudo systemctl restart nginx

# Verificar status
sudo systemctl status rental-website
EOF

echo " Deploy concluído!"
echo " Site: https://imoveis.example.com"
echo "📖 API Docs: https://imoveis.example.com/api/v1/docs"
```

### Systemd Service para Python

```ini
# /etc/systemd/system/rental-website.service
[Unit]
Description=Rental Website API
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/var/www/rental-website/backend
Environment=PATH=/var/www/rental-website/backend/venv/bin
Environment=VIRTUAL_ENV=/var/www/rental-website/backend/venv
ExecStart=/var/www/rental-website/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

---

##  Comparação de Custos: Cloud vs Tradicional

### Análise de Custos Mensal

| Componente | Cloud (AWS) | Tradicional | Economia |
|------------|-------------|-------------|-----------|
| **Hosting** | R$ 800 | R$ 349 | R$ 451 |
| **Storage** | R$ 200 | Incluído | R$ 200 |
| **CDN** | R$ 150 | R$ 50 | R$ 100 |
| **Backup** | R$ 100 | R$ 50 | R$ 50 |
| **SSL** | Gratuito | Gratuito | R$ 0 |
| **Monitoring** | R$ 200 | R$ 100 | R$ 100 |
| **Total** | **R$ 1.450** | **R$ 549** | **R$ 901** |

### Análise de Custos Anual

| Cenário | Cloud | Tradicional | Economia Anual |
|---------|--------|-------------|----------------|
| **MVP** | R$ 17.400 | R$ 6.588 | **R$ 10.812** |
| **Growth** | R$ 28.800 | R$ 9.588 | **R$ 19.212** |
| **Enterprise** | R$ 48.000 | R$ 15.588 | **R$ 32.412** |

**Economia Total 3 Anos**: **R$ 62.436**

---

##  Roadmap de Implementação Atualizado

### Fase 1: MVP com Stack Python (6-8 semanas)

```
Semana 1-2: Setup e Fundação
├─ Configuração ambiente local (Docker)
├─ Setup PostgreSQL local  
├─ Estrutura básica FastAPI
├─ Estrutura básica React + TypeScript
└─ Configuração banco de dados

Semana 3-4: Backend Core
├─ Modelos SQLAlchemy completos
├─ APIs CRUD propriedades  
├─ Sistema upload arquivos local
├─ Geração PDF com ReportLab
└─ Integração APIs brasileiras (CEP)

Semana 5-6: Frontend Core  
├─ Componentes React básicos
├─ Páginas principais (Home, Listagem, Detalhes)
├─ Formulários com validação brasileira
├─ Integração com backend via axios
└─ Upload de arquivos com progress

Semana 7-8: Deploy e Ajustes
├─ Configuração VPS brasileiro (Locaweb)
├─ Setup Nginx + SSL
├─ Deploy automático com scripts
├─ Testes completos
└─ Documentação técnica
```

### Fase 2: Otimização e Admin (4-6 semanas)

```
Semana 9-10: Sistema Administrativo
├─ Autenticação JWT completa
├─ Painel admin React
├─ Gestão usuários e permissões
├─ Dashboard com métricas
└─ Auditoria e logs

Semana 11-12: Performance e UX
├─ Otimização queries PostgreSQL
├─ Thumbnails automáticos (PIL)
├─ Cache com Redis (opcional)
├─ SEO otimização React
└─ Interface mobile responsiva

Semana 13-14: Features Avançadas
├─ Busca textual avançada
├─ Filtros dinâmicos
├─ Sistema de favoritos
├─ Notificações por email
└─ Backup automatizado
```

### Fase 3: Produção e Monitoramento (2-4 semanas)

```
Semana 15-16: Produção
├─ Deploy produção final
├─ Monitoramento e logs
├─ Performance tuning
├─ Testes de carga
└─ Documentação usuário

Semana 17-18: Manutenção (opcional)
├─ Analytics básico
├─ Relatórios admin
├─ Melhorias UX
└─ Features adicionais
```

---

##  KPIs Atualizados para Hosting Tradicional

### KPIs Técnicos Ajustados

```typescript
interface TechnicalKPIs {
  performance: {
    pageLoadTime: {
      target: '< 3s (hosting tradicional)';
      measurement: 'Google PageSpeed';
    };
    apiResponseTime: {
      target: '< 800ms (sem CDN global)';
      measurement: 'p95';
    };
    imageOptimization: {
      target: 'Thumbnails automáticos';
      measurement: 'PIL processing';
    };
  };
  
  reliability: {
    uptime: {
      target: '99.5% (VPS tradicional)';
      measurement: 'Monthly monitoring';
    };
    backupSuccess: {
      target: '100% daily backups';
      measurement: 'pg_dump automated';
    };
  };
  
  costs: {
    hostingCost: {
      target: '< R$ 600/mês';
      measurement: 'VPS + extras';
    };
    totalCostReduction: {
      target: '60% vs cloud';
      measurement: 'Annual comparison';
    };
  };
}
```

### KPIs de Negócio Mantidos

```typescript
interface BusinessKPIs {
  development: {
    timeToMarket: {
      target: '8-10 semanas MVP';
      measurement: 'Python + React stack';
    };
    developmentCost: {
      target: 'R$ 50k-70k total';
      measurement: 'Including hosting setup';
    };
  };
  
  operational: {
    monthlyHostingCost: {
      target: 'R$ 349-499/mês';
      measurement: 'Brazilian VPS provider';
    };
    supportLanguage: {
      target: '100% português';
      measurement: 'Brazilian provider support';
    };
  };
}
```

---

<function_calls>
<invoke name="TodoWrite">
<parameter name="todos">[{"content": "Redesenhar arquitetura frontend com React", "status": "completed", "activeForm": "Redesenhando arquitetura frontend com React"}, {"content": "Reespecificar backend com Python + FastAPI", "status": "completed", "activeForm": "Reespecificando backend com Python + FastAPI"}, {"content": "Definir estrat\u00e9gia de storage local sem cloud", "status": "completed", "activeForm": "Definindo estratégia de storage local sem cloud"}, {"content": "Pesquisar op\u00e7\u00f5es de hosting tradicional brasileiro", "status": "completed", "activeForm": "Pesquisando opções de hosting tradicional brasileiro"}, {"content": "Atualizar documenta\u00e7\u00e3o com nova arquitetura", "status": "completed", "activeForm": "Atualizando documentação com nova arquitetura"}]
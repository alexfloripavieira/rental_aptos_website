# TASK-002: Database Models - SQLAlchemy

**Fase**: Phase 1 MVP  
**Módulo**: Backend  
**Prioridade**: P0 (Critical)  
**Estimativa**: 6h  
**Status**: COMPLETED  

---

## 📋 Descrição

Implementar todos os modelos de dados SQLAlchemy baseados no schema do sistema de contratos. Incluir relacionamentos, validações, e configuração de migrações com Alembic.

##  Critérios de Aceite

- [ ] Modelo `Owner` (proprietários) com todos os campos
- [ ] Modelo `Property` (apartamentos) com relacionamentos
- [ ] Modelo `Contract` (contratos) com dados JSONB
- [ ] Modelo `User` (usuários admin) com autenticação
- [ ] Relacionamentos entre modelos configurados
- [ ] Validações de dados brasileiros (CPF, CEP)
- [ ] Timestamps automáticos (created_at, updated_at)
- [ ] Configuração Alembic para migrações
- [ ] Seeds básicos para desenvolvimento

## 📦 Dependências

- **TASK-001**: Environment Setup (required)

##  Recursos Necessários

- **Schema SQL**: [SISTEMA_CONTRATOS.md](../../SISTEMA_CONTRATOS.md) - Seção "Modelo de Dados"
- **Arquitetura**: [ARQUITETURA_REDESENHO_BRASILEIRO.md](../../ARQUITETURA_REDESENHO_BRASILEIRO.md) - Seção "Modelos SQLAlchemy"

##  Arquivos a Criar

```
app/models/
├── __init__.py
├── base.py           # Base model class
├── owner.py          # Modelo proprietários  
├── property.py       # Modelo apartamentos
├── contract.py       # Modelo contratos
├── user.py           # Modelo usuários admin
└── file.py           # Modelo arquivos/uploads

alembic/
├── versions/         # Migration files
├── env.py           # Alembic configuration
├── script.py.mako   # Migration template
└── alembic.ini      # Alembic settings
```

## 🛠️ Implementação

### Step 1: Base Model
```python
# app/models/base.py
from sqlalchemy import Column, DateTime, UUID, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class TimestampMixin:
    """Mixin para timestamps automáticos"""
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_by = Column(UUID(as_uuid=True), nullable=True)
    updated_by = Column(UUID(as_uuid=True), nullable=True)

class UUIDMixin:
    """Mixin para UUID primary key"""
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
```

### Step 2: Owner Model
```python
# app/models/owner.py
from sqlalchemy import Column, String, Boolean, Text
from sqlalchemy.orm import relationship
from .base import Base, UUIDMixin, TimestampMixin

class Owner(Base, UUIDMixin, TimestampMixin):
    """Modelo para proprietários"""
    __tablename__ = "proprietarios"

    # Dados pessoais
    nome_completo = Column(String(255), nullable=False)
    nacionalidade = Column(String(50), default='brasileiro')
    estado_civil = Column(String(50))
    profissao = Column(String(100))
    cpf = Column(String(14), unique=True, nullable=False)
    
    # Endereço
    endereco_completo = Column(Text)
    cidade = Column(String(100))
    estado = Column(String(2))
    cep = Column(String(9))
    
    # Contato e pagamento
    email_contato = Column(String(255))
    pix_pagamento = Column(String(255))
    
    # Status
    ativo = Column(Boolean, default=True)
    
    # Relacionamentos
    propriedades = relationship("Property", back_populates="proprietario")

    def __repr__(self):
        return f"<Owner(id={self.id}, nome={self.nome_completo})>"
```

### Step 3: Property Model
```python
# app/models/property.py
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .base import Base, UUIDMixin, TimestampMixin

class Property(Base, UUIDMixin, TimestampMixin):
    """Modelo para apartamentos/propriedades"""
    __tablename__ = "apartamentos"

    # Relacionamento proprietário
    proprietario_id = Column(UUID(as_uuid=True), ForeignKey("proprietarios.id"))
    
    # Identificação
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
    
    # Características físicas
    quartos = Column(Integer, default=1)
    banheiros = Column(Integer, default=1)
    area_m2 = Column(Float)
    mobiliado = Column(Boolean, default=True)
    permite_pets = Column(Boolean, default=False)
    vaga_garagem = Column(Boolean, default=False)
    
    # Valores financeiros
    valor_aluguel = Column(Float, nullable=False)
    valor_condominio = Column(Float)
    valor_iptu = Column(Float)
    dia_vencimento_sugerido = Column(Integer, default=10)
    
    # Status e visibilidade
    disponivel = Column(Boolean, default=True)
    destacado = Column(Boolean, default=False)
    
    # Mídia - armazenado como JSONB para flexibilidade
    fotos = Column(JSONB, default=lambda: [])
    videos = Column(JSONB, default=lambda: [])
    documentos = Column(JSONB, default=lambda: [])
    
    # Relacionamentos
    proprietario = relationship("Owner", back_populates="propriedades")
    contratos = relationship("Contract", back_populates="apartamento")

    def __repr__(self):
        return f"<Property(id={self.id}, unidade={self.numero_unidade})>"
        
    @property
    def valor_caucao(self) -> float:
        """Caução é igual ao valor do aluguel"""
        return self.valor_aluguel
        
    @property 
    def valor_caucao_50_pct(self) -> float:
        """50% do caução (pago na assinatura)"""
        return self.valor_aluguel * 0.5
```

### Step 4: Contract Model  
```python
# app/models/contract.py
from sqlalchemy import Column, String, Float, Integer, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .base import Base, UUIDMixin, TimestampMixin

class Contract(Base, UUIDMixin, TimestampMixin):
    """Modelo para contratos de locação"""
    __tablename__ = "contratos"

    # Identificação única
    numero_contrato = Column(String(50), unique=True, nullable=False)
    apartamento_id = Column(UUID(as_uuid=True), ForeignKey("apartamentos.id"))
    
    # Dados do locatário em JSONB (flexibilidade)
    locatario_dados = Column(JSONB, nullable=False)
    
    # Período do contrato
    data_inicio = Column(DateTime(timezone=True), nullable=False)
    data_fim = Column(DateTime(timezone=True), nullable=False)
    data_assinatura = Column(DateTime(timezone=True))
    
    # Valores financeiros
    valor_aluguel = Column(Float, nullable=False)
    valor_caucao = Column(Float, nullable=False)
    dia_vencimento = Column(Integer, nullable=False)
    
    # Status e documentos
    status = Column(String(50), default="gerado", nullable=False)
    # Status: gerado, assinado, ativo, cancelado, finalizado
    
    pdf_path = Column(String(500))
    pdf_assinado_path = Column(String(500))
    hash_documento = Column(String(255))
    assinado_digitalmente = Column(Boolean, default=False)
    
    # Cláusulas e observações
    observacoes = Column(Text)
    clausulas_especiais = Column(Text)
    
    # Relacionamentos
    apartamento = relationship("Property", back_populates="contratos")

    def __repr__(self):
        return f"<Contract(id={self.id}, numero={self.numero_contrato})>"
        
    @property
    def locatario_nome(self) -> str:
        """Extrair nome do locatário dos dados JSON"""
        return self.locatario_dados.get('locatario', {}).get('nome_completo', '')
```

### Step 5: User Model (Admin)
```python
# app/models/user.py
from sqlalchemy import Column, String, Boolean
from passlib.context import CryptContext
from .base import Base, UUIDMixin, TimestampMixin

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(Base, UUIDMixin, TimestampMixin):
    """Modelo para usuários administrativos"""
    __tablename__ = "usuarios"

    # Dados básicos
    nome_completo = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # Permissões
    ativo = Column(Boolean, default=True)
    admin = Column(Boolean, default=False)
    can_create_properties = Column(Boolean, default=True)
    can_generate_contracts = Column(Boolean, default=True)
    can_manage_users = Column(Boolean, default=False)

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"
        
    def verify_password(self, password: str) -> bool:
        """Verificar senha"""
        return pwd_context.verify(password, self.hashed_password)
        
    def set_password(self, password: str):
        """Definir nova senha"""
        self.hashed_password = pwd_context.hash(password)
```

### Step 6: Alembic Configuration
```python
# alembic/env.py
from sqlalchemy import engine_from_config, pool
from alembic import context
import os
import sys

# Adicionar path do app
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.config import settings
from app.models.base import Base
# Import all models to ensure they're registered
from app.models import owner, property, contract, user

target_metadata = Base.metadata

def run_migrations_offline():
    url = settings.DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    configuration = context.config
    configuration.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
    
    connectable = engine_from_config(
        configuration.get_section(configuration.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, 
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

##  Validação

### Tests dos Models
```python
# tests/test_models.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.base import Base
from app.models.owner import Owner
from app.models.property import Property
from app.models.contract import Contract

@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()

def test_create_owner(db_session):
    """Teste criação de proprietário"""
    owner = Owner(
        nome_completo="Alexsander Vieira",
        cpf="908.833.149-91",
        email_contato="alex@example.com"
    )
    db_session.add(owner)
    db_session.commit()
    
    assert owner.id is not None
    assert owner.nome_completo == "Alexsander Vieira"

def test_property_owner_relationship(db_session):
    """Teste relacionamento Property-Owner"""
    owner = Owner(nome_completo="Test Owner", cpf="123.456.789-00")
    property = Property(
        proprietario=owner,
        numero_unidade="101",
        endereco_completo="Test Address",
        descricao_completa="Test Description",
        valor_aluguel=1500.00
    )
    
    db_session.add(property)
    db_session.commit()
    
    assert property.proprietario.nome_completo == "Test Owner"
    assert owner.propriedades[0].numero_unidade == "101"
```

### Comandos de Verificação
```bash
# Criar primeira migração
alembic init alembic
alembic revision --autogenerate -m "Create initial tables"

# Aplicar migrações
alembic upgrade head

# Executar tests
pytest tests/test_models.py -v

# Verificar estrutura DB
psql rental_website_db -c "\dt"
```

##  Próximas Tasks

- **TASK-003**: Basic FastAPI Endpoints
- **TASK-008**: Database Setup & Migrations

##  Notas de Implementação

- JSONB para dados do locatário permite flexibilidade
- UUID como chave primária para segurança 
- Relacionamentos lazy loading para performance
- Validações de CPF/CEP serão adicionadas nos schemas Pydantic
- Timestamps automáticos para auditoria
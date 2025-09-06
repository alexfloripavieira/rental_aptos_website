# Tech Stack - Sistema de Locação

## Backend - Python FastAPI
- **FastAPI** 0.104.1 - Framework web moderno
- **SQLAlchemy** 2.0.23 - ORM
- **PostgreSQL** - Banco de dados principal
- **Alembic** 1.12.1 - Migrações
- **Pydantic** 2.5.0 - Validação de dados
- **bcrypt** - Hash de senhas
- **Pillow** - Processamento de imagens
- **ReportLab** - Geração de PDFs
- **python-jose** - JWT tokens

## Frontend - React
- **React** + **TypeScript** 
- **Vite** - Build tool
- Componentes responsivos
- Sistema de roteamento
- Estado global gerenciado

## Database
- **PostgreSQL** - Banco principal
- **Redis** - Cache e sessões
- Migrações com Alembic
- JSONB para dados flexíveis
- UUIDs como chaves primárias

## Deployment & Hosting
- **Docker** + docker-compose
- **VPS brasileiro** (Locaweb/Hostgator)
- **Nginx** - Proxy reverso
- SSL/HTTPS obrigatório
- Backup automatizado

## Desenvolvimento
- **pytest** - Testes automatizados
- **ruff** - Linter Python
- **mypy** - Type checker
- **black** - Formatador de código
- Coverage mínimo 80%
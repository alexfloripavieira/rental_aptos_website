# 🏠 Rental Website Backend

API backend para sistema de locação de apartamentos construído com FastAPI e PostgreSQL.

## 🚀 Quick Start

### Pré-requisitos
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (se não usar Docker)

### Instalação Local

1. **Clone o repositório**
```bash
git clone <repository-url>
cd rental-website/backend
```

2. **Crie ambiente virtual**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. **Instale dependências**
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Para desenvolvimento
```

4. **Configure variáveis de ambiente**
```bash
cp .env.example .env
# Edite o arquivo .env com suas configurações
```

5. **Execute com Docker (Recomendado)**
```bash
docker-compose up -d
```

6. **Ou execute localmente**
```bash
uvicorn app.main:app --reload --port 8000
```

## 📚 Documentação da API

Após iniciar o servidor, acesse:

- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json
- **Health Check**: http://localhost:8000/health

## 🏗️ Estrutura do Projeto

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app e configuração
│   ├── config.py            # Configurações e environment variables
│   ├── database.py          # Configuração SQLAlchemy
│   ├── dependencies.py     # Dependências FastAPI (auth, db)
│   ├── api/
│   │   └── v1/
│   │       ├── api.py       # Router principal da API
│   │       └── endpoints/   # Endpoints organizados por funcionalidade
│   ├── models/              # SQLAlchemy models (TODO)
│   ├── schemas/             # Pydantic schemas (TODO)
│   └── services/            # Business logic
├── tests/                   # Testes unitários e integração
├── docker-compose.yml       # Docker services
├── Dockerfile              # Container da aplicação
├── requirements.txt        # Dependências Python
└── requirements-dev.txt    # Dependências de desenvolvimento
```

## 🔧 Configuração

### Variáveis de Ambiente

Copie `.env.example` para `.env` e configure:

```env
# Database
DATABASE_URL=postgresql://rental_user:rental_pass@localhost:5432/rental_website_db

# Security
SECRET_KEY=your-secret-key-here

# API
PROJECT_NAME="Rental Website API"
ALLOWED_ORIGINS=["http://localhost:3000"]
```

## 🧪 Testes

```bash
# Executar todos os testes
pytest

# Executar com coverage
pytest --cov=app

# Executar testes específicos
pytest tests/test_file_upload.py

# Executar apenas testes unitários
pytest -m unit

# Executar apenas testes de integração
pytest -m integration
```

## 🐳 Docker

### Desenvolvimento
```bash
# Iniciar todos os services
docker-compose up -d

# Ver logs
docker-compose logs -f backend

# Acessar container
docker-compose exec backend bash

# Parar services
docker-compose down
```

### Produção
```bash
# Build para produção
docker build -t rental-website-backend .

# Run com environment de produção
docker run -e ENVIRONMENT=production rental-website-backend
```

## 📊 API Endpoints

### Status
- `GET /` - Informações da API
- `GET /health` - Health check

### Upload (Implementado)
- `POST /api/v1/upload/properties/{property_id}/images` - Upload de imagens
- `POST /api/v1/upload/properties/{property_id}/videos` - Upload de vídeos
- `POST /api/v1/upload/properties/{property_id}/documents` - Upload de documentos
- `GET /api/v1/upload/properties/{property_id}/files` - Listar arquivos
- `DELETE /api/v1/upload/properties/{property_id}/files/{file_hash}` - Deletar arquivo

### TODO (Próximas implementações)
- Properties CRUD
- Authentication
- Contracts
- User management

## 🛠️ Desenvolvimento

### Code Style
```bash
# Format code
black app tests

# Sort imports  
isort app tests

# Lint
flake8 app tests

# Type checking
mypy app
```

### Database
```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 🚀 Deploy

### VPS Deploy (Locaweb/Hostgator)
1. Configure servidor com Python 3.11+
2. Clone repositório
3. Configure nginx reverse proxy
4. Configure SSL com Let's Encrypt
5. Use supervisor para process management

### Docker Deploy
```bash
# Build production image
docker build -t rental-website-backend:latest .

# Run with production settings
docker run -d \
  -p 8000:8000 \
  -e ENVIRONMENT=production \
  -e DEBUG=false \
  rental-website-backend:latest
```

## 📝 Notas

- API construída para mercado brasileiro (timezone, validação CPF/CEP)
- Upload de arquivos otimizado para propriedades imobiliárias
- Estrutura preparada para autenticação JWT
- Compatible com hosting brasileiro (Locaweb, Hostgator)

## 🤝 Contribuindo

1. Fork o projeto
2. Crie branch para feature (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova feature'`)
4. Push para branch (`git push origin feature/nova-feature`)
5. Abra Pull Request

## 📄 Licença

Este projeto está sob licença MIT. Veja [LICENSE](LICENSE) para detalhes.
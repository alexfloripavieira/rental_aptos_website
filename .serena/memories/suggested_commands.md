# Comandos Principais - Rental Website

## Ambiente Virtual
```bash
# Ativar ambiente (Linux)
source venv/bin/activate

# Desativar ambiente
deactivate
```

## Instalação de Dependências
```bash
# Instalar dependências principais
pip install -r backend/requirements.txt

# Instalar dependências de desenvolvimento
pip install -r backend/requirements-dev.txt
```

## Desenvolvimento
```bash
# Executar servidor FastAPI (development)
cd backend && uvicorn app.main:app --reload

# Executar com Docker
cd backend && docker-compose up

# Aplicar migrações
cd backend && alembic upgrade head

# Criar nova migração
cd backend && alembic revision --autogenerate -m "description"
```

## Testes e Qualidade
```bash
# Executar todos os testes
source venv/bin/activate && pytest

# Executar testes com script
./run-local-tests.sh

# Verificar cobertura
pytest --cov

# Executar linter
source venv/bin/activate && ruff check .

# Verificar tipos
source venv/bin/activate && mypy .

# Formatar código
black .
isort .
```

## Sistema (Linux)
- `ls` - Listar arquivos
- `cd` - Mudar diretório
- `grep` - Buscar texto
- `find` - Buscar arquivos
- `git` - Controle de versão

## Docker
```bash
# Subir serviços
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar serviços  
docker-compose down
```
# Estrutura do Projeto - Rental Website

## Organização Geral
```
/rental_website/
├── backend/                 # API FastAPI + Python
│   ├── app/                 # Código da aplicação
│   │   ├── api/             # Endpoints REST
│   │   ├── models/          # Modelos SQLAlchemy
│   │   ├── services/        # Lógica de negócio
│   │   ├── static/          # Arquivos estáticos
│   │   ├── main.py          # Entry point FastAPI
│   │   ├── config.py        # Configurações
│   │   ├── database.py      # Setup banco de dados
│   │   └── dependencies.py  # Injeção dependências
│   ├── tests/               # Testes automatizados
│   ├── alembic/            # Migrações banco
│   ├── init-scripts/       # Scripts de inicialização
│   ├── requirements.txt    # Dependências produção
│   ├── requirements-dev.txt# Dependências desenvolvimento
│   ├── docker-compose.yml  # Setup Docker
│   └── Dockerfile          # Imagem Docker
├── frontend/               # React + TypeScript (planejado)
├── database/              # Scripts PostgreSQL
│   ├── setup/             # Instalação e configuração
│   ├── seeds/             # Dados iniciais
│   ├── backup/            # Backup e restore
│   └── monitoring/        # Monitoramento
├── tasks/                 # Sistema de tasks
│   ├── phase-1-mvp/       # Tasks MVP
│   ├── phase-2-optimization/ # Tasks otimização
│   ├── phase-3-production/   # Tasks produção
│   └── dependencies/      # Mapeamento dependências
├── templates/             # Templates contratos
└── rules/                # Regras de desenvolvimento
```

## Backend - Estrutura Atual
- **Models**: Owner, Property, Contract, User, UploadedFile
- **API**: Endpoints de upload (outros planejados)
- **Services**: Lógica de negócio (planejados)
- **Config**: Configurações brasileiras específicas
- **Tests**: Testes para todos os modelos

## Status Atual
- ✅ TASK-001: Environment Setup completo
- ✅ TASK-002: Database Models completo
- 🔄 TASK-040: PostgreSQL Setup (em progresso)
- ⏳ Próximos: React Setup, Basic Endpoints
# TASK-040: PostgreSQL Database Setup

**Fase**: Phase 1 MVP  
**Módulo**: Database  
**Prioridade**: P0 (Critical)  
**Estimativa**: 4h  
**Status**: TODO  

---

## 📋 Descrição

Configurar PostgreSQL database local para desenvolvimento e preparar scripts de configuração para produção em VPS brasileiro. Incluir otimizações específicas para o uso case de locação de apartamentos.

##  Critérios de Aceite

- [ ] PostgreSQL 15+ instalado e configurado localmente
- [ ] Database `rental_website_db` criado
- [ ] Usuário `rental_user` criado com permissões adequadas
- [ ] Configurações de performance otimizadas
- [ ] Scripts de backup automatizado configurados
- [ ] Configuração para conectividade remota (produção)
- [ ] Indexes otimizados para queries principais
- [ ] Configuração de logs para debugging
- [ ] Script de inicialização de dados (seeds)
- [ ] Testes de conectividade funcionando

## 📦 Dependências

- **TASK-002**: Database Models (para aplicar schema)

##  Recursos Necessários

- **Schema SQL**: [SISTEMA_CONTRATOS.md](../../SISTEMA_CONTRATOS.md) - Seção "Base de Dados - Schema SQL"
- **PostgreSQL**: Versão 15+ para features mais recentes
- **Sistema Operacional**: Linux (Ubuntu/Debian) para produção

##  Arquivos a Criar

```
database/
├── setup/
│   ├── install-postgresql.sh      # Script instalação
│   ├── create-database.sql        # Setup inicial
│   ├── create-indexes.sql         # Indexes otimizados
│   └── postgresql.conf            # Configurações customizadas
├── seeds/
│   ├── owners.sql                 # Proprietários exemplo
│   ├── properties.sql             # Propriedades exemplo
│   └── seed-data.sh              # Script completo seeds
├── backup/
│   ├── backup-daily.sh           # Backup diário
│   └── restore-backup.sh         # Restore backup
└── monitoring/
    ├── performance-queries.sql    # Queries monitoramento
    └── maintenance.sql           # Scripts manutenção
```

## 🛠️ Implementação

### Step 1: Installation Script
```bash
#!/bin/bash
# database/setup/install-postgresql.sh

echo "🗄️ Instalando PostgreSQL 15..."

# Atualizar sistema
sudo apt update

# Instalar PostgreSQL
sudo apt install -y postgresql-15 postgresql-contrib-15 postgresql-client-15

# Instalar dependências Python (psycopg2)
sudo apt install -y python3-dev libpq-dev

echo " PostgreSQL instalado com sucesso!"

# Verificar status
sudo systemctl status postgresql

# Verificar versão
sudo -u postgres psql -c "SELECT version();"

echo " Configurando PostgreSQL..."

# Habilitar na inicialização
sudo systemctl enable postgresql

# Configurar autenticação local (desenvolvimento)
sudo cp /etc/postgresql/15/main/pg_hba.conf /etc/postgresql/15/main/pg_hba.conf.backup

# Permitir autenticação md5 local
sudo sed -i 's/local   all             all                                     peer/local   all             all                                     md5/' /etc/postgresql/15/main/pg_hba.conf

# Reiniciar PostgreSQL
sudo systemctl restart postgresql

echo " PostgreSQL configurado para desenvolvimento!"
```

### Step 2: Database Creation
```sql
-- database/setup/create-database.sql

-- Conectar como superusuário postgres
-- psql -U postgres

-- Criar usuário da aplicação
CREATE USER rental_user WITH 
    ENCRYPTED PASSWORD 'rental_pass_2024'
    CREATEDB
    LOGIN;

-- Criar database principal
CREATE DATABASE rental_website_db
    WITH 
    OWNER = rental_user
    ENCODING = 'UTF8'
    LC_COLLATE = 'pt_BR.UTF-8'
    LC_CTYPE = 'pt_BR.UTF-8'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1
    TEMPLATE template0;

-- Conceder privilégios
GRANT ALL PRIVILEGES ON DATABASE rental_website_db TO rental_user;

-- Conectar ao database criado
\c rental_website_db;

-- Conceder privilégios no schema public
GRANT ALL ON SCHEMA public TO rental_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO rental_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO rental_user;

-- Alterar owner do schema public
ALTER SCHEMA public OWNER TO rental_user;

-- Instalar extensões úteis
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- Para busca textual
CREATE EXTENSION IF NOT EXISTS "unaccent"; -- Para busca sem acentos

-- Configurar timezone padrão
SET timezone = 'America/Sao_Paulo';

-- Verificar criação
SELECT 
    datname as database_name,
    datdba::regrole as owner,
    encoding,
    datcollate as collation,
    datctype as character_type
FROM pg_database 
WHERE datname = 'rental_website_db';

\echo 'Database rental_website_db criado com sucesso!'
```

### Step 3: Performance Indexes
```sql
-- database/setup/create-indexes.sql

-- Conectar ao database da aplicação
\c rental_website_db;

-- Indexes para tabela proprietarios
CREATE INDEX IF NOT EXISTS idx_proprietarios_cpf ON proprietarios(cpf);
CREATE INDEX IF NOT EXISTS idx_proprietarios_ativo ON proprietarios(ativo) WHERE ativo = true;
CREATE INDEX IF NOT EXISTS idx_proprietarios_email ON proprietarios(email_contato);

-- Indexes para tabela apartamentos (principais queries)
CREATE INDEX IF NOT EXISTS idx_apartamentos_disponivel ON apartamentos(disponivel) WHERE disponivel = true;
CREATE INDEX IF NOT EXISTS idx_apartamentos_cidade ON apartamentos(cidade);
CREATE INDEX IF NOT EXISTS idx_apartamentos_bairro ON apartamentos(bairro);
CREATE INDEX IF NOT EXISTS idx_apartamentos_valor_aluguel ON apartamentos(valor_aluguel);
CREATE INDEX IF NOT EXISTS idx_apartamentos_quartos ON apartamentos(quartos);
CREATE INDEX IF NOT EXISTS idx_apartamentos_destacado ON apartamentos(destacado) WHERE destacado = true;

-- Indexes compostos para filtros comuns
CREATE INDEX IF NOT EXISTS idx_apartamentos_cidade_disponivel 
    ON apartamentos(cidade, disponivel) WHERE disponivel = true;
CREATE INDEX IF NOT EXISTS idx_apartamentos_valor_quartos 
    ON apartamentos(valor_aluguel, quartos) WHERE disponivel = true;

-- Index para busca textual (trigram)
CREATE INDEX IF NOT EXISTS idx_apartamentos_busca_gin 
    ON apartamentos USING gin(
        (endereco_completo || ' ' || bairro || ' ' || descricao_completa) gin_trgm_ops
    ) WHERE disponivel = true;

-- Indexes para tabela contratos
CREATE INDEX IF NOT EXISTS idx_contratos_apartamento ON contratos(apartamento_id);
CREATE INDEX IF NOT EXISTS idx_contratos_status ON contratos(status);
CREATE INDEX IF NOT EXISTS idx_contratos_data_inicio ON contratos(data_inicio);
CREATE INDEX IF NOT EXISTS idx_contratos_numero ON contratos(numero_contrato);

-- Index para busca em dados JSON do locatário
CREATE INDEX IF NOT EXISTS idx_contratos_locatario_nome 
    ON contratos USING gin((locatario_dados->'locatario'->>'nome_completo') gin_trgm_ops);

-- Indexes para tabela usuarios
CREATE INDEX IF NOT EXISTS idx_usuarios_email ON usuarios(email);
CREATE INDEX IF NOT EXISTS idx_usuarios_ativo ON usuarios(ativo) WHERE ativo = true;

-- Análise das estatísticas das tabelas
ANALYZE proprietarios;
ANALYZE apartamentos;
ANALYZE contratos;
ANALYZE usuarios;

\echo 'Indexes criados e otimizados com sucesso!'
```

### Step 4: PostgreSQL Configuration
```ini
# database/setup/postgresql.conf
# Configurações otimizadas para aplicação de imóveis

# CONNECTIONS AND AUTHENTICATION
max_connections = 100
listen_addresses = 'localhost'  # Apenas localhost para desenvolvimento
port = 5432

# MEMORY SETTINGS (ajustar conforme RAM disponível)
shared_buffers = 256MB          # 25% da RAM para VPS 1GB
effective_cache_size = 1GB      # 75% da RAM total
work_mem = 4MB                  # Para queries de ordenação
maintenance_work_mem = 64MB     # Para operações de manutenção

# QUERY TUNING
random_page_cost = 1.1          # SSDs são mais rápidos
seq_page_cost = 1.0
cpu_tuple_cost = 0.01
cpu_index_tuple_cost = 0.005
cpu_operator_cost = 0.0025

# WRITE AHEAD LOG (WAL)
wal_buffers = 16MB
checkpoint_completion_target = 0.9
wal_writer_delay = 200ms

# LOGGING (para debugging)
log_destination = 'stderr'
logging_collector = on
log_directory = '/var/log/postgresql'
log_filename = 'postgresql-%Y-%m-%d.log'
log_rotation_age = 1d
log_rotation_size = 100MB
log_min_duration_statement = 1000  # Log queries > 1s
log_line_prefix = '%t [%p]: [%l-1] user=%u,db=%d,app=%a,client=%h '
log_statement = 'ddl'           # Log DDL statements

# LOCALE AND FORMATTING
timezone = 'America/Sao_Paulo'
lc_monetary = 'pt_BR.UTF-8'
lc_numeric = 'pt_BR.UTF-8'
lc_time = 'pt_BR.UTF-8'

# BACKGROUND WRITER
bgwriter_delay = 200ms
bgwriter_lru_maxpages = 100
bgwriter_lru_multiplier = 2.0

# VACUUM AND AUTOVACUUM
autovacuum = on
autovacuum_max_workers = 2
autovacuum_naptime = 1min
autovacuum_vacuum_threshold = 50
autovacuum_analyze_threshold = 50

# CLIENT CONNECTION DEFAULTS
default_text_search_config = 'pg_catalog.portuguese'
```

### Step 5: Backup Scripts
```bash
#!/bin/bash
# database/backup/backup-daily.sh

# Configurações
DB_NAME="rental_website_db"
DB_USER="rental_user"
BACKUP_DIR="/var/backups/rental-website"
RETENTION_DAYS=30

# Criar diretório se não existir
mkdir -p $BACKUP_DIR

# Nome do arquivo com timestamp
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="$BACKUP_DIR/backup_${TIMESTAMP}.sql"

echo " Iniciando backup do database $DB_NAME..."

# Criar backup
pg_dump -U $DB_USER -h localhost \
        --clean \
        --if-exists \
        --create \
        --format=custom \
        --no-password \
        --file="$BACKUP_FILE.pgdump" \
        $DB_NAME

# Verificar se backup foi criado
if [ $? -eq 0 ]; then
    echo " Backup criado: $BACKUP_FILE.pgdump"
    
    # Comprimir backup
    gzip "$BACKUP_FILE.pgdump"
    echo "📦 Backup comprimido: $BACKUP_FILE.pgdump.gz"
    
    # Remover backups antigos
    find $BACKUP_DIR -name "backup_*.pgdump.gz" -mtime +$RETENTION_DAYS -delete
    echo " Backups antigos removidos (>${RETENTION_DAYS} dias)"
    
    # Listar backups disponíveis
    echo "📋 Backups disponíveis:"
    ls -lah $BACKUP_DIR/backup_*.pgdump.gz
else
    echo " Erro ao criar backup!"
    exit 1
fi
```

### Step 6: Seed Data
```sql
-- database/seeds/owners.sql

-- Proprietários de exemplo para desenvolvimento
INSERT INTO proprietarios (
    id, nome_completo, nacionalidade, estado_civil, profissao, 
    cpf, endereco_completo, cidade, estado, cep, 
    email_contato, pix_pagamento, ativo
) VALUES 
(
    'a0b1c2d3-e4f5-6789-abcd-ef0123456789'::uuid,
    'Alexsander Vieira', 'brasileiro', 'casado', 'analista de sistemas',
    '908.833.149-91', 'Rua Bento Gonçalves, 183, bairro Centro',
    'Florianópolis', 'SC', '88010-080',
    'alexsandervieira@hotmail.com', 'ilha.formosa.residence@gmail.com', true
),
(
    'b1c2d3e4-f5a6-789b-cdef-012345678901'::uuid,
    'Maria Silva Santos', 'brasileiro', 'solteiro', 'professora',
    '123.456.789-00', 'Avenida Mauro Ramos, 1500, Centro',
    'Florianópolis', 'SC', '88020-300',
    'maria.santos@email.com', 'maria.santos@email.com', true
);
```

```sql
-- database/seeds/properties.sql

-- Propriedades de exemplo
INSERT INTO apartamentos (
    id, proprietario_id, numero_unidade, endereco_completo, 
    bairro, cidade, estado, cep, tipo_imovel,
    descricao_completa, descricao_mobilia,
    quartos, banheiros, area_m2, mobiliado, permite_pets, vaga_garagem,
    valor_aluguel, valor_condominio, valor_iptu,
    dia_vencimento_sugerido, disponivel, destacado,
    fotos, videos
) VALUES 
(
    'c2d3e4f5-a6b7-89cd-ef01-23456789abcd'::uuid,
    'a0b1c2d3-e4f5-6789-abcd-ef0123456789'::uuid,  -- Alexsander
    '106', 'Servidão Clodomiro Vicente da Silva, n 60',
    'Saco dos Limões', 'Florianópolis', 'SC', '88045-543',
    'condomínio residencial',
    'Apartamento mobiliado em excelente localização no Saco dos Limões. Próximo ao Centro e UFSC. Ambiente tranquilo e seguro.',
    'armário de pia com tampo em granito, guarda-roupa, fogão elétrico Fischer duas bocas, geladeira, mesa dois lugares com duas cadeiras usadas, cama box de casal',
    1, 1, 45.5, true, false, false,
    1700.00, 150.00, 80.00,
    10, true, true,
    '[]'::jsonb, '[]'::jsonb
),
(
    'd3e4f5a6-b789-cdef-0123-456789abcdef'::uuid,
    'b1c2d3e4-f5a6-789b-cdef-012345678901'::uuid,  -- Maria
    '201', 'Rua Desembargador Vitor Lima, 150',
    'Centro', 'Florianópolis', 'SC', '88020-400',
    'apartamento',
    'Apartamento no centro da cidade, ideal para quem trabalha no centro. 2 quartos, sala, cozinha e banheiro.',
    'apartamento semi-mobiliado com cozinha equipada',
    2, 1, 65.0, false, true, true,
    2200.00, 200.00, 120.00,
    5, true, false,
    '[]'::jsonb, '[]'::jsonb
);
```

##  Validação

### Tests de Conectividade
```bash
# database/tests/test-connection.sh
#!/bin/bash

echo " Testando conectividade PostgreSQL..."

# Teste 1: Conectar como rental_user
echo "1. Testando conexão como rental_user..."
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -h localhost -c "SELECT current_user, current_database(), version();"

# Teste 2: Verificar tabelas
echo "2. Verificando tabelas existentes..."
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -h localhost -c "\dt"

# Teste 3: Testar insert básico
echo "3. Testando insert/select..."
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -h localhost -c "
    SELECT 
        p.nome_completo as proprietario,
        a.numero_unidade,
        a.valor_aluguel 
    FROM proprietarios p 
    JOIN apartamentos a ON p.id = a.proprietario_id 
    LIMIT 3;
"

# Teste 4: Verificar performance de índices
echo "4. Verificando índices..."
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -h localhost -c "
    SELECT 
        schemaname,
        tablename,
        indexname,
        indexdef
    FROM pg_indexes 
    WHERE tablename IN ('proprietarios', 'apartamentos', 'contratos')
    ORDER BY tablename, indexname;
"

echo " Testes de conectividade concluídos!"
```

### Comandos de Verificação
```bash
# Instalar PostgreSQL
sudo bash database/setup/install-postgresql.sh

# Criar database e usuário
sudo -u postgres psql -f database/setup/create-database.sql

# Aplicar configurações customizadas
sudo cp database/setup/postgresql.conf /etc/postgresql/15/main/postgresql.conf.custom
sudo systemctl restart postgresql

# Criar indexes
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -f database/setup/create-indexes.sql

# Inserir dados de exemplo
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -f database/seeds/owners.sql
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -f database/seeds/properties.sql

# Testar conectividade
bash database/tests/test-connection.sh

# Verificar performance
PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -c "EXPLAIN ANALYZE SELECT * FROM apartamentos WHERE cidade = 'Florianópolis' AND disponivel = true;"
```

##  Próximas Tasks

- **TASK-002**: Database Models (aplicar Alembic migrations)
- **TASK-041**: Database Migrations Setup

##  Notas de Implementação

- PostgreSQL 15+ para JSON e performance improvements
- Locale pt_BR para formatação correta de dados brasileiros
- Indexes otimizados para queries de busca de imóveis
- Configurações de memory tuning ajustáveis por ambiente
- Backup automático com retenção de 30 dias
- Extensions pg_trgm e unaccent para busca textual avançada
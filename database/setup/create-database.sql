-- database/setup/create-database.sql
-- Script para criação do database e usuário da aplicação de locação

-- Conectar como superusuário postgres
-- Comando: sudo -u postgres psql -f database/setup/create-database.sql

\echo 'Iniciando criação do database rental_website_db...'

-- Criar usuário da aplicação com permissões adequadas
CREATE USER rental_user WITH 
    ENCRYPTED PASSWORD 'rental_pass_2024'
    CREATEDB
    LOGIN;

\echo 'Usuário rental_user criado com sucesso!'

-- Criar database principal da aplicação
CREATE DATABASE rental_website_db
    WITH 
    OWNER = rental_user
    ENCODING = 'UTF8'
    LC_COLLATE = 'pt_BR.UTF-8'
    LC_CTYPE = 'pt_BR.UTF-8'
    TABLESPACE = pg_default
    CONNECTION_LIMIT = -1
    TEMPLATE template0;

\echo 'Database rental_website_db criado!'

-- Conceder privilégios no database
GRANT ALL PRIVILEGES ON DATABASE rental_website_db TO rental_user;

-- Conectar ao database criado
\c rental_website_db;

\echo 'Conectado ao database rental_website_db'

-- Conceder privilégios completos no schema public
GRANT ALL ON SCHEMA public TO rental_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO rental_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO rental_user;

-- Configurar permissões padrão para objetos futuros
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO rental_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO rental_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON FUNCTIONS TO rental_user;

-- Alterar owner do schema public
ALTER SCHEMA public OWNER TO rental_user;

\echo 'Permissões configuradas para rental_user'

-- Instalar extensões úteis para a aplicação
CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA public;
\echo 'Extensão uuid-ossp instalada'

CREATE EXTENSION IF NOT EXISTS "pg_trgm" WITH SCHEMA public;
\echo 'Extensão pg_trgm instalada (busca textual)'

CREATE EXTENSION IF NOT EXISTS "unaccent" WITH SCHEMA public;
\echo 'Extensão unaccent instalada (busca sem acentos)'

-- Configurar timezone padrão brasileiro
SET timezone = 'America/Sao_Paulo';
ALTER DATABASE rental_website_db SET timezone = 'America/Sao_Paulo';

\echo 'Timezone configurado para America/Sao_Paulo'

-- Configurar locale brasileiro para formatação
ALTER DATABASE rental_website_db SET lc_monetary = 'pt_BR.UTF-8';
ALTER DATABASE rental_website_db SET lc_numeric = 'pt_BR.UTF-8';
ALTER DATABASE rental_website_db SET lc_time = 'pt_BR.UTF-8';

-- Configurar busca textual em português
ALTER DATABASE rental_website_db SET default_text_search_config = 'pg_catalog.portuguese';

\echo 'Configurações brasileiras aplicadas'

-- Verificar criação do database
SELECT 
    datname as database_name,
    datdba::regrole as owner,
    encoding,
    datcollate as collation,
    datctype as character_type
FROM pg_database 
WHERE datname = 'rental_website_db';

-- Verificar extensões instaladas
\dx

-- Verificar usuários e permissões
\du rental_user

\echo ''
\echo ' Database rental_website_db criado com sucesso!'
\echo ''
\echo ' Próximos passos:'
\echo '1. Aplicar migrações Alembic: cd backend && alembic upgrade head'
\echo '2. Criar indexes de performance: psql -U rental_user -d rental_website_db -f database/setup/create-indexes.sql'
\echo '3. Inserir dados de exemplo: psql -U rental_user -d rental_website_db -f database/seeds/seed-data.sql'
\echo ''
\echo ' Para conectar:'
\echo '   PGPASSWORD=rental_pass_2024 psql -U rental_user -d rental_website_db -h localhost'
\echo ''
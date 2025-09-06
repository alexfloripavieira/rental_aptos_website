#!/bin/bash
# database/seeds/seed-data.sh
# Script master para inserir todos os dados de exemplo

set -e  # Exit on error

# =============================================
# CONFIGURAÇÕES
# =============================================
DB_NAME="rental_website_db"
DB_USER="rental_user"
DB_HOST="localhost"

# =============================================
# FUNÇÕES AUXILIARES
# =============================================

# Função para logging com timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Função para verificar conectividade
check_database() {
    if ! PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "SELECT 1;" > /dev/null 2>&1; then
        log " ERRO: Não foi possível conectar ao database $DB_NAME"
        log " Verifique se:"
        log "   - PostgreSQL está rodando: sudo systemctl status postgresql"
        log "   - Database existe: sudo -u postgres psql -c \"\\l\""
        log "   - PGPASSWORD está definida: export PGPASSWORD=rental_pass_2024"
        exit 1
    fi
    log " Conexão com database verificada"
}

# Função para executar script SQL
execute_sql_file() {
    local file_path=$1
    local description=$2
    
    log " Executando: $description"
    log "   Arquivo: $(basename $file_path)"
    
    if [ ! -f "$file_path" ]; then
        log " ERRO: Arquivo não encontrado: $file_path"
        return 1
    fi
    
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -f "$file_path"
    
    if [ $? -eq 0 ]; then
        log " $description - Concluído"
        return 0
    else
        log " ERRO: Falha ao executar $description"
        return 1
    fi
}

# Função para verificar se tabelas existem
check_tables() {
    log " Verificando se as tabelas existem..."
    
    local required_tables=("proprietarios" "apartamentos" "contratos" "usuarios" "arquivos_uploaded")
    local missing_tables=()
    
    for table in "${required_tables[@]}"; do
        local exists=$(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='$table';")
        
        if [ "$exists" = "0" ]; then
            missing_tables+=("$table")
        fi
    done
    
    if [ ${#missing_tables[@]} -ne 0 ]; then
        log " ERRO: Tabelas não encontradas: ${missing_tables[*]}"
        log " Execute as migrações primeiro: cd backend && alembic upgrade head"
        exit 1
    fi
    
    log " Todas as tabelas necessárias existem"
}

# Função para limpar dados existentes (opcional)
clean_existing_data() {
    log " Limpando dados existentes..."
    
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
        -- Desabilitar foreign key checks temporariamente
        SET session_replication_role = replica;
        
        -- Limpar dados na ordem correta (respeitar foreign keys)
        DELETE FROM contratos;
        DELETE FROM apartamentos;
        DELETE FROM proprietarios;  
        DELETE FROM usuarios;
        DELETE FROM arquivos_uploaded;
        
        -- Reabilitar foreign key checks
        SET session_replication_role = DEFAULT;
    "
    
    if [ $? -eq 0 ]; then
        log " Dados existentes limpos"
    else
        log " Aviso: Erro ao limpar dados existentes (pode ser normal se tabelas estavam vazias)"
    fi
}

# Função para mostrar estatísticas finais
show_final_stats() {
    log " Estatísticas finais:"
    
    echo ""
    echo "=== RESUMO DOS DADOS INSERIDOS ==="
    
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
        SELECT 
            'Proprietários' as tabela,
            COUNT(*) as total,
            COUNT(CASE WHEN ativo = true THEN 1 END) as ativos
        FROM proprietarios
        
        UNION ALL
        
        SELECT 
            'Apartamentos' as tabela,
            COUNT(*) as total,
            COUNT(CASE WHEN disponivel = true THEN 1 END) as disponiveis
        FROM apartamentos
        
        UNION ALL
        
        SELECT 
            'Usuários' as tabela,
            COUNT(*) as total,
            COUNT(CASE WHEN ativo = true THEN 1 END) as ativos
        FROM usuarios
        
        ORDER BY tabela;
    "
    
    echo ""
    echo "=== APARTAMENTOS POR CIDADE ==="
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
        SELECT 
            cidade,
            COUNT(*) as total_apartamentos,
            ROUND(AVG(valor_aluguel), 2) as preco_medio
        FROM apartamentos
        GROUP BY cidade
        ORDER BY cidade;
    "
}

# =============================================
# SCRIPT PRINCIPAL
# =============================================

log " Iniciando inserção de dados de exemplo"
log "Database: $DB_NAME | User: $DB_USER | Host: $DB_HOST"

# Verificar se PGPASSWORD está definida
if [ -z "$PGPASSWORD" ]; then
    log " ERRO: Variável PGPASSWORD não definida"
    log "Execute: export PGPASSWORD=rental_pass_2024"
    exit 1
fi

# Verificações iniciais
check_database
check_tables

# Perguntar se deve limpar dados existentes
echo ""
echo "  Deseja limpar os dados existentes antes de inserir os novos?"
echo "   Isso irá APAGAR todos os dados atuais das tabelas!"
read -p "Limpar dados existentes? (y/N): " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    clean_existing_data
else
    log " Mantendo dados existentes, inserindo apenas novos"
fi

echo ""
log " Iniciando inserção dos dados de exemplo..."

# Diretório atual do script
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Executar scripts de seed na ordem correta (respeitando foreign keys)

# 1. Proprietários (sem dependências)
execute_sql_file "$SCRIPT_DIR/owners.sql" "Proprietários"

# 2. Apartamentos (depende de proprietários)  
execute_sql_file "$SCRIPT_DIR/properties.sql" "Apartamentos"

# 3. Usuários do sistema (sem dependências)
execute_sql_file "$SCRIPT_DIR/users.sql" "Usuários do sistema"

# Nota: Contratos não estão incluídos por enquanto, pois precisam de dados mais complexos
# Adicionar depois se necessário

echo ""
log " Todos os dados de exemplo foram inseridos com sucesso!"

# Mostrar estatísticas finais
show_final_stats

echo ""
log " Próximos passos:"
log "1. Testar conexão: PGPASSWORD=$PGPASSWORD psql -U $DB_USER -d $DB_NAME -h $DB_HOST"
log "2. Executar aplicação: cd backend && uvicorn app.main:app --reload"
log "3. Acessar documentação: http://localhost:8000/docs"

echo ""
log " Credenciais de teste:"
log "   Admin: admin@rental.com / admin123"
log "   Gerente: gerente@rental.com / admin123"
log "   Assistente: assistente@rental.com / admin123"

echo ""
log " Seed data concluído com sucesso!"
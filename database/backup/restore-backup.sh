#!/bin/bash
# database/backup/restore-backup.sh
# Script para restore de backups do Sistema de Locação

set -e  # Exit on error

# =============================================
# CONFIGURAÇÕES
# =============================================
DB_NAME="rental_website_db"
DB_USER="rental_user"
DB_HOST="localhost"
DB_PORT="5432"
BACKUP_BASE_DIR="/var/backups/rental-website"

# =============================================
# FUNÇÕES AUXILIARES
# =============================================

# Função para logging com timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Função para mostrar uso do script
show_usage() {
    echo ""
    echo " USO: $0 [OPÇÕES] <arquivo_backup>"
    echo ""
    echo "OPÇÕES:"
    echo "  -h, --help              Mostrar esta ajuda"
    echo "  -l, --list              Listar backups disponíveis"
    echo "  -f, --force             Forçar restore (sem confirmação)"
    echo "  -c, --clean             Limpar database antes do restore"
    echo "  -d, --database NAME     Nome do database (padrão: $DB_NAME)"
    echo "  -u, --user USER         Usuário do database (padrão: $DB_USER)"
    echo "  -H, --host HOST         Host do database (padrão: $DB_HOST)"
    echo ""
    echo "EXEMPLOS:"
    echo "  $0 -l                                    # Listar backups"
    echo "  $0 backup_daily_20240904_143022.sql.gz  # Restore de backup SQL"
    echo "  $0 backup_weekly_20240901_000001.pgdump # Restore de backup binário"
    echo "  $0 -f -c /path/to/backup.sql            # Restore forçado com limpeza"
    echo ""
}

# Função para listar backups disponíveis
list_backups() {
    log "📋 Backups disponíveis:"
    echo ""
    
    echo "=== BACKUPS DIÁRIOS ==="
    if ls "$BACKUP_BASE_DIR"/daily/backup_* 1> /dev/null 2>&1; then
        ls -lah "$BACKUP_BASE_DIR"/daily/backup_* | tail -10
    else
        echo "Nenhum backup diário encontrado"
    fi
    
    echo ""
    echo "=== BACKUPS SEMANAIS ==="
    if ls "$BACKUP_BASE_DIR"/weekly/backup_* 1> /dev/null 2>&1; then
        ls -lah "$BACKUP_BASE_DIR"/weekly/backup_*
    else
        echo "Nenhum backup semanal encontrado"
    fi
    
    echo ""
    echo "=== BACKUPS MENSAIS ==="
    if ls "$BACKUP_BASE_DIR"/monthly/backup_* 1> /dev/null 2>&1; then
        ls -lah "$BACKUP_BASE_DIR"/monthly/backup_*
    else
        echo "Nenhum backup mensal encontrado"
    fi
    
    echo ""
    log " Dica: Use o nome completo do arquivo ou caminho relativo"
}

# Função para verificar se arquivo existe
check_backup_file() {
    local backup_file=$1
    
    # Se não é um caminho absoluto, procurar nos diretórios de backup
    if [[ "$backup_file" != /* ]]; then
        # Procurar nos diretórios padrão
        local found_file=""
        
        for dir in "$BACKUP_BASE_DIR/daily" "$BACKUP_BASE_DIR/weekly" "$BACKUP_BASE_DIR/monthly"; do
            if [ -f "$dir/$backup_file" ]; then
                found_file="$dir/$backup_file"
                break
            fi
        done
        
        if [ -n "$found_file" ]; then
            backup_file="$found_file"
        fi
    fi
    
    if [ ! -f "$backup_file" ]; then
        log " ERRO: Arquivo de backup não encontrado: $backup_file"
        log " Execute '$0 -l' para listar backups disponíveis"
        exit 1
    fi
    
    echo "$backup_file"
}

# Função para detectar tipo do backup
detect_backup_type() {
    local backup_file=$1
    
    if [[ "$backup_file" == *.sql.gz ]] || [[ "$backup_file" == *.sql ]]; then
        echo "sql"
    elif [[ "$backup_file" == *.pgdump ]] || [[ "$backup_file" == *.dump ]]; then
        echo "pgdump"
    else
        # Tentar detectar pelo conteúdo
        if file "$backup_file" | grep -q "gzip"; then
            # É comprimido, descomprimir temporariamente para verificar
            if zcat "$backup_file" 2>/dev/null | head -1 | grep -q "PostgreSQL"; then
                echo "pgdump"
            else
                echo "sql"
            fi
        elif file "$backup_file" | grep -q "PostgreSQL"; then
            echo "pgdump"
        else
            echo "sql"
        fi
    fi
}

# Função para verificar se database existe
check_database_exists() {
    local db_name=$1
    
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$db_name'" | grep -q 1
}

# Função para criar database se não existir
create_database_if_needed() {
    local db_name=$1
    
    if ! check_database_exists "$db_name"; then
        log " Database $db_name não existe, criando..."
        PGPASSWORD=$PGPASSWORD createdb -h $DB_HOST -U $DB_USER -O $DB_USER "$db_name"
        log " Database $db_name criado"
    else
        log " Database $db_name já existe"
    fi
}

# Função para limpar database
clean_database() {
    local db_name=$1
    
    log " Limpando database $db_name..."
    
    # Primeiro, desconectar todas as conexões ativas
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U postgres -d postgres -c "
        SELECT pg_terminate_backend(pg_stat_activity.pid)
        FROM pg_stat_activity
        WHERE pg_stat_activity.datname = '$db_name'
          AND pid <> pg_backend_pid();
    " > /dev/null 2>&1 || true
    
    # Dropar e recriar o database
    PGPASSWORD=$PGPASSWORD dropdb -h $DB_HOST -U $DB_USER --if-exists "$db_name"
    PGPASSWORD=$PGPASSWORD createdb -h $DB_HOST -U $DB_USER -O $DB_USER "$db_name"
    
    log " Database limpo e recriado"
}

# Função para fazer restore de backup SQL
restore_sql_backup() {
    local backup_file=$1
    local db_name=$2
    
    log " Executando restore de backup SQL..."
    
    if [[ "$backup_file" == *.gz ]]; then
        log "🗜️ Descomprimindo e restaurando..."
        zcat "$backup_file" | PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d "$db_name" -v ON_ERROR_STOP=1
    else
        log " Restaurando arquivo SQL..."
        PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d "$db_name" -v ON_ERROR_STOP=1 -f "$backup_file"
    fi
}

# Função para fazer restore de backup binário
restore_pgdump_backup() {
    local backup_file=$1
    local db_name=$2
    
    log "📦 Executando restore de backup binário..."
    
    PGPASSWORD=$PGPASSWORD pg_restore -h $DB_HOST -U $DB_USER \
        --clean \
        --if-exists \
        --no-owner \
        --no-privileges \
        --dbname="$db_name" \
        --verbose \
        "$backup_file"
}

# Função para confirmar ação destrutiva
confirm_action() {
    local message=$1
    
    if [ "$FORCE_RESTORE" = "true" ]; then
        return 0
    fi
    
    echo ""
    echo "  $message"
    read -p "Tem certeza que deseja continuar? (y/N): " -n 1 -r
    echo ""
    
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log " Operação cancelada pelo usuário"
        exit 0
    fi
}

# =============================================
# PARSING DE ARGUMENTOS
# =============================================
FORCE_RESTORE=false
CLEAN_DATABASE=false
BACKUP_FILE=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_usage
            exit 0
            ;;
        -l|--list)
            list_backups
            exit 0
            ;;
        -f|--force)
            FORCE_RESTORE=true
            shift
            ;;
        -c|--clean)
            CLEAN_DATABASE=true
            shift
            ;;
        -d|--database)
            DB_NAME="$2"
            shift 2
            ;;
        -u|--user)
            DB_USER="$2"
            shift 2
            ;;
        -H|--host)
            DB_HOST="$2"
            shift 2
            ;;
        -*)
            log " ERRO: Opção desconhecida $1"
            show_usage
            exit 1
            ;;
        *)
            if [ -z "$BACKUP_FILE" ]; then
                BACKUP_FILE="$1"
            else
                log " ERRO: Múltiplos arquivos especificados"
                show_usage
                exit 1
            fi
            shift
            ;;
    esac
done

# =============================================
# VALIDAÇÕES INICIAIS
# =============================================

if [ -z "$BACKUP_FILE" ]; then
    log " ERRO: Arquivo de backup não especificado"
    show_usage
    exit 1
fi

# Verificar se PGPASSWORD está definida
if [ -z "$PGPASSWORD" ]; then
    log " ERRO: Variável PGPASSWORD não definida"
    log "Execute: export PGPASSWORD=rental_pass_2024"
    exit 1
fi

# =============================================
# SCRIPT PRINCIPAL
# =============================================

log " Iniciando restore do Database Rental Website"
log "Arquivo: $BACKUP_FILE"
log "Database: $DB_NAME | User: $DB_USER | Host: $DB_HOST"

# Verificar e localizar arquivo de backup
BACKUP_FILE=$(check_backup_file "$BACKUP_FILE")
log " Arquivo encontrado: $BACKUP_FILE"

# Detectar tipo do backup
BACKUP_TYPE=$(detect_backup_type "$BACKUP_FILE")
log " Tipo detectado: $BACKUP_TYPE"

# Mostrar informações do backup
BACKUP_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
BACKUP_DATE=$(stat -c %y "$BACKUP_FILE" | cut -d' ' -f1,2 | cut -d'.' -f1)
log " Tamanho: $BACKUP_SIZE | Data: $BACKUP_DATE"

# Confirmação
if [ "$CLEAN_DATABASE" = "true" ]; then
    confirm_action "Esta operação irá APAGAR COMPLETAMENTE o database $DB_NAME e restaurar do backup!"
else
    confirm_action "Esta operação irá restaurar o backup sobre o database $DB_NAME existente!"
fi

# Verificar conectividade
if ! PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d postgres -c "SELECT 1;" > /dev/null 2>&1; then
    log " ERRO: Não foi possível conectar ao PostgreSQL"
    exit 1
fi

# Preparar database
if [ "$CLEAN_DATABASE" = "true" ]; then
    clean_database "$DB_NAME"
else
    create_database_if_needed "$DB_NAME"
fi

# Executar restore baseado no tipo
case $BACKUP_TYPE in
    sql)
        restore_sql_backup "$BACKUP_FILE" "$DB_NAME"
        ;;
    pgdump)
        restore_pgdump_backup "$BACKUP_FILE" "$DB_NAME"
        ;;
    *)
        log " ERRO: Tipo de backup não suportado: $BACKUP_TYPE"
        exit 1
        ;;
esac

# Verificar se restore foi bem-sucedido
if [ $? -eq 0 ]; then
    log " Restore concluído com sucesso!"
    
    # Mostrar estatísticas básicas
    TABLE_COUNT=$(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d "$DB_NAME" -tAc "SELECT count(*) FROM information_schema.tables WHERE table_schema='public';")
    log " Tabelas restauradas: $TABLE_COUNT"
    
    # Executar ANALYZE para atualizar estatísticas
    log " Atualizando estatísticas do database..."
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d "$DB_NAME" -c "ANALYZE;" > /dev/null
    log " Estatísticas atualizadas"
    
else
    log " ERRO: Restore falhou!"
    exit 1
fi

log " Restore do Rental Website concluído com sucesso!"
log " Para conectar: PGPASSWORD=$PGPASSWORD psql -U $DB_USER -d $DB_NAME -h $DB_HOST"
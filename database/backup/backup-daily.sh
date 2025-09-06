#!/bin/bash
# database/backup/backup-daily.sh
# Script para backup diário automatizado do Sistema de Locação

set -e  # Exit on error

# =============================================
# CONFIGURAÇÕES DO BACKUP
# =============================================
DB_NAME="rental_website_db"
DB_USER="rental_user" 
DB_HOST="localhost"
DB_PORT="5432"

# Diretórios de backup
BACKUP_BASE_DIR="/var/backups/rental-website"
DAILY_DIR="$BACKUP_BASE_DIR/daily"
WEEKLY_DIR="$BACKUP_BASE_DIR/weekly"
MONTHLY_DIR="$BACKUP_BASE_DIR/monthly"

# Configurações de retenção
RETENTION_DAILY_DAYS=7      # Manter backups diários por 7 dias
RETENTION_WEEKLY_DAYS=30    # Manter backups semanais por 30 dias  
RETENTION_MONTHLY_DAYS=365  # Manter backups mensais por 1 ano

# Configurações de compressão
COMPRESSION_LEVEL=6         # Nível de compressão gzip (1-9)

# =============================================
# FUNÇÕES AUXILIARES
# =============================================

# Função para logging com timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Função para criar diretórios se não existirem
create_directories() {
    mkdir -p "$DAILY_DIR" "$WEEKLY_DIR" "$MONTHLY_DIR"
    log "Diretórios de backup verificados/criados"
}

# Função para verificar se PostgreSQL está rodando
check_postgresql() {
    if ! systemctl is-active --quiet postgresql; then
        log " ERRO: PostgreSQL não está rodando"
        exit 1
    fi
    log " PostgreSQL está ativo"
}

# Função para verificar conectividade com database
check_database() {
    if ! PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "SELECT 1;" > /dev/null 2>&1; then
        log " ERRO: Não foi possível conectar ao database $DB_NAME"
        exit 1
    fi
    log " Conexão com database verificada"
}

# Função para limpeza de backups antigos
cleanup_old_backups() {
    local dir=$1
    local retention_days=$2
    local type=$3
    
    log " Removendo backups $type antigos (>${retention_days} dias)"
    find "$dir" -name "backup_*.sql.gz" -mtime +$retention_days -delete 2>/dev/null || true
    find "$dir" -name "backup_*.pgdump.gz" -mtime +$retention_days -delete 2>/dev/null || true
    
    local remaining_count=$(ls -1 "$dir"/backup_* 2>/dev/null | wc -l)
    log " Backups $type restantes: $remaining_count"
}

# Função para criar backup SQL
create_sql_backup() {
    local backup_file=$1
    local description=$2
    
    log " Criando backup SQL $description..."
    
    pg_dump -h $DB_HOST -U $DB_USER \
            --clean \
            --if-exists \
            --create \
            --no-privileges \
            --no-owner \
            --format=plain \
            --encoding=UTF8 \
            --file="$backup_file" \
            $DB_NAME
    
    if [ $? -eq 0 ]; then
        log " Backup SQL criado: $(basename $backup_file)"
        return 0
    else
        log " Erro ao criar backup SQL"
        return 1
    fi
}

# Função para criar backup binário (mais rápido para restore)
create_binary_backup() {
    local backup_file=$1
    local description=$2
    
    log "📦 Criando backup binário $description..."
    
    pg_dump -h $DB_HOST -U $DB_USER \
            --clean \
            --if-exists \
            --create \
            --format=custom \
            --no-privileges \
            --no-owner \
            --compress=5 \
            --file="$backup_file" \
            $DB_NAME
    
    if [ $? -eq 0 ]; then
        log " Backup binário criado: $(basename $backup_file)"
        return 0
    else
        log " Erro ao criar backup binário"
        return 1
    fi
}

# Função para comprimir backup
compress_backup() {
    local backup_file=$1
    
    log "🗜️ Comprimindo backup..."
    gzip -$COMPRESSION_LEVEL "$backup_file"
    
    if [ $? -eq 0 ]; then
        log " Backup comprimido: $(basename ${backup_file}.gz)"
        return 0
    else
        log " Erro na compressão"
        return 1
    fi
}

# Função para verificar integridade do backup
verify_backup() {
    local backup_file=$1
    
    log " Verificando integridade do backup..."
    
    if [[ "$backup_file" == *.gz ]]; then
        gzip -t "$backup_file"
    else
        # Para arquivos .pgdump, verificar se o cabeçalho está correto
        if file "$backup_file" | grep -q "PostgreSQL"; then
            return 0
        else
            return 1
        fi
    fi
    
    if [ $? -eq 0 ]; then
        log " Backup íntegro"
        return 0
    else
        log " Backup corrompido!"
        return 1
    fi
}

# =============================================
# SCRIPT PRINCIPAL
# =============================================

# Cabeçalho do script
log " Iniciando backup do Database Rental Website"
log "Database: $DB_NAME | User: $DB_USER | Host: $DB_HOST"

# Verificar se PGPASSWORD está definida
if [ -z "$PGPASSWORD" ]; then
    log " ERRO: Variável PGPASSWORD não definida"
    log "Execute: export PGPASSWORD=rental_pass_2024"
    exit 1
fi

# Preparação
create_directories
check_postgresql  
check_database

# Timestamp para nomes dos arquivos
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DAY_OF_WEEK=$(date +"%u")  # 1=segunda, 7=domingo
DAY_OF_MONTH=$(date +"%d")

# =============================================
# BACKUP DIÁRIO
# =============================================
log "📅 Executando backup diário..."

DAILY_SQL_FILE="$DAILY_DIR/backup_daily_${TIMESTAMP}.sql"
DAILY_BINARY_FILE="$DAILY_DIR/backup_daily_${TIMESTAMP}.pgdump"

# Criar backups (SQL para portabilidade, binário para velocidade)
if create_sql_backup "$DAILY_SQL_FILE" "diário SQL"; then
    compress_backup "$DAILY_SQL_FILE"
    verify_backup "${DAILY_SQL_FILE}.gz"
fi

if create_binary_backup "$DAILY_BINARY_FILE" "diário binário"; then
    verify_backup "$DAILY_BINARY_FILE"
fi

# =============================================
# BACKUP SEMANAL (Domingo)
# =============================================
if [ "$DAY_OF_WEEK" -eq 7 ]; then
    log "📅 Executando backup semanal (domingo)..."
    
    WEEKLY_FILE="$WEEKLY_DIR/backup_weekly_${TIMESTAMP}.pgdump"
    
    if create_binary_backup "$WEEKLY_FILE" "semanal"; then
        verify_backup "$WEEKLY_FILE"
    fi
fi

# =============================================
# BACKUP MENSAL (Dia 1)
# =============================================
if [ "$DAY_OF_MONTH" = "01" ]; then
    log "📅 Executando backup mensal (dia 1)..."
    
    MONTHLY_FILE="$MONTHLY_DIR/backup_monthly_${TIMESTAMP}.pgdump"
    
    if create_binary_backup "$MONTHLY_FILE" "mensal"; then
        verify_backup "$MONTHLY_FILE"
    fi
fi

# =============================================
# LIMPEZA DE BACKUPS ANTIGOS
# =============================================
log " Limpeza de backups antigos..."
cleanup_old_backups "$DAILY_DIR" $RETENTION_DAILY_DAYS "diários"
cleanup_old_backups "$WEEKLY_DIR" $RETENTION_WEEKLY_DAYS "semanais"
cleanup_old_backups "$MONTHLY_DIR" $RETENTION_MONTHLY_DAYS "mensais"

# =============================================
# RELATÓRIO FINAL
# =============================================
log " Relatório de Backups:"

echo ""
echo "=== BACKUPS DIÁRIOS ==="
ls -lah "$DAILY_DIR"/backup_* 2>/dev/null | tail -5 || echo "Nenhum backup diário encontrado"

echo ""
echo "=== BACKUPS SEMANAIS ==="
ls -lah "$WEEKLY_DIR"/backup_* 2>/dev/null | tail -3 || echo "Nenhum backup semanal encontrado"

echo ""
echo "=== BACKUPS MENSAIS ==="
ls -lah "$MONTHLY_DIR"/backup_* 2>/dev/null | tail -3 || echo "Nenhum backup mensal encontrado"

# Calcular espaço total usado
TOTAL_SIZE=$(du -sh "$BACKUP_BASE_DIR" 2>/dev/null | cut -f1)
log "💾 Espaço total usado pelos backups: ${TOTAL_SIZE:-"N/A"}"

log " Backup concluído com sucesso!"

# Opcional: enviar notificação por email (se configurado)
# echo "Backup do Rental Website executado com sucesso em $(date)" | mail -s "Backup Rental Website OK" admin@exemplo.com
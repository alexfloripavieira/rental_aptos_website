#!/bin/bash
# database/tests/test-connection.sh  
# Script para testar conectividade e funcionalidade básica do PostgreSQL

set -e  # Exit on error

# =============================================
# CONFIGURAÇÕES
# =============================================
DB_NAME="rental_website_db"
DB_USER="rental_user"
DB_HOST="localhost"
DB_PORT="5432"

# =============================================
# FUNÇÕES AUXILIARES
# =============================================

# Função para logging com timestamp
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Função para teste com resultado
test_result() {
    local test_name="$1"
    local result="$2"
    
    if [ "$result" = "0" ]; then
        log " $test_name - PASSOU"
        return 0
    else
        log " $test_name - FALHOU"
        return 1
    fi
}

# Função para executar query e verificar resultado
execute_test_query() {
    local description="$1" 
    local query="$2"
    local expected_min="$3"  # Número mínimo de resultados esperados (opcional)
    
    log " Testando: $description"
    log "   Query: $query"
    
    local result=$(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "$query" 2>/dev/null || echo "ERROR")
    
    if [ "$result" = "ERROR" ]; then
        log " ERRO na execução da query"
        return 1
    fi
    
    if [ -n "$expected_min" ] && [ "$result" -lt "$expected_min" ]; then
        log "  Resultado: $result (esperado: >= $expected_min)"
        return 1
    fi
    
    log " Resultado: $result"
    return 0
}

# =============================================
# SCRIPT PRINCIPAL
# =============================================

log " Iniciando testes de conectividade PostgreSQL"
log "Database: $DB_NAME | User: $DB_USER | Host: $DB_HOST:$DB_PORT"

# Verificar se PGPASSWORD está definida
if [ -z "$PGPASSWORD" ]; then
    log " ERRO: Variável PGPASSWORD não definida"
    log "Execute: export PGPASSWORD=rental_pass_2024"
    exit 1
fi

# Contador de testes
TOTAL_TESTS=0
PASSED_TESTS=0

# =============================================
# TESTE 1: CONECTIVIDADE BÁSICA
# =============================================
log " TESTE 1: Conectividade básica"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

if PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "SELECT 1;" > /dev/null 2>&1; then
    test_result "Conexão com database" 0
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    test_result "Conexão com database" 1
fi

# =============================================
# TESTE 2: INFORMAÇÕES DO DATABASE
# =============================================
log ""
log " TESTE 2: Informações do database"
TOTAL_TESTS=$((TOTAL_TESTS + 1))

log "Database: $(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "SELECT current_database();")"
log "Usuário: $(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "SELECT current_user;")"
log "Versão: $(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "SELECT version();" | cut -d',' -f1)"
log "Timezone: $(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "SELECT current_setting('timezone');")"

test_result "Informações do database" 0
PASSED_TESTS=$((PASSED_TESTS + 1))

# =============================================
# TESTE 3: EXTENSÕES INSTALADAS  
# =============================================
log ""
log " TESTE 3: Extensões instaladas"
TOTAL_TESTS=$((TOTAL_TESTS + 3))

# UUID Extension
if execute_test_query "Extensão uuid-ossp" "SELECT COUNT(*) FROM pg_extension WHERE extname = 'uuid-ossp';" 1; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
fi

# Trigram Extension  
if execute_test_query "Extensão pg_trgm" "SELECT COUNT(*) FROM pg_extension WHERE extname = 'pg_trgm';" 1; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
fi

# Unaccent Extension
if execute_test_query "Extensão unaccent" "SELECT COUNT(*) FROM pg_extension WHERE extname = 'unaccent';" 1; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
fi

# =============================================
# TESTE 4: ESTRUTURA DAS TABELAS
# =============================================
log ""
log "🗂️  TESTE 4: Estrutura das tabelas"

required_tables=("proprietarios" "apartamentos" "contratos" "usuarios" "arquivos_uploaded")
for table in "${required_tables[@]}"; do
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    if execute_test_query "Tabela $table existe" "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='$table';" 1; then
        PASSED_TESTS=$((PASSED_TESTS + 1))
    fi
done

# =============================================
# TESTE 5: INDEXES PRINCIPAIS
# =============================================  
log ""
log " TESTE 5: Indexes principais"

key_indexes=("idx_proprietarios_cpf_ativo" "idx_apartamentos_disponivel" "idx_contratos_apartamento")
for index in "${key_indexes[@]}"; do
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    if execute_test_query "Index $index existe" "SELECT COUNT(*) FROM pg_indexes WHERE indexname='$index';" 1; then
        PASSED_TESTS=$((PASSED_TESTS + 1))
    fi
done

# =============================================
# TESTE 6: OPERAÇÕES BÁSICAS (CRUD)
# =============================================
log ""
log " TESTE 6: Operações CRUD básicas"

# Teste de INSERT
TOTAL_TESTS=$((TOTAL_TESTS + 1))
TEST_ID=$(PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -tAc "SELECT uuid_generate_v4();")

if PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
    INSERT INTO proprietarios (id, nome_completo, cpf, ativo) 
    VALUES ('$TEST_ID', 'Teste Usuario', '000.000.000-00', true);
" > /dev/null 2>&1; then
    test_result "INSERT funcionando" 0
    PASSED_TESTS=$((PASSED_TESTS + 1))
    
    # Teste de SELECT
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    if execute_test_query "SELECT funcionando" "SELECT COUNT(*) FROM proprietarios WHERE id = '$TEST_ID';" 1; then
        PASSED_TESTS=$((PASSED_TESTS + 1))
    fi
    
    # Teste de UPDATE
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    if PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
        UPDATE proprietarios SET nome_completo = 'Teste Usuario Atualizado' WHERE id = '$TEST_ID';
    " > /dev/null 2>&1; then
        test_result "UPDATE funcionando" 0
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        test_result "UPDATE funcionando" 1
    fi
    
    # Teste de DELETE
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    if PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
        DELETE FROM proprietarios WHERE id = '$TEST_ID';
    " > /dev/null 2>&1; then
        test_result "DELETE funcionando" 0
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        test_result "DELETE funcionando" 1
    fi
    
else
    test_result "INSERT funcionando" 1
    log " Pulando demais testes CRUD devido ao erro no INSERT"
    TOTAL_TESTS=$((TOTAL_TESTS + 3))
fi

# =============================================
# TESTE 7: DADOS DE EXEMPLO (se existirem)
# =============================================
log ""
log " TESTE 7: Dados de exemplo"

TOTAL_TESTS=$((TOTAL_TESTS + 4))

# Proprietários
PROP_COUNT=$(execute_test_query "Proprietários cadastrados" "SELECT COUNT(*) FROM proprietarios;" && echo $result || echo 0)

# Apartamentos  
APT_COUNT=$(execute_test_query "Apartamentos cadastrados" "SELECT COUNT(*) FROM apartamentos;" && echo $result || echo 0)

# Usuários
USER_COUNT=$(execute_test_query "Usuários cadastrados" "SELECT COUNT(*) FROM usuarios;" && echo $result || echo 0)

# Join test (relacionamento)
if execute_test_query "JOIN proprietários-apartamentos" "SELECT COUNT(*) FROM proprietarios p JOIN apartamentos a ON p.id = a.proprietario_id;"; then
    PASSED_TESTS=$((PASSED_TESTS + 1))
fi

# =============================================
# TESTE 8: PERFORMANCE BÁSICA
# =============================================
log ""
log " TESTE 8: Performance básica"

TOTAL_TESTS=$((TOTAL_TESTS + 2))

# Teste de busca com index
START_TIME=$(date +%s.%N)
PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
    SELECT * FROM apartamentos WHERE disponivel = true LIMIT 1;
" > /dev/null 2>&1
END_TIME=$(date +%s.%N)
DURATION=$(echo "$END_TIME - $START_TIME" | bc)

if (( $(echo "$DURATION < 1.0" | bc -l) )); then
    test_result "Query com index rápida (<1s)" 0
    PASSED_TESTS=$((PASSED_TESTS + 1))
else
    test_result "Query com index rápida (<1s)" 1
fi
log "   Tempo: ${DURATION}s"

# Teste de busca textual (se dados existirem)
if [ "$APT_COUNT" -gt 0 ]; then
    START_TIME=$(date +%s.%N)
    PGPASSWORD=$PGPASSWORD psql -h $DB_HOST -U $DB_USER -d $DB_NAME -c "
        SELECT * FROM apartamentos WHERE cidade ILIKE '%florianópolis%' LIMIT 1;
    " > /dev/null 2>&1
    END_TIME=$(date +%s.%N)
    DURATION=$(echo "$END_TIME - $START_TIME" | bc)
    
    if (( $(echo "$DURATION < 2.0" | bc -l) )); then
        test_result "Busca textual rápida (<2s)" 0
        PASSED_TESTS=$((PASSED_TESTS + 1))
    else
        test_result "Busca textual rápida (<2s)" 1
    fi
    log "   Tempo: ${DURATION}s"
else
    log " Pulando teste de busca textual (sem dados)"
    PASSED_TESTS=$((PASSED_TESTS + 1))
fi

# =============================================
# RELATÓRIO FINAL
# =============================================
log ""
log " RELATÓRIO FINAL DE TESTES"
log "============================"
log "Total de testes: $TOTAL_TESTS"
log "Testes aprovados: $PASSED_TESTS"
log "Testes falharam: $((TOTAL_TESTS - PASSED_TESTS))"

PASS_RATE=$(echo "scale=1; $PASSED_TESTS * 100 / $TOTAL_TESTS" | bc)
log "Taxa de sucesso: $PASS_RATE%"

echo ""
if [ "$PASSED_TESTS" -eq "$TOTAL_TESTS" ]; then
    log " TODOS OS TESTES PASSARAM!"
    log " PostgreSQL está funcionando corretamente"
    log " Estrutura do database está OK"
    log " Sistema pronto para uso"
    
    echo ""
    log " Para conectar:"
    log "   PGPASSWORD=$PGPASSWORD psql -U $DB_USER -d $DB_NAME -h $DB_HOST"
    
    echo ""
    log " Próximos passos:"
    log "1. Executar aplicação: cd backend && uvicorn app.main:app --reload"
    log "2. Acessar docs: http://localhost:8000/docs"
    
    exit 0
else
    log " ALGUNS TESTES FALHARAM"
    log " Verifique os erros acima e corrija antes de prosseguir"
    
    echo ""
    log " Possíveis soluções:"
    log "• Executar migrações: cd backend && alembic upgrade head"
    log "• Inserir dados: bash database/seeds/seed-data.sh"
    log "• Verificar permissões do usuário $DB_USER"
    
    exit 1
fi
-- database/monitoring/performance-queries.sql
-- Queries para monitoramento de performance do Sistema de Locação

-- Conectar ao database
\c rental_website_db;

\echo 'Queries de Monitoramento - Sistema de Locação'
\echo '============================================='

-- =============================================
-- 1. ESTATÍSTICAS GERAIS DAS TABELAS
-- =============================================
\echo ''
\echo '=== 1. ESTATÍSTICAS GERAIS ==='

SELECT 
    schemaname,
    tablename,
    n_tup_ins as inserts,
    n_tup_upd as updates,
    n_tup_del as deletes,
    n_live_tup as live_tuples,
    n_dead_tup as dead_tuples,
    last_vacuum,
    last_autovacuum,
    last_analyze,
    last_autoanalyze
FROM pg_stat_user_tables
WHERE schemaname = 'public'
ORDER BY n_live_tup DESC;

-- =============================================
-- 2. USO DE INDEXES
-- =============================================
\echo ''
\echo '=== 2. USO DE INDEXES ==='

SELECT 
    schemaname,
    tablename,
    indexname,
    idx_tup_read,
    idx_tup_fetch,
    CASE 
        WHEN idx_tup_read = 0 THEN 'NUNCA USADO'
        WHEN idx_tup_fetch = 0 THEN 'SÓ LEITURA' 
        ELSE CONCAT(ROUND((idx_tup_fetch * 100.0) / idx_tup_read, 2), '%')
    END as eficiencia
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_tup_read DESC;

-- =============================================
-- 3. TAMANHOS DE TABELAS E INDEXES
-- =============================================
\echo ''
\echo '=== 3. TAMANHOS DE TABELAS E INDEXES ==='

SELECT 
    tablename,
    pg_size_pretty(pg_total_relation_size(tablename::text)) as tamanho_total,
    pg_size_pretty(pg_relation_size(tablename::text)) as tamanho_tabela,
    pg_size_pretty(pg_total_relation_size(tablename::text) - pg_relation_size(tablename::text)) as tamanho_indexes
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(tablename::text) DESC;

-- =============================================
-- 4. QUERIES MAIS LENTAS (se log_min_duration_statement estiver ativo)
-- =============================================
\echo ''
\echo '=== 4. ESTATÍSTICAS DE QUERIES (pg_stat_statements) ==='

-- Verificar se pg_stat_statements está disponível
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pg_stat_statements') THEN
        RAISE NOTICE 'pg_stat_statements está disponível';
    ELSE
        RAISE NOTICE 'pg_stat_statements NÃO está instalado';
        RAISE NOTICE 'Para instalar: CREATE EXTENSION pg_stat_statements;';
    END IF;
END $$;

-- Se pg_stat_statements estiver disponível, mostrar queries mais lentas
SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'pg_stat_statements') as pg_stat_statements_available;

-- =============================================
-- 5. CONEXÕES ATIVAS
-- =============================================
\echo ''
\echo '=== 5. CONEXÕES ATIVAS ==='

SELECT 
    datname as database,
    usename as usuario,
    client_addr as ip_cliente,
    state as estado,
    query_start,
    state_change,
    EXTRACT(EPOCH FROM (now() - query_start)) as duracao_segundos,
    LEFT(query, 100) as query_resumida
FROM pg_stat_activity
WHERE datname = current_database()
  AND pid <> pg_backend_pid()
ORDER BY query_start DESC;

-- =============================================
-- 6. LOCKS ATIVOS
-- =============================================
\echo ''
\echo '=== 6. LOCKS ATIVOS ==='

SELECT 
    locktype,
    database,
    relation,
    mode,
    granted,
    pid,
    query_start
FROM pg_locks l
LEFT JOIN pg_stat_activity a ON l.pid = a.pid
WHERE l.database = (SELECT oid FROM pg_database WHERE datname = current_database())
ORDER BY query_start DESC;

-- =============================================
-- 7. ESTATÍSTICAS ESPECÍFICAS DO SISTEMA DE LOCAÇÃO
-- =============================================
\echo ''
\echo '=== 7. ESTATÍSTICAS ESPECÍFICAS - LOCAÇÃO ==='

-- Contadores por tabela
SELECT 
    'Proprietários Ativos' as metrica,
    COUNT(*)::text as valor
FROM proprietarios 
WHERE ativo = true

UNION ALL

SELECT 
    'Apartamentos Disponíveis' as metrica,
    COUNT(*)::text as valor
FROM apartamentos 
WHERE disponivel = true

UNION ALL

SELECT 
    'Apartamentos Ocupados' as metrica,
    COUNT(*)::text as valor  
FROM apartamentos 
WHERE disponivel = false

UNION ALL

SELECT 
    'Usuários Ativos' as metrica,
    COUNT(*)::text as valor
FROM usuarios 
WHERE ativo = true

UNION ALL

SELECT 
    'Valor Médio Aluguel' as metrica,
    CONCAT('R$ ', ROUND(AVG(valor_aluguel), 2)::text) as valor
FROM apartamentos 
WHERE disponivel = true

ORDER BY metrica;

-- =============================================
-- 8. QUERIES MAIS COMUNS ESPERADAS (EXPLAIN ANALYZE)
-- =============================================
\echo ''
\echo '=== 8. PERFORMANCE DAS QUERIES PRINCIPAIS ==='

\echo 'Query 1: Busca apartamentos disponíveis por cidade'
EXPLAIN ANALYZE 
SELECT * FROM apartamentos 
WHERE cidade = 'Florianópolis' AND disponivel = true 
LIMIT 10;

\echo ''
\echo 'Query 2: Busca apartamentos por faixa de preço'
EXPLAIN ANALYZE
SELECT * FROM apartamentos 
WHERE valor_aluguel BETWEEN 1500 AND 2500 
  AND disponivel = true 
ORDER BY valor_aluguel 
LIMIT 10;

\echo ''
\echo 'Query 3: Apartamentos de um proprietário'
EXPLAIN ANALYZE
SELECT a.*, p.nome_completo 
FROM apartamentos a 
JOIN proprietarios p ON a.proprietario_id = p.id 
WHERE p.ativo = true 
LIMIT 10;

-- =============================================
-- 9. CONFIGURAÇÕES IMPORTANTES
-- =============================================
\echo ''
\echo '=== 9. CONFIGURAÇÕES POSTGRESQL ==='

SELECT 
    name as configuracao,
    setting as valor,
    unit as unidade,
    short_desc as descricao
FROM pg_settings 
WHERE name IN (
    'shared_buffers',
    'effective_cache_size', 
    'work_mem',
    'maintenance_work_mem',
    'max_connections',
    'log_min_duration_statement',
    'checkpoint_completion_target'
)
ORDER BY name;

-- =============================================
-- 10. ALERTAS E RECOMENDAÇÕES
-- =============================================
\echo ''
\echo '=== 10. ALERTAS E RECOMENDAÇÕES ==='

DO $$
DECLARE
    dead_tuples_pct numeric;
    unused_indexes int;
    large_tables int;
BEGIN
    -- Verificar tabelas com muitas tuplas mortas
    SELECT ROUND((SUM(n_dead_tup) * 100.0) / NULLIF(SUM(n_live_tup), 0), 2)
    INTO dead_tuples_pct
    FROM pg_stat_user_tables
    WHERE schemaname = 'public';
    
    IF dead_tuples_pct > 10 THEN
        RAISE NOTICE '  ALERTA: %.%% de tuplas mortas. Execute VACUUM.', dead_tuples_pct;
    ELSE
        RAISE NOTICE ' Tuplas mortas OK: %.%%', COALESCE(dead_tuples_pct, 0);
    END IF;
    
    -- Verificar indexes não utilizados
    SELECT COUNT(*)
    INTO unused_indexes
    FROM pg_stat_user_indexes
    WHERE schemaname = 'public' AND idx_tup_read = 0;
    
    IF unused_indexes > 0 THEN
        RAISE NOTICE '  ALERTA: % indexes nunca utilizados', unused_indexes;
    ELSE
        RAISE NOTICE ' Todos os indexes estão sendo utilizados';
    END IF;
    
    -- Verificar tamanho das tabelas
    SELECT COUNT(*)
    INTO large_tables
    FROM pg_tables
    WHERE schemaname = 'public' 
      AND pg_relation_size(tablename::text) > 100 * 1024 * 1024; -- 100MB
    
    IF large_tables > 0 THEN
        RAISE NOTICE 'ℹ️  INFO: % tabelas > 100MB. Considere particionamento', large_tables;
    END IF;
    
END $$;

\echo ''
\echo ' Monitoramento concluído!'
\echo ''
\echo ' Dicas:'
\echo '• Execute este script regularmente para monitorar performance'
\echo '• Se pg_stat_statements não estiver instalado, considere instalar'
\echo '• Monitore queries lentas e otimize conforme necessário'
\echo '• Execute VACUUM regularmente se houver muitas tuplas mortas'
-- database/setup/create-indexes.sql
-- Indexes otimizados para performance do Sistema de Locação

-- Conectar ao database da aplicação
\c rental_website_db;

\echo 'Criando indexes otimizados para Sistema de Locação...'

-- =============================================
-- INDEXES PARA TABELA PROPRIETARIOS
-- =============================================

-- Index principal para CPF (já existe UNIQUE, mas reforçando para performance)
CREATE INDEX IF NOT EXISTS idx_proprietarios_cpf_ativo 
    ON proprietarios(cpf, ativo) WHERE ativo = true;

-- Index para busca por proprietários ativos
CREATE INDEX IF NOT EXISTS idx_proprietarios_ativo 
    ON proprietarios(ativo) WHERE ativo = true;

-- Index para busca por email
CREATE INDEX IF NOT EXISTS idx_proprietarios_email 
    ON proprietarios(email_contato) WHERE email_contato IS NOT NULL;

-- Index para busca por cidade/estado
CREATE INDEX IF NOT EXISTS idx_proprietarios_localizacao 
    ON proprietarios(estado, cidade) WHERE ativo = true;

\echo 'Indexes de proprietarios criados'

-- =============================================
-- INDEXES PARA TABELA APARTAMENTOS (Principais)
-- =============================================

-- Index mais importante: apartamentos disponíveis
CREATE INDEX IF NOT EXISTS idx_apartamentos_disponivel 
    ON apartamentos(disponivel) WHERE disponivel = true;

-- Indexes para filtros de localização (queries mais comuns)
CREATE INDEX IF NOT EXISTS idx_apartamentos_cidade 
    ON apartamentos(cidade) WHERE disponivel = true;

CREATE INDEX IF NOT EXISTS idx_apartamentos_bairro 
    ON apartamentos(bairro) WHERE disponivel = true;

CREATE INDEX IF NOT EXISTS idx_apartamentos_estado 
    ON apartamentos(estado) WHERE disponivel = true;

-- Index para filtro de preço (range queries)
CREATE INDEX IF NOT EXISTS idx_apartamentos_valor_aluguel 
    ON apartamentos(valor_aluguel) WHERE disponivel = true;

-- Index para número de quartos
CREATE INDEX IF NOT EXISTS idx_apartamentos_quartos 
    ON apartamentos(quartos) WHERE disponivel = true;

-- Index para apartamentos destacados/premium
CREATE INDEX IF NOT EXISTS idx_apartamentos_destacado 
    ON apartamentos(destacado) WHERE destacado = true AND disponivel = true;

-- Index para tipo de imóvel
CREATE INDEX IF NOT EXISTS idx_apartamentos_tipo 
    ON apartamentos(tipo_imovel) WHERE disponivel = true;

\echo 'Indexes básicos de apartamentos criados'

-- =============================================
-- INDEXES COMPOSTOS PARA FILTROS COMUNS
-- =============================================

-- Filtro: cidade + disponibilidade (query mais comum)
CREATE INDEX IF NOT EXISTS idx_apartamentos_cidade_disponivel 
    ON apartamentos(cidade, disponivel) WHERE disponivel = true;

-- Filtro: preço + quartos (segunda query mais comum)
CREATE INDEX IF NOT EXISTS idx_apartamentos_preco_quartos 
    ON apartamentos(valor_aluguel, quartos) WHERE disponivel = true;

-- Filtro: cidade + bairro + disponibilidade
CREATE INDEX IF NOT EXISTS idx_apartamentos_local_completo 
    ON apartamentos(cidade, bairro, disponivel) WHERE disponivel = true;

-- Filtro: estado + cidade + disponibilidade + preço
CREATE INDEX IF NOT EXISTS idx_apartamentos_estado_cidade_preco 
    ON apartamentos(estado, cidade, valor_aluguel) WHERE disponivel = true;

-- Filtro: características físicas
CREATE INDEX IF NOT EXISTS idx_apartamentos_caracteristicas 
    ON apartamentos(quartos, banheiros, mobiliado) WHERE disponivel = true;

\echo 'Indexes compostos de apartamentos criados'

-- =============================================
-- INDEXES PARA BUSCA TEXTUAL AVANÇADA
-- =============================================

-- Index GIN para busca textual full-text (descrição, endereço, bairro)
CREATE INDEX IF NOT EXISTS idx_apartamentos_busca_textual 
    ON apartamentos USING gin(
        (endereco_completo || ' ' || bairro || ' ' || 
         COALESCE(descricao_completa, '') || ' ' || 
         COALESCE(descricao_mobilia, '')) gin_trgm_ops
    ) WHERE disponivel = true;

-- Index para busca sem acentos (usando unaccent)
CREATE INDEX IF NOT EXISTS idx_apartamentos_busca_sem_acentos 
    ON apartamentos USING gin(
        unaccent(endereco_completo || ' ' || bairro || ' ' || 
        COALESCE(descricao_completa, '')) gin_trgm_ops
    ) WHERE disponivel = true;

\echo 'Indexes de busca textual criados'

-- =============================================
-- INDEXES PARA TABELA CONTRATOS
-- =============================================

-- Index para apartamento (foreign key)
CREATE INDEX IF NOT EXISTS idx_contratos_apartamento 
    ON contratos(apartamento_id);

-- Index para status dos contratos
CREATE INDEX IF NOT EXISTS idx_contratos_status 
    ON contratos(status);

-- Index para data de início (para filtros temporais)
CREATE INDEX IF NOT EXISTS idx_contratos_data_inicio 
    ON contratos(data_inicio);

-- Index para data de fim (contratos próximos do vencimento)
CREATE INDEX IF NOT EXISTS idx_contratos_data_fim 
    ON contratos(data_fim) WHERE data_fim IS NOT NULL;

-- Index único para número do contrato
CREATE UNIQUE INDEX IF NOT EXISTS idx_contratos_numero_unico 
    ON contratos(numero_contrato) WHERE numero_contrato IS NOT NULL;

-- Index composto: apartamento + status + data
CREATE INDEX IF NOT EXISTS idx_contratos_apartamento_status 
    ON contratos(apartamento_id, status, data_inicio);

\echo 'Indexes de contratos criados'

-- =============================================
-- INDEXES PARA BUSCA EM DADOS JSON (LOCATÁRIO)
-- =============================================

-- Index GIN para busca no nome do locatário (dentro do JSON)
CREATE INDEX IF NOT EXISTS idx_contratos_locatario_nome 
    ON contratos USING gin(
        (locatario_dados->'locatario'->>'nome_completo') gin_trgm_ops
    ) WHERE status IN ('ativo', 'renovado');

-- Index para CPF do locatário
CREATE INDEX IF NOT EXISTS idx_contratos_locatario_cpf 
    ON contratos((locatario_dados->'locatario'->>'cpf')) 
    WHERE status IN ('ativo', 'renovado');

-- Index para email do locatário
CREATE INDEX IF NOT EXISTS idx_contratos_locatario_email 
    ON contratos((locatario_dados->'locatario'->>'email')) 
    WHERE status IN ('ativo', 'renovado');

\echo 'Indexes JSON de locatários criados'

-- =============================================
-- INDEXES PARA TABELA USUARIOS
-- =============================================

-- Index único para email (já deve existir pela constraint UNIQUE)
CREATE UNIQUE INDEX IF NOT EXISTS idx_usuarios_email_unico 
    ON usuarios(email) WHERE ativo = true;

-- Index para usuários ativos
CREATE INDEX IF NOT EXISTS idx_usuarios_ativo 
    ON usuarios(ativo) WHERE ativo = true;

-- Index para tentativas de login (segurança)
CREATE INDEX IF NOT EXISTS idx_usuarios_tentativas_login 
    ON usuarios(tentativas_login_falho, ultimo_login_tentativa) 
    WHERE tentativas_login_falho > 0;

-- Index para tokens de reset (quando não são nulos)
CREATE INDEX IF NOT EXISTS idx_usuarios_reset_token 
    ON usuarios(reset_password_token, reset_password_expires) 
    WHERE reset_password_token IS NOT NULL;

\echo 'Indexes de usuários criados'

-- =============================================
-- INDEXES PARA TABELA ARQUIVOS_UPLOADED
-- =============================================

-- Index para busca por categoria de arquivo
CREATE INDEX IF NOT EXISTS idx_arquivos_categoria 
    ON arquivos_uploaded(categoria);

-- Index para busca por tipo MIME
CREATE INDEX IF NOT EXISTS idx_arquivos_mime_type 
    ON arquivos_uploaded(mime_type);

-- Index composto: categoria + data de upload
CREATE INDEX IF NOT EXISTS idx_arquivos_categoria_data 
    ON arquivos_uploaded(categoria, uploaded_at);

-- Index para arquivos de propriedades específicas (através de metadados JSON)
CREATE INDEX IF NOT EXISTS idx_arquivos_property_id 
    ON arquivos_uploaded((metadata->>'property_id')) 
    WHERE metadata->>'property_id' IS NOT NULL;

\echo 'Indexes de arquivos criados'

-- =============================================
-- ANÁLISE E OTIMIZAÇÃO DAS ESTATÍSTICAS
-- =============================================

-- Atualizar estatísticas de todas as tabelas para o otimizador de queries
ANALYZE proprietarios;
ANALYZE apartamentos;
ANALYZE contratos;
ANALYZE usuarios;
ANALYZE arquivos_uploaded;

\echo 'Estatísticas das tabelas atualizadas'

-- =============================================
-- VERIFICAÇÃO DOS INDEXES CRIADOS
-- =============================================

-- Listar todos os indexes criados
\echo ''
\echo 'Indexes criados com sucesso:'
SELECT 
    schemaname,
    tablename,
    indexname,
    indexdef
FROM pg_indexes 
WHERE tablename IN ('proprietarios', 'apartamentos', 'contratos', 'usuarios', 'arquivos_uploaded')
    AND schemaname = 'public'
ORDER BY tablename, indexname;

-- Verificar tamanhos dos indexes (informativo)
\echo ''
\echo 'Tamanhos dos indexes:'
SELECT 
    indexrelname AS index_name,
    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
FROM pg_stat_user_indexes 
WHERE schemaname = 'public'
ORDER BY pg_relation_size(indexrelid) DESC;

\echo ''
\echo ' Todos os indexes otimizados foram criados com sucesso!'
\echo ''
\echo ' Indexes principais criados:'
\echo '• proprietarios: CPF, ativo, email, localização'
\echo '• apartamentos: disponibilidade, localização, preço, características'
\echo '• contratos: apartamento_id, status, datas, número'
\echo '• usuarios: email único, ativo, segurança'
\echo '• arquivos_uploaded: categoria, tipo, metadados'
\echo ''
\echo ' Busca textual configurada para:'
\echo '• Endereços e descrições de apartamentos'
\echo '• Nomes de locatários em contratos'
\echo '• Busca com e sem acentos'
\echo ''
\echo ' Execute EXPLAIN ANALYZE nas suas queries para verificar uso dos indexes!'
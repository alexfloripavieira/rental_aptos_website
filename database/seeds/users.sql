-- database/seeds/users.sql  
-- Dados de exemplo de usuários do sistema para desenvolvimento

-- Conectar ao database
\c rental_website_db;

\echo 'Inserindo usuários de exemplo...'

-- Inserir usuários de exemplo do sistema
INSERT INTO usuarios (
    id,
    email,
    senha_hash,
    nome_completo,
    ativo,
    pode_gerenciar_proprietarios,
    pode_gerenciar_apartamentos,
    pode_gerenciar_contratos,
    pode_gerenciar_usuarios,
    pode_ver_relatorios,
    pode_fazer_backup,
    observacoes
) VALUES

-- Usuário 1: Administrador principal
(
    '11111111-1111-1111-1111-111111111111'::uuid,
    'admin@rental.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewf5Ko/4oy6ksRw6',  -- senha: admin123
    'Administrador Sistema',
    true,
    true,  -- pode_gerenciar_proprietarios
    true,  -- pode_gerenciar_apartamentos  
    true,  -- pode_gerenciar_contratos
    true,  -- pode_gerenciar_usuarios
    true,  -- pode_ver_relatorios
    true,  -- pode_fazer_backup
    'Usuário administrador principal com todas as permissões'
),

-- Usuário 2: Gerente de propriedades
(
    '22222222-2222-2222-2222-222222222222'::uuid,
    'gerente@rental.com', 
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewf5Ko/4oy6ksRw6',  -- senha: admin123
    'Maria Gerente',
    true,
    true,  -- pode_gerenciar_proprietarios
    true,  -- pode_gerenciar_apartamentos
    true,  -- pode_gerenciar_contratos
    false, -- pode_gerenciar_usuarios (sem acesso)
    true,  -- pode_ver_relatorios
    false, -- pode_fazer_backup (sem acesso)
    'Gerente responsável por propriedades e contratos'
),

-- Usuário 3: Assistente (permissões limitadas)
(
    '33333333-3333-3333-3333-333333333333'::uuid,
    'assistente@rental.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewf5Ko/4oy6ksRw6',  -- senha: admin123
    'João Assistente',
    true,
    false, -- pode_gerenciar_proprietarios (sem acesso)
    true,  -- pode_gerenciar_apartamentos
    false, -- pode_gerenciar_contratos (sem acesso)
    false, -- pode_gerenciar_usuarios (sem acesso)
    false, -- pode_ver_relatorios (sem acesso)
    false, -- pode_fazer_backup (sem acesso)
    'Assistente com acesso apenas a apartamentos'
),

-- Usuário 4: Usuário de relatórios (apenas leitura)
(
    '44444444-4444-4444-4444-444444444444'::uuid,
    'relatorios@rental.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewf5Ko/4oy6ksRw6',  -- senha: admin123
    'Ana Relatórios',
    true,
    false, -- pode_gerenciar_proprietarios (sem acesso)
    false, -- pode_gerenciar_apartamentos (sem acesso) 
    false, -- pode_gerenciar_contratos (sem acesso)
    false, -- pode_gerenciar_usuarios (sem acesso)
    true,  -- pode_ver_relatorios
    false, -- pode_fazer_backup (sem acesso)
    'Usuário com acesso apenas aos relatórios do sistema'
),

-- Usuário 5: Usuário inativo para teste
(
    '55555555-5555-5555-5555-555555555555'::uuid,
    'inativo@rental.com',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/lewf5Ko/4oy6ksRw6',  -- senha: admin123
    'Usuário Inativo',
    false, -- INATIVO
    false, -- pode_gerenciar_proprietarios (sem acesso)
    false, -- pode_gerenciar_apartamentos (sem acesso)
    false, -- pode_gerenciar_contratos (sem acesso) 
    false, -- pode_gerenciar_usuarios (sem acesso)
    false, -- pode_ver_relatorios (sem acesso)
    false, -- pode_fazer_backup (sem acesso)
    'Usuário inativo para testes'
);

\echo 'Usuários inseridos com sucesso!'

-- Verificar inserção
SELECT 
    email,
    nome_completo,
    ativo,
    pode_gerenciar_proprietarios as props,
    pode_gerenciar_apartamentos as apts,
    pode_gerenciar_contratos as contratos,
    pode_gerenciar_usuarios as users,
    pode_ver_relatorios as relat,
    pode_fazer_backup as backup
FROM usuarios
ORDER BY email;

\echo ''
\echo 'Resumo dos usuários criados:'

-- Estatísticas de usuários
SELECT 
    COUNT(*) as total_usuarios,
    COUNT(CASE WHEN ativo = true THEN 1 END) as ativos,
    COUNT(CASE WHEN ativo = false THEN 1 END) as inativos,
    COUNT(CASE WHEN pode_gerenciar_usuarios = true THEN 1 END) as admins
FROM usuarios;

\echo ''
\echo ' CREDENCIAIS DE ACESSO PARA DESENVOLVIMENTO:'
\echo ''
\echo 'Admin Principal:'
\echo '  Email: admin@rental.com'
\echo '  Senha: admin123'
\echo '  Permissões: TODAS'
\echo ''
\echo 'Gerente:'
\echo '  Email: gerente@rental.com' 
\echo '  Senha: admin123'
\echo '  Permissões: Propriedades, Apartamentos, Contratos, Relatórios'
\echo ''
\echo 'Assistente:'
\echo '  Email: assistente@rental.com'
\echo '  Senha: admin123'
\echo '  Permissões: Apenas Apartamentos'
\echo ''
\echo 'Relatórios:'
\echo '  Email: relatorios@rental.com'
\echo '  Senha: admin123'  
\echo '  Permissões: Apenas Relatórios'
\echo ''
\echo ' IMPORTANTE: Altere essas senhas em produção!'
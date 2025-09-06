-- database/seeds/owners.sql
-- Dados de exemplo de proprietários para desenvolvimento

-- Conectar ao database
\c rental_website_db;

\echo 'Inserindo proprietários de exemplo...'

-- Inserir proprietários de exemplo
INSERT INTO proprietarios (
    id, 
    nome_completo, 
    cpf, 
    nacionalidade, 
    estado_civil, 
    profissao,
    endereco_completo, 
    cidade, 
    estado, 
    cep,
    email_contato, 
    telefone,
    pix_pagamento,
    banco_nome,
    banco_agencia,
    banco_conta,
    ativo,
    observacoes
) VALUES 

-- Proprietário 1: Alexsander Vieira (dados do documento original)
(
    'a0b1c2d3-e4f5-6789-abcd-ef0123456789'::uuid,
    'Alexsander Vieira',
    '908.833.149-91',
    'brasileiro',
    'casado',
    'analista de sistemas',
    'Rua Bento Gonçalves, 183, Centro',
    'Florianópolis',
    'SC',
    '88010-080',
    'alexsandervieira@hotmail.com',
    '(48) 99999-1234',
    'ilha.formosa.residence@gmail.com',
    'Banco do Brasil',
    '1234-5',
    '12345-6',
    true,
    'Proprietário ativo, sempre pontual nos pagamentos'
),

-- Proprietário 2: Maria Silva Santos 
(
    'b1c2d3e4-f5a6-789b-cdef-012345678901'::uuid,
    'Maria Silva Santos',
    '123.456.789-00',
    'brasileiro',
    'solteiro',
    'professora',
    'Avenida Mauro Ramos, 1500, Centro',
    'Florianópolis',
    'SC',
    '88020-300',
    'maria.santos@email.com',
    '(48) 98765-4321',
    'maria.santos@email.com',
    'Caixa Econômica Federal',
    '0123',
    '12345678-9',
    true,
    'Proprietária de 2 imóveis no centro'
),

-- Proprietário 3: João Carlos Oliveira
(
    'c2d3e4f5-a6b7-89cd-ef01-23456789abcd'::uuid,
    'João Carlos Oliveira',
    '987.654.321-00',
    'brasileiro',
    'divorciado',
    'engenheiro civil',
    'Rua Felipe Schmidt, 890, Centro',
    'Florianópolis',
    'SC',
    '88010-001',
    'joao.oliveira@engenharia.com',
    '(48) 97654-3210',
    'joao.oliveira@engenharia.com',
    'Itaú',
    '4567',
    '98765-4',
    true,
    'Engenheiro, possui vários imóveis para locação'
),

-- Proprietário 4: Ana Paula Costa
(
    'd3e4f5a6-b789-cdef-0123-456789abcdef'::uuid,
    'Ana Paula Costa',
    '555.444.333-22',
    'brasileiro',
    'casado',
    'médica',
    'Avenida Beira Mar Norte, 2500, Centro',
    'Florianópolis',
    'SC',
    '88015-900',
    'ana.costa@clinica.med.br',
    '(48) 96543-2109',
    'ana.costa@clinica.med.br',
    'Santander',
    '0987',
    '54321-0',
    true,
    'Médica, investe em imóveis como renda extra'
),

-- Proprietário 5: Roberto Mendes (inativo para teste)
(
    'e4f5a6b7-89cd-ef01-2345-6789abcdef12'::uuid,
    'Roberto Mendes',
    '111.222.333-44',
    'brasileiro',
    'viúvo',
    'aposentado',
    'Rua Conselheiro Mafra, 150, Centro',
    'Florianópolis',
    'SC',
    '88010-100',
    'roberto.mendes@email.com',
    '(48) 95432-1098',
    'roberto.mendes@email.com',
    'Bradesco',
    '1357',
    '24681-3',
    false,
    'Proprietário inativo - vendeu os imóveis'
);

\echo 'Proprietários inseridos com sucesso!'

-- Verificar inserção
SELECT 
    nome_completo,
    cpf,
    cidade,
    email_contato,
    ativo
FROM proprietarios
ORDER BY nome_completo;

\echo 'Listagem de proprietários criados:'
-- database/seeds/properties.sql
-- Dados de exemplo de propriedades para desenvolvimento

-- Conectar ao database
\c rental_website_db;

\echo 'Inserindo propriedades de exemplo...'

-- Inserir propriedades de exemplo
INSERT INTO apartamentos (
    id,
    proprietario_id,
    numero_unidade,
    endereco_completo,
    bairro,
    cidade,
    estado,
    cep,
    tipo_imovel,
    descricao_completa,
    descricao_mobilia,
    quartos,
    banheiros,
    area_m2,
    mobiliado,
    permite_pets,
    vaga_garagem,
    valor_aluguel,
    valor_condominio,
    valor_iptu,
    dia_vencimento_sugerido,
    disponivel,
    destacado,
    fotos,
    videos
) VALUES

-- Apartamento 1: Alexsander Vieira - Saco dos Limões (dados originais)
(
    'c2d3e4f5-a6b7-89cd-ef01-23456789abcd'::uuid,
    'a0b1c2d3-e4f5-6789-abcd-ef0123456789'::uuid,  -- Alexsander
    '106',
    'Servidão Clodomiro Vicente da Silva, n 60',
    'Saco dos Limões',
    'Florianópolis',
    'SC',
    '88045-543',
    'condomínio residencial',
    'Apartamento mobiliado em excelente localização no Saco dos Limões. Próximo ao Centro e UFSC. Ambiente tranquilo e seguro. Vista parcial para o mar.',
    'armário de pia com tampo em granito, guarda-roupa, fogão elétrico Fischer duas bocas, geladeira, mesa dois lugares com duas cadeiras usadas, cama box de casal',
    1,
    1,
    45.5,
    true,
    false,
    false,
    1700.00,
    150.00,
    80.00,
    10,
    true,
    true,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 2: Maria Silva - Centro
(
    'd3e4f5a6-b789-cdef-0123-456789abcdef'::uuid,
    'b1c2d3e4-f5a6-789b-cdef-012345678901'::uuid,  -- Maria
    '201',
    'Rua Desembargador Vitor Lima, 150',
    'Centro',
    'Florianópolis',
    'SC',
    '88020-400',
    'apartamento',
    'Apartamento no centro da cidade, ideal para quem trabalha no centro. 2 quartos, sala, cozinha e banheiro. Próximo ao comércio e transporte público.',
    'apartamento semi-mobiliado com cozinha equipada, geladeira, fogão, armários',
    2,
    1,
    65.0,
    false,
    true,
    true,
    2200.00,
    200.00,
    120.00,
    5,
    true,
    false,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 3: João Carlos - Trindade
(
    'e4f5a6b7-89cd-ef01-2345-6789abcdef12'::uuid,
    'c2d3e4f5-a6b7-89cd-ef01-23456789abcd'::uuid,  -- João Carlos
    '304',
    'Rua Lauro Linhares, 2123',
    'Trindade',
    'Florianópolis',
    'SC',
    '88036-002',
    'apartamento',
    'Apartamento moderno na Trindade, próximo à UFSC. 3 quartos, sendo 1 suíte. Varanda com churrasqueira. Condomínio com piscina e academia.',
    'apartamento não mobiliado, apenas cozinha planejada',
    3,
    2,
    85.0,
    false,
    true,
    true,
    2800.00,
    350.00,
    180.00,
    10,
    true,
    true,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 4: Ana Paula - Beira Mar Norte
(
    'f5a6b789-cdef-0123-4567-89abcdef1234'::uuid,
    'd3e4f5a6-b789-cdef-0123-456789abcdef'::uuid,  -- Ana Paula
    '1201',
    'Avenida Beira Mar Norte, 3000',
    'Centro',
    'Florianópolis',
    'SC',
    '88015-900',
    'apartamento',
    'Apartamento de alto padrão na Beira Mar Norte com vista para o mar. 2 quartos com suíte, living amplo, varanda gourmet. Prédio com portaria 24h.',
    'apartamento totalmente mobiliado com móveis de qualidade, eletrodomésticos novos',
    2,
    2,
    90.0,
    true,
    false,
    true,
    4500.00,
    800.00,
    350.00,
    5,
    true,
    true,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 5: João Carlos - Centro (segunda propriedade)
(
    'a6b789cd-ef01-2345-6789-abcdef123456'::uuid,
    'c2d3e4f5-a6b7-89cd-ef01-23456789abcd'::uuid,  -- João Carlos
    '801',
    'Rua Felipe Schmidt, 1200',
    'Centro',
    'Florianópolis',
    'SC',
    '88010-001',
    'apartamento',
    'Apartamento comercial/residencial no centro histórico. Ideal para escritório ou moradia. Reformado recentemente.',
    'apartamento sem mobília, apenas pontos de elétrica e hidráulica novos',
    1,
    1,
    40.0,
    false,
    false,
    false,
    1500.00,
    100.00,
    60.00,
    15,
    true,
    false,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 6: Maria Silva - Kobrasol (segunda propriedade)
(
    'b789cdef-0123-4567-89ab-cdef12345678'::uuid,
    'b1c2d3e4-f5a6-789b-cdef-012345678901'::uuid,  -- Maria
    '502',
    'Avenida das Torres, 850',
    'Kobrasol',
    'São José',
    'SC',
    '88102-700',
    'apartamento',
    'Apartamento familiar em São José, ótima localização. 3 quartos, sala ampla, cozinha americana. Condomínio com playground.',
    'apartamento parcialmente mobiliado, móveis da cozinha e alguns dormitórios',
    3,
    2,
    75.0,
    true,
    true,
    true,
    2000.00,
    250.00,
    100.00,
    10,
    false,  -- OCUPADO
    false,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 7: Ana Paula - Ingleses (casa)
(
    'cdef0123-4567-89ab-cdef-123456789012'::uuid,
    'd3e4f5a6-b789-cdef-0123-456789abcdef'::uuid,  -- Ana Paula
    'Casa',
    'Rua das Gaivotas, 234',
    'Ingleses',
    'Florianópolis',
    'SC',
    '88058-001',
    'casa',
    'Casa de temporada em Ingleses, a 200m da praia. Ideal para famílias. Quintal com churrasqueira, 2 vagas de garagem.',
    'casa completamente mobiliada, ar condicionado, wifi, tv a cabo',
    4,
    3,
    120.0,
    true,
    true,
    true,
    3500.00,
    0.00,  -- Sem condomínio
    200.00,
    5,
    true,
    true,
    '[]'::jsonb,
    '[]'::jsonb
),

-- Apartamento 8: Alexsander - Centro (segunda propriedade)  
(
    'def01234-5678-9abc-def1-23456789abcd'::uuid,
    'a0b1c2d3-e4f5-6789-abcd-ef0123456789'::uuid,  -- Alexsander
    '1005',
    'Rua Jerônimo Coelho, 185',
    'Centro',
    'Florianópolis',
    'SC',
    '88010-030',
    'apartamento',
    'Studio moderno no centro, ideal para estudantes ou profissionais. Ambiente integrado, bem iluminado.',
    'studio mobiliado com cama, mesa de estudos, frigobar, micro-ondas',
    1,
    1,
    25.0,
    true,
    false,
    false,
    1200.00,
    80.00,
    40.00,
    10,
    true,
    false,
    '[]'::jsonb,
    '[]'::jsonb
);

\echo 'Propriedades inseridas com sucesso!'

-- Verificar inserção com dados dos proprietários
SELECT 
    a.numero_unidade,
    a.endereco_completo,
    a.bairro,
    a.cidade,
    a.valor_aluguel,
    a.quartos,
    a.disponivel,
    p.nome_completo as proprietario
FROM apartamentos a
JOIN proprietarios p ON a.proprietario_id = p.id
ORDER BY p.nome_completo, a.endereco_completo;

\echo ''
\echo 'Resumo das propriedades criadas:'

-- Estatísticas
SELECT 
    COUNT(*) as total_propriedades,
    COUNT(CASE WHEN disponivel = true THEN 1 END) as disponiveis,
    COUNT(CASE WHEN disponivel = false THEN 1 END) as ocupadas,
    AVG(valor_aluguel) as valor_medio_aluguel
FROM apartamentos;

\echo ''
\echo 'Propriedades por cidade:'
SELECT 
    cidade,
    COUNT(*) as total,
    COUNT(CASE WHEN disponivel = true THEN 1 END) as disponiveis
FROM apartamentos
GROUP BY cidade
ORDER BY cidade;
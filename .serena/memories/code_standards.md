# Padrões de Código - Rental Website

## Convenções de Nomenclatura
- **Arquivos/Módulos**: snake_case (`user_profile.py`)
- **Funções/Variáveis**: camelCase (`getUserData`) - ESPECÍFICO DESTE PROJETO
- **Classes**: PascalCase (`UserProfile`)
- **Constantes**: UPPER_SNAKE_CASE (`API_BASE_URL`)
- **Métodos privados**: underscore prefix (`_privateMethod`)

## Regras Críticas
- **NUNCA** usar imports dentro de classes/métodos
- **SEMPRE** colocar imports no início do arquivo
- **NUNCA** declarar mais de uma variável por linha
- **EVITAR** métodos > 50 linhas e classes > 300 linhas
- **PREFERIR** early returns sobre if/else aninhados
- **NUNCA** usar ícones no código ou documentação

## Estrutura de Código
- Seguir arquitetura hexagonal
- Lógica de negócio apenas na camada domain
- Injeção de dependências adequada
- Composição sobre herança
- Evitar efeitos colaterais

## Qualidade
- Type hints obrigatórios
- Docstrings para classes/métodos públicos
- Nomes descritivos e significativos
- Máximo 88 caracteres por linha
- Evitar comentários quando possível
- Zero linhas em branco dentro de métodos
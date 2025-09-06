# Workflow de Conclusão de Tasks

## Após Modificar Qualquer Código

### 1. Executar Testes
```bash
# Script principal de testes
./run-local-tests.sh

# Ou manualmente
source venv/bin/activate && pytest
```

### 2. Verificar Qualidade do Código
```bash
# Linter (obrigatório)
source venv/bin/activate && ruff check .

# Type checker (obrigatório) 
source venv/bin/activate && mypy .

# Formatação (recomendado)
black --check .
isort --check-only .
```

### 3. Verificar Cobertura
- Cobertura mínima: 80%
- Relatório gerado automaticamente pelo pytest
- Verificar se novos códigos estão cobertos

### 4. Checklist de Review
- [ ] Imports no início do arquivo
- [ ] Métodos < 50 linhas
- [ ] Classes < 300 linhas
- [ ] Uma variável por linha
- [ ] camelCase para funções/variáveis
- [ ] PascalCase para classes
- [ ] Early returns preferenciais
- [ ] Sem comentários órfãos
- [ ] Sem valores hardcoded
- [ ] Sem imports não utilizados

### 5. Validação Arquitetural
- [ ] Arquitetura hexagonal respeitada
- [ ] Lógica de negócio apenas no domain
- [ ] Dependências externas injetadas
- [ ] Testes cobrem funcionalidade nova/modificada

## Comandos de Validação Rápida
```bash
# Validação completa em uma linha
source venv/bin/activate && pytest && ruff check . && mypy .
```
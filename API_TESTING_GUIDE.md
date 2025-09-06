# Guia de Teste da API - Sistema de Locação

Este documento contém instruções para testar todos os endpoints da API manualmente.

## 🚀 Iniciando o Sistema

### 1. Backend (API)
```bash
cd backend
source venv/bin/activate  # Linux/Mac
# ou venv\Scripts\activate  # Windows
python3 init_db.py        # Inicializa BD e cria admin
python3 app/main.py       # Inicia servidor na porta 8000
```

### 2. Acesso à Documentação
- **Swagger UI:** http://localhost:8000/api/v1/docs
- **ReDoc:** http://localhost:8000/api/v1/redoc
- **Health Check:** http://localhost:8000/health

### 3. Usuário Padrão para Teste
- **Email:** admin@sistema.com  
- **Senha:** admin123
- **Tipo:** Administrador

---

## 🔐 Autenticação

### Login
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sistema.com",
    "password": "admin123"
  }'
```

**Resposta esperada:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "nome_completo": "Administrador Sistema",
    "email": "admin@sistema.com",
    "admin": true
  }
}
```

### Obter Usuário Atual
```bash
curl -X GET "http://localhost:8000/api/v1/auth/me" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Registro de Novo Usuário
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "nome_completo": "João Silva",
    "email": "joao@email.com",
    "telefone": "(11) 99999-8888",
    "password": "senha123"
  }'
```

### Solicitação de Reset de Senha
```bash
curl -X POST "http://localhost:8000/api/v1/auth/request-password-reset" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@sistema.com"
  }'
```

---

## 👥 Gerenciamento de Usuários (Admin)

### Listar Usuários
```bash
curl -X GET "http://localhost:8000/api/v1/users?page=1&limit=10" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Obter Usuário por ID
```bash
curl -X GET "http://localhost:8000/api/v1/users/{user_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Atualizar Usuário
```bash
curl -X PUT "http://localhost:8000/api/v1/users/{user_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "nome_completo": "Nome Atualizado",
    "telefone": "(11) 88888-7777"
  }'
```

### Deletar Usuário
```bash
curl -X DELETE "http://localhost:8000/api/v1/users/{user_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

---

## 🏢 Propriedades

### Listar Propriedades
```bash
curl -X GET "http://localhost:8000/api/v1/properties?page=1&limit=10" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Criar Propriedade
```bash
curl -X POST "http://localhost:8000/api/v1/properties" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "titulo": "Apartamento 2 Quartos - Centro",
    "descricao": "Lindo apartamento no centro da cidade",
    "tipo": "apartamento",
    "endereco": {
      "rua": "Rua das Flores, 123",
      "bairro": "Centro",
      "cidade": "São Paulo",
      "estado": "SP",
      "cep": "01234-567"
    },
    "preco_mensal": 2500.00,
    "area_m2": 85.5,
    "quartos": 2,
    "banheiros": 2,
    "vagas_garagem": 1,
    "disponivel": true
  }'
```

### Obter Propriedade por ID
```bash
curl -X GET "http://localhost:8000/api/v1/properties/{property_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Atualizar Propriedade
```bash
curl -X PUT "http://localhost:8000/api/v1/properties/{property_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "preco_mensal": 2800.00,
    "disponivel": false
  }'
```

### Deletar Propriedade
```bash
curl -X DELETE "http://localhost:8000/api/v1/properties/{property_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

---

## 📋 Contratos

### Listar Contratos
```bash
curl -X GET "http://localhost:8000/api/v1/contracts?page=1&limit=10" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Criar Contrato
```bash
curl -X POST "http://localhost:8000/api/v1/contracts" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "property_id": "uuid_da_propriedade",
    "locatario_nome": "Maria Silva",
    "locatario_email": "maria@email.com",
    "locatario_telefone": "(11) 99999-7777",
    "locatario_documento": "123.456.789-00",
    "data_inicio": "2025-01-15",
    "data_fim": "2026-01-14",
    "valor_mensal": 2500.00,
    "valor_deposito": 2500.00,
    "observacoes": "Primeiro contrato"
  }'
```

### Obter Contrato por ID
```bash
curl -X GET "http://localhost:8000/api/v1/contracts/{contract_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI"
```

### Renovar Contrato
```bash
curl -X POST "http://localhost:8000/api/v1/contracts/{contract_id}/renew" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "new_end_date": "2027-01-14"
  }'
```

### Atualizar Contrato
```bash
curl -X PUT "http://localhost:8000/api/v1/contracts/{contract_id}" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -H "Content-Type: application/json" \
  -d '{
    "status": "ativo",
    "valor_mensal": 2800.00
  }'
```

---

## 📁 Upload de Arquivos

### Upload de Imagem
```bash
curl -X POST "http://localhost:8000/api/v1/upload/image" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -F "file=@caminho/para/imagem.jpg"
```

### Upload de Documento
```bash
curl -X POST "http://localhost:8000/api/v1/upload/document" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -F "file=@caminho/para/documento.pdf"
```

---

## 🧪 Testes Automatizados

### Executar Testes do Backend
```bash
cd backend
source venv/bin/activate
pytest -v                    # Testes básicos
pytest --cov                 # Com cobertura
pytest tests/test_auth.py -v # Testes específicos
```

### Verificar Qualidade do Código
```bash
cd backend
source venv/bin/activate
ruff check .                 # Linter
mypy app/                    # Type checker
black --check .              # Formatação
```

---

## 📊 Monitoramento e Debug

### Health Check
```bash
curl -X GET "http://localhost:8000/health"
```

**Resposta esperada:**
```json
{
  "status": "healthy",
  "project": "Rental Website API",
  "version": "1.0.0",
  "environment": "development"
}
```

### Logs da Aplicação
- Logs aparecem no terminal onde o servidor está rodando
- Erros 500 mostram detalhes em modo DEBUG
- Autenticação falha retorna 401
- Recursos não encontrados retornam 404

---

## 🔧 Troubleshooting

### Problemas Comuns

1. **Erro 401 - Unauthorized**
   - Verificar se o token está sendo enviado
   - Token pode ter expirado (8 dias)
   - Fazer login novamente

2. **Erro 422 - Validation Error**  
   - Verificar formato dos dados enviados
   - Campos obrigatórios faltando
   - Tipos de dados incorretos

3. **Erro 404 - Not Found**
   - URL incorreta
   - Recurso não existe
   - ID inválido

4. **Erro 500 - Internal Server Error**
   - Verificar logs do servidor
   - Problema na base de dados
   - Erro interno da aplicação

### Resetar Banco de Dados
```bash
cd backend
rm rental_website.db  # Remove BD atual
python3 init_db.py    # Recria BD e admin
```

---

## ✅ Checklist de Testes

- [ ] ✅ Servidor inicia sem erros
- [ ] ✅ Health check responde OK
- [ ] ✅ Login com admin funciona
- [ ] ✅ Swagger UI carrega corretamente
- [ ] ✅ Criar usuário funciona
- [ ] ✅ CRUD de propriedades funciona
- [ ] ✅ CRUD de contratos funciona  
- [ ] ✅ Upload de arquivos funciona
- [ ] ✅ Autenticação JWT funciona
- [ ] ✅ Permissões de admin funcionam

---

**📝 Dica:** Use o Swagger UI (http://localhost:8000/api/v1/docs) para testes interativos mais fáceis!
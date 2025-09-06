# Sistema de Geração de Contratos - Especificação Técnica

**Projeto**: Website de Aluguel de Apartamentos  
**Data**: 2025-09-04  
**Versão**: 1.0  
**Status**: Especificação Completa   

---

## 📋 Resumo Executivo

Sistema automatizado para geração de contratos de locação residencial baseado em template jurídico validado. O sistema coleta apenas dados do locatário e preenche automaticamente informações do proprietário e imóvel a partir do banco de dados.

**Características Principais**:
-  Template jurídico validado pelo proprietário
-  Escopo focado: locação residencial apenas
-  Nível básico: formulário → PDF → assinatura manual
-  Sistema dinâmico: todos os dados são variáveis

---

## 🗄️ Modelo de Dados

### Base de Dados - Schema SQL

```sql
-- Tabela de Proprietários
CREATE TABLE proprietarios (
    id SERIAL PRIMARY KEY,
    nome_completo VARCHAR(255) NOT NULL,
    nacionalidade VARCHAR(50) DEFAULT 'brasileiro',
    estado_civil VARCHAR(50),
    profissao VARCHAR(100),
    cpf VARCHAR(14) UNIQUE NOT NULL,
    endereco_completo TEXT,
    cidade VARCHAR(100),
    estado VARCHAR(2),
    cep VARCHAR(9),
    email_contato VARCHAR(255),
    pix_pagamento VARCHAR(255),
    ativo BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Tabela de Apartamentos
CREATE TABLE apartamentos (
    id SERIAL PRIMARY KEY,
    proprietario_id INTEGER REFERENCES proprietarios(id),
    numero_unidade VARCHAR(10) NOT NULL,
    endereco_completo TEXT NOT NULL,
    bairro VARCHAR(100),
    cidade VARCHAR(100),
    estado VARCHAR(2),
    cep VARCHAR(9),
    tipo_imovel VARCHAR(100) DEFAULT 'condomínio residencial',
    descricao_mobilia TEXT,
    valor_aluguel DECIMAL(10,2) NOT NULL,
    dia_vencimento_sugerido INTEGER DEFAULT 10,
    disponivel BOOLEAN DEFAULT true,
    fotos TEXT[], -- Array de URLs das fotos
    videos TEXT[], -- Array de URLs dos vídeos
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Tabela de Contratos Gerados
CREATE TABLE contratos (
    id SERIAL PRIMARY KEY,
    apartamento_id INTEGER REFERENCES apartamentos(id),
    locatario_dados JSONB NOT NULL, -- Dados completos do locatário
    data_inicio DATE NOT NULL,
    data_fim DATE NOT NULL,
    valor_aluguel DECIMAL(10,2) NOT NULL,
    valor_caucao DECIMAL(10,2) NOT NULL,
    dia_vencimento INTEGER NOT NULL,
    status VARCHAR(50) DEFAULT 'gerado', -- gerado, assinado, ativo, cancelado
    pdf_path VARCHAR(500), -- Caminho do PDF gerado
    pdf_assinado_path VARCHAR(500), -- Caminho do PDF assinado (opcional)
    observacoes TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Estrutura JSON para Dados do Locatário

```json
{
  "locatario": {
    "nome_completo": "FELIPE NASCIMENTO TELES DE FREITAS",
    "nacionalidade": "brasileiro",
    "estado_civil": "solteiro",
    "profissao": "assistente de infraestrutura",
    "cpf": "063.857.409-94",
    "rg": "6.505.0271 SSP/SC",
    "endereco_completo": "Avenida Max Schramm, 2700",
    "cidade": "Florianópolis",
    "estado": "SC",
    "cep": "88095-000",
    "telefone": "(48) 99811-3393",
    "email": "f.n.t.freitas@gmail.com"
  },
  "contrato": {
    "data_inicio": "2025-08-05",
    "data_fim": "2026-08-31",
    "dia_vencimento": 10,
    "observacoes": ""
  }
}
```

---

##  Campos Variáveis Mapeados do Template

### Análise do contrato_padrao.pdf - 47 Campos Identificados

#### 👤 Seção LOCADOR (Preenchimento Automático)
```yaml
proprietario.nome_completo: "ALEXSANDER VIEIRA"
proprietario.nacionalidade: "brasileiro"
proprietario.estado_civil: "casado"
proprietario.profissao: "analista de sistemas"
proprietario.cpf: "908.833.149-91"
proprietario.endereco_completo: "Rua Bento Gonçalves, 183, bairro Centro"
proprietario.cidade: "Florianópolis"
proprietario.estado: "SC"
proprietario.cep: "88010-080"
proprietario.email_contato: "alexsandervieira@hotmail.com"
proprietario.pix_pagamento: "ilha.formosa.residence@gmail.com"
```

#### 🏠 Seção OBJETO (Preenchimento Automático)
```yaml
apartamento.numero_unidade: "106"
apartamento.endereco_completo: "Servidão Clodomiro Vicente da Silva, n 60"
apartamento.bairro: "Saco dos Limões"
apartamento.cidade: "Florianópolis"
apartamento.estado: "SC"
apartamento.cep: "88045-543"
apartamento.tipo_imovel: "condomínio residencial"
apartamento.descricao_mobilia: "armário de pia com tampo em granito, guarda-roupa, fogão elétrico Fischer duas bocas, geladeira, mesa dois lugares com duas cadeiras usadas, cama box de casal"
```

#### 👥 Seção LOCATÁRIO (Formulário do Usuário)
```yaml
locatario.nome_completo: ""
locatario.nacionalidade: ""
locatario.estado_civil: ""
locatario.profissao: ""
locatario.cpf: ""
locatario.rg: ""
locatario.endereco_completo: ""
locatario.cidade: ""
locatario.estado: ""
locatario.cep: ""
locatario.telefone: ""
locatario.email: ""
```

#### 💰 Cláusulas com Valores Variáveis

**PRIMEIRA Cláusula** (Prazo):
```yaml
contrato.data_inicio: "05 de agosto de 2025"
contrato.data_fim: "31 de agosto de 2026"
contrato.prazo_meses: "doze (12) meses"
```

**SEGUNDA Cláusula** (Valores):
```yaml
apartamento.valor_aluguel: "R$ 1.700,00"
apartamento.valor_aluguel_extenso: "Hum mil e setecentos reais"
contrato.dia_vencimento: "dez"
proprietario.pix_pagamento: "ilha.formosa.residence@gmail.com"
contrato.valor_caucao_primeiro: "R$ 850,00" (50% do caução)
contrato.data_pagamento_proporcional: "10/08/2025"
contrato.valor_proporcional: "R$ 1.416,00"
contrato.periodo_proporcional: "25 dias do aluguel do mês de agosto de 2025"
```

**SÉTIMA Cláusula** (Mobília):
```yaml
apartamento.descricao_mobilia: "armário de pia com tampo em granito..."
```

**DÉCIMA SÉTIMA Cláusula** (Caução):
```yaml
contrato.valor_caucao_total: "R$ 1.700,00"
```

#### 📅 Dados Calculados Automaticamente
```yaml
contrato.cidade_assinatura: apartamento.cidade
contrato.data_assinatura: new Date()
contrato.valor_caucao: apartamento.valor_aluguel
contrato.valor_caucao_50_pct: apartamento.valor_aluguel * 0.5
```

---

##  Fluxo de Processo

### 1. Seleção de Apartamento
```
User → Lista apartamentos disponíveis
     → Seleciona apartamento específico
     → Sistema carrega dados do proprietário + apartamento
```

### 2. Formulário Simplificado (Apenas Locatário)
```
Tela Única com Campos:
├─ Dados Pessoais (nome, CPF, RG, nacionalidade, estado civil)
├─ Profissão
├─ Endereço Completo (CEP com autocomplete)
├─ Contatos (telefone, email)
├─ Datas do Contrato (início, fim)
├─ Dia de Vencimento (padrão: 10)
└─ Observações (opcional)
```

### 3. Geração Automática
```javascript
// Pseudo-código do processo
async function gerarContrato(apartamentoId, locatarioData) {
    // 1. Buscar dados no banco
    const apartamento = await db.apartamentos.findById(apartamentoId);
    const proprietario = await db.proprietarios.findById(apartamento.proprietario_id);
    
    // 2. Calcular valores automáticos
    const valores = {
        valor_caucao: apartamento.valor_aluguel,
        valor_caucao_50_pct: apartamento.valor_aluguel * 0.5,
        data_assinatura: new Date().toLocaleDateString('pt-BR'),
        cidade_assinatura: apartamento.cidade
    };
    
    // 3. Montar objeto completo
    const dadosContrato = {
        proprietario: proprietario,
        apartamento: apartamento,
        locatario: locatarioData.locatario,
        contrato: { ...locatarioData.contrato, ...valores }
    };
    
    // 4. Gerar PDF
    const pdfPath = await gerarPDF(dadosContrato);
    
    // 5. Salvar no banco
    const contrato = await db.contratos.create({
        apartamento_id: apartamentoId,
        locatario_dados: locatarioData,
        pdf_path: pdfPath,
        status: 'gerado'
    });
    
    return contrato;
}
```

### 4. Entrega do Contrato
```
PDF Gerado → Opções:
├─ 📥 Download imediato
├─ 👀 Visualizar no browser
├─ 📧 Enviar por email
├─ 🖨️ Imprimir diretamente
└─ 💾 Salvar no sistema
```

### 5. Fluxo de Assinatura (MVP - Manual)
```
1. Partes assinam fisicamente
2. [Opcional] Upload do contrato assinado
3. Status: "gerado" → "assinado"
4. Apartamento: disponivel → false
```

---

## ⚙️ Especificações Técnicas

### Sistema de Template de PDF

**Tecnologia Recomendada**: PDF-lib (JavaScript)

**Estratégia de Substituição**:
```javascript
// Template com placeholders
const template = `
LOCADOR: {{proprietario.nome_completo}}, {{proprietario.nacionalidade}}, 
{{proprietario.estado_civil}}, {{proprietario.profissao}}, 
inscrito no CPF sob o nº {{proprietario.cpf}}, domiciliado à {{proprietario.endereco_completo}}

LOCATÁRIO: {{locatario.nome_completo}}, {{locatario.nacionalidade}}, 
{{locatario.profissao}}, residente a {{locatario.endereco_completo}} 
com telefone {{locatario.telefone}}, CPF {{locatario.cpf}}, RG {{locatario.rg}}

OBJETO: A UNIDADE RESIDENCIAL SOB N. {{apartamento.numero_unidade}} 
do {{apartamento.tipo_imovel}} edificado na {{apartamento.endereco_completo}}
`;

// Função de substituição
function substituirTemplate(template, dados) {
    return template.replace(/\{\{([^}]+)\}\}/g, (match, path) => {
        return getNestedValue(dados, path) || match;
    });
}
```

### Validações Necessárias

**Frontend (JavaScript)**:
```javascript
const validacoes = {
    cpf: /^\d{3}\.\d{3}\.\d{3}-\d{2}$/,
    email: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
    telefone: /^\(\d{2}\)\s\d{4,5}-\d{4}$/,
    cep: /^\d{5}-\d{3}$/,
    campos_obrigatorios: [
        'nome_completo', 'cpf', 'endereco_completo', 
        'telefone', 'email', 'data_inicio', 'data_fim'
    ]
};
```

**Backend Integrações**:
```javascript
// APIs Recomendadas
const integracoes = {
    cep: 'https://viacep.com.br/ws/{cep}/json/', // Autocomplete endereço
    cpf: 'Receita Federal API', // Validação CPF (futuro)
    email: 'SMTP para envio de contratos'
};
```

### Estrutura de Arquivos
```
/contratos
├─ /gerados          # PDFs gerados pelo sistema
├─ /assinados        # PDFs assinados (upload)
├─ /templates        # Templates de contrato
└─ /backup           # Backup dos contratos
```

---

##  Próximos Passos

### MVP - Implementação Imediata
1. **Database Setup** - Criar tabelas e relacionamentos
2. **Formulário de Locatário** - Interface simples e responsiva  
3. **Engine de PDF** - Sistema de substituição de template
4. **Admin Panel Básico** - Gestão de proprietários/apartamentos
5. **Upload de Contratos** - Armazenamento de PDFs assinados

### Funcionalidades Futuras (v2.0)
1. **Validação CPF Online** - Integração Receita Federal
2. **Assinatura Digital** - ClickSign/DocuSign
3. **Templates Customizáveis** - Editor visual de contratos
4. **Notificações Automáticas** - Email/SMS para status
5. **Dashboard Analytics** - Relatórios de contratos

### Estimativa de Desenvolvimento
- **MVP**: 3-4 semanas (1 desenvolvedor)
- **Frontend**: React.js + formulário responsivo  
- **Backend**: Node.js + Express + PostgreSQL
- **PDF Generation**: PDF-lib + template engine
- **File Storage**: Local storage (MVP) → S3 (produção)

---

##  Métricas de Sucesso

**Eficiência**:
-  Redução de 90% no tempo de geração de contrato
-  Zero retrabalho para dados de proprietário/imóvel
-  Formulário de 12 campos vs 47 campos manuais

**Qualidade**:
-  100% dos contratos com dados consistentes
-  Zero erros de digitação em dados pré-cadastrados
-  Template juridicamente validado

**Usabilidade**:
-  Processo em 3 cliques: apartamento → dados → PDF
-  Tempo de preenchimento: < 5 minutos
-  Download imediato do contrato

---

** Documento gerado em**: 2025-09-04  
**👤 Especificado por**: Claude Code  
** Status**: Pronto para desenvolvimento  
**📋 Próximo passo**: Definir arquitetura técnica completa do sistema  

---

##  Histórico de Versões

| Versão | Data | Alterações |
|--------|------|------------|
| 1.0 | 2025-09-04 | Especificação inicial completa - Sistema de contratos baseado em template jurídico validado |
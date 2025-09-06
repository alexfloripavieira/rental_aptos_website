# Arquitetura Técnica Completa - Website de Aluguel de Apartamentos

**Projeto**: Platform de Locação Residencial Brasileira  
**Data**: 2025-09-04  
**Versão**: 1.0  
**Status**: Especificação Técnica Completa   

---

## 🏗️ Visão Geral da Arquitetura

### Padrão Arquitetural High-Level
```
Frontend (Next.js) ↔ API Gateway ↔ Backend Services ↔ Database Cluster
                    ↓
             File Storage (S3/MinIO) + CDN
                    ↓
             APIs Externas (CPF/CEP/PIX)
```

### Princípios Arquiteturais
- **Microservices-Ready**: Design modular permitindo futura separação de serviços
- **Event-Driven**: Processamento assíncrono para operações pesadas (PDFs, imagens)
- **Database-Per-Service**: Limites claros de dados com consistência eventual
- **API-First**: APIs RESTful com especificação OpenAPI
- **Mobile-Ready**: Design responsivo com capacidades PWA

### Características Técnicas
-  **Escalabilidade**: MVP (500 propriedades) → Growth (5K+ propriedades)
-  **Performance**: <300ms response time, 1K usuarios simultâneos
-  **Compliance**: LGPD completo, residência de dados brasileira
-  **Integração**: APIs brasileiras (CEP, CPF, PIX)

---

## 🎨 Arquitetura Frontend

### Stack Principal: **Next.js 14 + App Router**

**Justificativa da Escolha**:
-  **SEO Otimizado**: Server-Side Rendering para listagens de imóveis
-  **Performance**: Otimização automática de imagens para fotos de propriedades
-  **Roteamento**: File-based routing ideal para navegação de imóveis
-  **Integração**: API routes para conexão com backend
-  **Ecossistema**: Excelente suporte da comunidade brasileira

### Estrutura de Componentes
```typescript
src/
├── app/                    # Next.js 14 App Router
│   ├── (public)/          # Rotas públicas (busca de imóveis)
│   │   ├── imoveis/       # Listagem de imóveis
│   │   │   ├── page.tsx   # Lista com filtros
│   │   │   └── loading.tsx
│   │   ├── imovel/[id]/   # Detalhes do imóvel
│   │   │   ├── page.tsx   # Galeria, info, contrato
│   │   │   └── contrato/  # Geração de contrato
│   │   └── layout.tsx     # Layout público com header/footer
│   ├── admin/             # Painel administrativo
│   │   ├── propriedades/  # Gestão de propriedades
│   │   │   ├── page.tsx   # Lista CRUD
│   │   │   ├── criar/     # Formulário criação
│   │   │   └── [id]/      # Edição/visualização
│   │   ├── contratos/     # Gestão de contratos
│   │   │   ├── page.tsx   # Lista todos contratos
│   │   │   └── [id]/      # Detalhes do contrato
│   │   ├── proprietarios/ # Gestão de proprietários
│   │   └── layout.tsx     # Layout admin com sidebar
│   └── api/               # API routes Next.js
│       ├── properties/    # CRUD propriedades
│       ├── contracts/     # Geração contratos
│       ├── upload/        # Upload de arquivos
│       └── auth/          # Autenticação
├── components/
│   ├── ui/                # Componentes base (Button, Input, etc.)
│   │   ├── button.tsx
│   │   ├── input.tsx
│   │   ├── modal.tsx
│   │   └── loading.tsx
│   ├── forms/             # Formulários com validação
│   │   ├── PropertyForm.tsx
│   │   ├── TenantForm.tsx
│   │   └── ContactForm.tsx
│   ├── property/          # Componentes específicos de imóveis
│   │   ├── PropertyCard.tsx
│   │   ├── PropertyGallery.tsx
│   │   ├── PropertyFilters.tsx
│   │   └── PropertySearch.tsx
│   ├── contract/          # Componentes de contrato
│   │   ├── ContractForm.tsx
│   │   ├── ContractPreview.tsx
│   │   └── ContractStatus.tsx
│   └── admin/             # Componentes administrativos
│       ├── Dashboard.tsx
│       ├── PropertyTable.tsx
│       └── ContractTable.tsx
├── lib/
│   ├── api/               # Cliente API
│   │   ├── properties.ts
│   │   ├── contracts.ts
│   │   └── upload.ts
│   ├── validation/        # Schemas Zod
│   │   ├── property.ts
│   │   ├── tenant.ts
│   │   └── brazilian.ts   # Validações BR (CPF, CEP)
│   ├── utils/             # Funções utilitárias
│   │   ├── formatters.ts  # Formato brasileiro (moeda, data)
│   │   ├── brazilian.ts   # Utilitários BR
│   │   └── file.ts        # Manipulação arquivos
│   └── hooks/             # Custom hooks
│       ├── useProperties.ts
│       ├── useContract.ts
│       └── useUpload.ts
├── stores/                # Estado global Zustand
│   ├── propertyStore.ts
│   ├── contractStore.ts
│   └── authStore.ts
└── types/                 # Definições TypeScript
    ├── property.ts
    ├── contract.ts
    ├── user.ts
    └── api.ts
```

### Gerenciamento de Estado: **Zustand + TanStack Query**

**Estratégia de Estado**:
```typescript
// Store de Busca de Propriedades
interface PropertyStore {
  filters: PropertyFilters;
  searchResults: Property[];
  selectedProperty: Property | null;
  isLoading: boolean;
  updateFilters: (filters: Partial<PropertyFilters>) => void;
  clearFilters: () => void;
  selectProperty: (property: Property) => void;
}

// Store de Geração de Contratos
interface ContractStore {
  currentStep: ContractStep; // 'property' | 'tenant' | 'review' | 'generate'
  tenantData: TenantData;
  contractData: ContractData;
  generationStatus: 'idle' | 'generating' | 'complete' | 'error';
  errors: ValidationErrors;
  setTenantData: (data: Partial<TenantData>) => void;
  generateContract: () => Promise<void>;
  resetContract: () => void;
}

// Store de Autenticação
interface AuthStore {
  user: User | null;
  isAuthenticated: boolean;
  permissions: Permission[];
  login: (credentials: LoginData) => Promise<void>;
  logout: () => void;
  checkPermission: (permission: Permission) => boolean;
}
```

### Manipulação de Formulários: **React Hook Form + Zod**

**Schemas de Validação Brasileiros**:
```typescript
// Schema para dados do inquilino
const TenantSchema = z.object({
  nome_completo: z
    .string()
    .min(2, "Nome deve ter pelo menos 2 caracteres")
    .max(255, "Nome muito longo"),
  
  cpf: z
    .string()
    .regex(/^\d{3}\.\d{3}\.\d{3}-\d{2}$/, "CPF deve ter formato XXX.XXX.XXX-XX")
    .refine(validateCPF, "CPF inválido"),
  
  rg: z
    .string()
    .min(5, "RG obrigatório")
    .max(20, "RG inválido"),
  
  email: z
    .string()
    .email("Email inválido")
    .toLowerCase(),
  
  telefone: z
    .string()
    .regex(/^\(\d{2}\)\s\d{4,5}-\d{4}$/, "Telefone formato (XX) XXXXX-XXXX"),
  
  cep: z
    .string()
    .regex(/^\d{5}-\d{3}$/, "CEP formato XXXXX-XXX")
    .refine(async (cep) => await validateCEP(cep), "CEP inválido"),
  
  endereco_completo: z
    .string()
    .min(10, "Endereço completo obrigatório"),
  
  cidade: z.string().min(2, "Cidade obrigatória"),
  estado: z.string().length(2, "Estado deve ter 2 caracteres"),
  
  nacionalidade: z.string().default("brasileiro"),
  estado_civil: z.enum(["solteiro", "casado", "divorciado", "viúvo"]),
  profissao: z.string().min(2, "Profissão obrigatória")
});

// Schema para propriedade
const PropertySchema = z.object({
  numero_unidade: z.string().min(1, "Número da unidade obrigatório"),
  endereco_completo: z.string().min(10, "Endereço completo obrigatório"),
  bairro: z.string().min(2, "Bairro obrigatório"),
  cidade: z.string().min(2, "Cidade obrigatória"),
  estado: z.string().length(2, "Estado inválido"),
  cep: z.string().regex(/^\d{5}-\d{3}$/, "CEP inválido"),
  valor_aluguel: z.number().min(1, "Valor do aluguel obrigatório"),
  valor_condominio: z.number().optional(),
  valor_iptu: z.number().optional(),
  quartos: z.number().min(1, "Mínimo 1 quarto"),
  banheiros: z.number().min(1, "Mínimo 1 banheiro"),
  area_m2: z.number().positive("Área deve ser positiva"),
  mobiliado: z.boolean().default(true),
  permite_pets: z.boolean().default(false),
  vaga_garagem: z.boolean().default(false),
  descricao_completa: z.string().min(50, "Descrição deve ter pelo menos 50 caracteres"),
  descricao_mobilia: z.string().optional()
});
```

### Estratégia de Upload de Arquivos
```typescript
interface FileUploadConfig {
  propertyPhotos: {
    maxFiles: 20;
    maxSize: 5; // MB
    acceptedTypes: ['image/jpeg', 'image/png', 'image/webp'];
    requireThumbnails: true;
  };
  propertyVideos: {
    maxFiles: 3;
    maxSize: 50; // MB  
    acceptedTypes: ['video/mp4', 'video/webm'];
    requireThumbnails: true;
  };
  documents: {
    maxFiles: 10;
    maxSize: 10; // MB
    acceptedTypes: ['application/pdf', 'image/jpeg', 'image/png'];
    encryption: true;
  };
}

// Componente de upload com progress
interface UploadComponentProps {
  config: FileUploadConfig;
  onProgress: (progress: number) => void;
  onComplete: (urls: string[]) => void;
  onError: (error: UploadError) => void;
}
```

---

## ⚙️ Arquitetura Backend

### Stack Principal: **Node.js + Fastify**

**Justificativa da Escolha**:
-  **Performance**: 2x mais rápido que Express.js
-  **Validação**: Schema JSON validation built-in
-  **TypeScript**: Suporte nativo excelente
-  **Plugin System**: Arquitetura modular com plugins
-  **Documentação**: Auto-geração OpenAPI

### Estrutura de Serviços
```typescript
src/
├── app.ts                 # Configuração principal Fastify
├── plugins/               # Plugins Fastify
│   ├── database.ts        # Conexão PostgreSQL
│   ├── redis.ts           # Conexão Redis
│   ├── auth.ts            # Autenticação JWT
│   ├── upload.ts          # Manipulação arquivos
│   └── swagger.ts         # Documentação API
├── routes/
│   ├── properties/        # CRUD propriedades
│   │   ├── index.ts       # Rotas principais
│   │   ├── create.ts      # POST /properties
│   │   ├── list.ts        # GET /properties (com filtros)
│   │   ├── details.ts     # GET /properties/:id
│   │   └── update.ts      # PUT /properties/:id
│   ├── contracts/         # Sistema geração contratos
│   │   ├── index.ts       # Rotas contratos
│   │   ├── generate.ts    # POST /contracts/generate
│   │   ├── download.ts    # GET /contracts/:id/pdf
│   │   └── upload.ts      # POST /contracts/:id/signed
│   ├── admin/             # APIs painel admin
│   │   ├── dashboard.ts   # Métricas e estatísticas
│   │   ├── users.ts       # Gestão usuários
│   │   └── reports.ts     # Relatórios
│   ├── upload/            # Upload de arquivos
│   │   ├── property-media.ts # Fotos e vídeos
│   │   ├── documents.ts   # Documentos
│   │   └── contracts.ts   # Contratos assinados
│   └── auth/              # Autenticação
│       ├── login.ts       # POST /auth/login
│       ├── refresh.ts     # POST /auth/refresh
│       └── logout.ts      # POST /auth/logout
├── services/
│   ├── PropertyService.ts # Lógica negócio propriedades
│   ├── ContractService.ts # Geração contratos
│   ├── PDFService.ts      # Manipulação PDF
│   ├── FileService.ts     # Gerenciamento arquivos
│   ├── EmailService.ts    # Envio emails
│   ├── BrazilianAPIService.ts # APIs brasileiras (CEP, CPF)
│   └── CacheService.ts    # Cache Redis
├── models/                # Modelos banco dados
│   ├── Property.ts        # Modelo propriedades
│   ├── Contract.ts        # Modelo contratos
│   ├── Owner.ts           # Modelo proprietários
│   ├── File.ts            # Modelo arquivos
│   └── User.ts            # Modelo usuários
├── middleware/            # Middlewares personalizados
│   ├── authentication.ts  # Validação JWT
│   ├── authorization.ts   # Controle permissões
│   ├── validation.ts      # Validação dados
│   ├── rateLimit.ts       # Rate limiting
│   ├── logging.ts         # Logs estruturados
│   └── errorHandler.ts    # Tratamento erros
├── utils/
│   ├── brazilian-validators.ts # Validadores BR (CPF, CEP, telefone)
│   ├── pdf-generator.ts   # Geração PDFs
│   ├── file-handler.ts    # Manipulação arquivos
│   ├── image-processor.ts # Processamento imagens
│   ├── formatters.ts      # Formatações brasileiras
│   └── security.ts        # Utilitários segurança
├── config/
│   ├── database.ts        # Configuração banco
│   ├── redis.ts           # Configuração cache
│   ├── storage.ts         # Configuração storage
│   ├── email.ts           # Configuração email
│   └── environment.ts     # Variáveis ambiente
└── types/                 # Definições TypeScript
    ├── property.ts
    ├── contract.ts
    ├── user.ts
    ├── api.ts
    └── brazilian.ts       # Tipos específicos BR
```

### Design de API: **RESTful com URLs Resource-Based**

**Endpoints Principais**:
```http
# APIs Públicas de Propriedades
GET    /api/v1/properties              # Listar propriedades com filtros
GET    /api/v1/properties/:id          # Detalhes da propriedade
GET    /api/v1/properties/:id/photos   # Mídia da propriedade
GET    /api/v1/properties/search       # Busca avançada

# Geração de Contratos
POST   /api/v1/contracts/generate      # Gerar PDF do contrato
GET    /api/v1/contracts/:id           # Detalhes do contrato
POST   /api/v1/contracts/:id/upload    # Upload contrato assinado
GET    /api/v1/contracts/:id/download  # Download PDF
PUT    /api/v1/contracts/:id/status    # Atualizar status

# APIs Administrativas
POST   /api/v1/admin/properties        # Criar propriedade
PUT    /api/v1/admin/properties/:id    # Atualizar propriedade
DELETE /api/v1/admin/properties/:id    # Remover propriedade
GET    /api/v1/admin/contracts         # Listar todos contratos
GET    /api/v1/admin/dashboard         # Métricas dashboard

# Gestão de Arquivos
POST   /api/v1/upload/property-media   # Upload fotos/vídeos propriedade
POST   /api/v1/upload/documents        # Upload documentos
DELETE /api/v1/upload/:fileId          # Remover arquivo

# Autenticação
POST   /api/v1/auth/login              # Login usuário
POST   /api/v1/auth/refresh            # Refresh token
POST   /api/v1/auth/logout             # Logout

# APIs Brasileiras
GET    /api/v1/brazilian/cep/:cep      # Consulta CEP
POST   /api/v1/brazilian/validate-cpf  # Validar CPF
GET    /api/v1/brazilian/cities/:state # Cidades por estado
```

### Estratégia de Autenticação: **JWT + Controle Baseado em Roles**

```typescript
interface UserPayload {
  id: string;
  email: string;
  nome: string;
  role: UserRole;
  permissions: Permission[];
  iat: number;
  exp: number;
}

// Definições de roles
enum UserRole {
  SUPER_ADMIN = 'super_admin',
  ADMIN = 'admin',
  OWNER = 'owner',
  TENANT = 'tenant'
}

// Sistema de permissões granular
interface Permission {
  resource: 'property' | 'contract' | 'user' | 'report';
  action: 'create' | 'read' | 'update' | 'delete' | 'list';
  scope?: 'all' | 'own';
}

// Configuração de roles
const RolePermissions = {
  [UserRole.SUPER_ADMIN]: [
    { resource: '*', action: '*', scope: 'all' }
  ],
  [UserRole.ADMIN]: [
    { resource: 'property', action: '*', scope: 'all' },
    { resource: 'contract', action: '*', scope: 'all' },
    { resource: 'user', action: 'read', scope: 'all' },
    { resource: 'report', action: 'read', scope: 'all' }
  ],
  [UserRole.OWNER]: [
    { resource: 'property', action: '*', scope: 'own' },
    { resource: 'contract', action: 'read', scope: 'own' }
  ],
  [UserRole.TENANT]: [
    { resource: 'property', action: 'read', scope: 'all' },
    { resource: 'contract', action: 'read', scope: 'own' }
  ]
} as const;
```

### Sistema de Geração PDF: **Aprimorado da Especificação Existente**

```typescript
interface PDFGenerationService {
  generateContract(data: ContractData): Promise<PDFResult>;
  fillTemplate(template: PDFTemplate, data: any): Promise<Buffer>;
  addSignatureFields(pdf: Buffer): Promise<Buffer>;
  watermarkPDF(pdf: Buffer, watermark: WatermarkOptions): Promise<Buffer>;
  compressPDF(pdf: Buffer): Promise<Buffer>;
  validatePDF(pdf: Buffer): Promise<ValidationResult>;
}

// Gerenciamento de templates
interface ContractTemplate {
  id: string;
  name: string;
  version: string;
  fields: TemplateField[];
  validationRules: ValidationRule[];
  pdfTemplate: Buffer;
  createdAt: Date;
  updatedAt: Date;
  active: boolean;
}

// Campo de template com validação
interface TemplateField {
  key: string; // Ex: "{{proprietario.nome_completo}}"
  type: 'text' | 'number' | 'date' | 'currency';
  required: boolean;
  validation?: string; // Regex para validação
  defaultValue?: string;
  formatting?: FieldFormatting;
}

// Configuração de processamento
interface PDFProcessingConfig {
  compression: {
    enabled: boolean;
    level: 'low' | 'medium' | 'high';
  };
  watermark: {
    enabled: boolean;
    text?: string;
    image?: string;
    position: 'center' | 'corner' | 'header' | 'footer';
    opacity: number;
  };
  security: {
    encrypt: boolean;
    allowPrint: boolean;
    allowCopy: boolean;
    allowEdit: boolean;
  };
}
```

---

## 🗄️ Design Completo do Banco de Dados

### Banco Principal: **PostgreSQL 15 com Extensões**

```sql
-- Extensões necessárias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm"; -- Para busca textual
CREATE EXTENSION IF NOT EXISTS "unaccent"; -- Para remover acentos na busca

-- Tabela de Proprietários (Aprimorada)
CREATE TABLE proprietarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nome_completo VARCHAR(255) NOT NULL,
    nacionalidade VARCHAR(50) DEFAULT 'brasileiro',
    estado_civil VARCHAR(50),
    profissao VARCHAR(100),
    cpf VARCHAR(14) UNIQUE NOT NULL,
    endereco_completo TEXT,
    cidade VARCHAR(100),
    estado VARCHAR(2),
    cep VARCHAR(9),
    email_contato VARCHAR(255) UNIQUE,
    telefone VARCHAR(20),
    pix_pagamento VARCHAR(255),
    avatar_url VARCHAR(500),
    ativo BOOLEAN DEFAULT true,
    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID,
    updated_by UUID,
    -- Constraints
    CONSTRAINT valid_cpf CHECK (cpf ~ '^\d{3}\.\d{3}\.\d{3}-\d{2}$'),
    CONSTRAINT valid_email CHECK (email_contato ~ '^[^@]+@[^@]+\.[^@]+$'),
    CONSTRAINT valid_cep CHECK (cep ~ '^\d{5}-\d{3}$')
);

-- Tabela de Apartamentos (Expandida)
CREATE TABLE apartamentos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proprietario_id UUID REFERENCES proprietarios(id) ON DELETE CASCADE,
    numero_unidade VARCHAR(10) NOT NULL,
    endereco_completo TEXT NOT NULL,
    bairro VARCHAR(100),
    cidade VARCHAR(100),
    estado VARCHAR(2),
    cep VARCHAR(9),
    tipo_imovel VARCHAR(100) DEFAULT 'condomínio residencial',
    
    -- Descrições e características
    descricao_completa TEXT NOT NULL,
    descricao_mobilia TEXT,
    quartos INTEGER DEFAULT 1 CHECK (quartos > 0),
    banheiros INTEGER DEFAULT 1 CHECK (banheiros > 0),
    area_m2 DECIMAL(6,2) CHECK (area_m2 > 0),
    mobiliado BOOLEAN DEFAULT true,
    permite_pets BOOLEAN DEFAULT false,
    vaga_garagem BOOLEAN DEFAULT false,
    
    -- Valores financeiros
    valor_aluguel DECIMAL(10,2) NOT NULL CHECK (valor_aluguel > 0),
    valor_condominio DECIMAL(10,2) CHECK (valor_condominio >= 0),
    valor_iptu DECIMAL(10,2) CHECK (valor_iptu >= 0),
    dia_vencimento_sugerido INTEGER DEFAULT 10 CHECK (dia_vencimento_sugerido BETWEEN 1 AND 31),
    
    -- Status e disponibilidade
    disponivel BOOLEAN DEFAULT true,
    destacado BOOLEAN DEFAULT false, -- Para propriedades em destaque
    
    -- Storage de mídia (JSONB para flexibilidade)
    fotos JSONB DEFAULT '[]'::jsonb,
    videos JSONB DEFAULT '[]'::jsonb,
    documentos JSONB DEFAULT '[]'::jsonb,
    
    -- Otimização para busca
    search_vector TSVECTOR,
    
    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID,
    updated_by UUID,
    
    -- Constraints
    CONSTRAINT valid_cep_apt CHECK (cep ~ '^\d{5}-\d{3}$'),
    CONSTRAINT unique_unidade_endereco UNIQUE (numero_unidade, endereco_completo)
);

-- Índices otimizados para busca e performance
CREATE INDEX apartamentos_search_idx ON apartamentos USING GIN(search_vector);
CREATE INDEX apartamentos_location_idx ON apartamentos(cidade, bairro);
CREATE INDEX apartamentos_price_idx ON apartamentos(valor_aluguel);
CREATE INDEX apartamentos_available_idx ON apartamentos(disponivel) WHERE disponivel = true;
CREATE INDEX apartamentos_owner_idx ON apartamentos(proprietario_id);
CREATE INDEX apartamentos_features_idx ON apartamentos(quartos, banheiros, mobiliado, permite_pets);

-- Tabela de Contratos (Expandida)
CREATE TABLE contratos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    numero_contrato VARCHAR(50) UNIQUE NOT NULL,
    apartamento_id UUID REFERENCES apartamentos(id) ON DELETE RESTRICT,
    
    -- Dados completos do locatário em JSONB
    locatario_dados JSONB NOT NULL,
    
    -- Datas e prazos
    data_inicio DATE NOT NULL,
    data_fim DATE NOT NULL,
    data_assinatura TIMESTAMP,
    data_vencimento_renovacao DATE GENERATED ALWAYS AS (data_fim - INTERVAL '60 days') STORED,
    
    -- Valores financeiros
    valor_aluguel DECIMAL(10,2) NOT NULL CHECK (valor_aluguel > 0),
    valor_caucao DECIMAL(10,2) NOT NULL CHECK (valor_caucao >= 0),
    dia_vencimento INTEGER NOT NULL CHECK (dia_vencimento BETWEEN 1 AND 31),
    
    -- Status e controle
    status VARCHAR(50) DEFAULT 'gerado' CHECK (status IN ('gerado', 'enviado', 'assinado', 'ativo', 'cancelado', 'expirado', 'renovado')),
    
    -- Armazenamento de documentos
    pdf_path VARCHAR(500),
    pdf_assinado_path VARCHAR(500),
    hash_documento VARCHAR(255), -- Para integridade do documento
    assinado_digitalmente BOOLEAN DEFAULT false,
    
    -- Observações e notas
    observacoes TEXT,
    clausulas_especiais TEXT,
    
    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    created_by UUID,
    updated_by UUID,
    
    -- Constraints
    CONSTRAINT valid_period CHECK (data_fim > data_inicio),
    CONSTRAINT valid_rental_amount CHECK (valor_aluguel > 0)
);

-- Índices para contratos
CREATE INDEX contratos_apartment_idx ON contratos(apartamento_id);
CREATE INDEX contratos_status_idx ON contratos(status);
CREATE INDEX contratos_dates_idx ON contratos(data_inicio, data_fim);
CREATE INDEX contratos_renewal_idx ON contratos(data_vencimento_renovacao) WHERE status = 'ativo';

-- Tabela de Histórico de Contratos (Auditoria)
CREATE TABLE contrato_historico (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    contrato_id UUID REFERENCES contratos(id) ON DELETE CASCADE,
    status_anterior VARCHAR(50),
    status_novo VARCHAR(50) NOT NULL,
    observacoes TEXT,
    dados_alteracao JSONB, -- Snapshot das alterações
    created_at TIMESTAMP DEFAULT NOW(),
    created_by UUID
);

-- Tabela de Arquivos (Centralizada)
CREATE TABLE arquivos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    nome_original VARCHAR(255) NOT NULL,
    nome_arquivo VARCHAR(255) NOT NULL UNIQUE,
    caminho_completo VARCHAR(1000) NOT NULL,
    url_publica VARCHAR(1000),
    
    -- Metadados do arquivo
    tipo_mime VARCHAR(100) NOT NULL,
    tamanho_bytes BIGINT NOT NULL CHECK (tamanho_bytes > 0),
    hash_md5 VARCHAR(32) NOT NULL,
    hash_sha256 VARCHAR(64),
    
    -- Classificação e relacionamento
    categoria VARCHAR(50) NOT NULL CHECK (categoria IN ('property_photo', 'property_video', 'contract_pdf', 'document', 'avatar')),
    relacionado_id UUID,
    relacionado_tipo VARCHAR(50),
    
    -- Configurações de acesso
    publico BOOLEAN DEFAULT false,
    expires_at TIMESTAMP, -- Para links temporários
    
    -- Processamento de mídia
    processado BOOLEAN DEFAULT false,
    metadata JSONB DEFAULT '{}'::jsonb, -- Dimensões, duração, etc.
    
    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    created_by UUID,
    
    -- Constraints
    CONSTRAINT valid_category_relation CHECK (
        (categoria = 'property_photo' AND relacionado_tipo = 'apartamento') OR
        (categoria = 'property_video' AND relacionado_tipo = 'apartamento') OR
        (categoria = 'contract_pdf' AND relacionado_tipo = 'contrato') OR
        (categoria = 'document') OR
        (categoria = 'avatar' AND relacionado_tipo = 'usuario')
    )
);

-- Índices para arquivos
CREATE INDEX arquivos_relation_idx ON arquivos(relacionado_id, relacionado_tipo);
CREATE INDEX arquivos_category_idx ON arquivos(categoria);
CREATE INDEX arquivos_public_idx ON arquivos(publico) WHERE publico = true;
CREATE INDEX arquivos_hash_idx ON arquivos(hash_md5);

-- Tabela de Usuários (Sistema Admin)
CREATE TABLE usuarios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    senha_hash VARCHAR(255) NOT NULL,
    nome VARCHAR(255) NOT NULL,
    avatar_url VARCHAR(500),
    
    -- Controle de acesso
    role VARCHAR(50) DEFAULT 'admin' CHECK (role IN ('super_admin', 'admin', 'owner', 'tenant')),
    permissions JSONB DEFAULT '[]'::jsonb,
    ativo BOOLEAN DEFAULT true,
    
    -- Controle de sessão
    ultimo_login TIMESTAMP,
    tentativas_login INTEGER DEFAULT 0,
    bloqueado_ate TIMESTAMP,
    
    -- Preferências
    preferencias JSONB DEFAULT '{}'::jsonb,
    
    -- Audit fields
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    
    -- Constraints
    CONSTRAINT valid_email_user CHECK (email ~ '^[^@]+@[^@]+\.[^@]+$')
);

-- Índices para usuários
CREATE INDEX usuarios_email_idx ON usuarios(email);
CREATE INDEX usuarios_role_idx ON usuarios(role);
CREATE INDEX usuarios_active_idx ON usuarios(ativo) WHERE ativo = true;

-- Tabela de Logs de Sistema (Auditoria Completa)
CREATE TABLE logs_sistema (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    usuario_id UUID REFERENCES usuarios(id),
    acao VARCHAR(100) NOT NULL,
    recurso VARCHAR(100) NOT NULL,
    recurso_id UUID,
    detalhes JSONB,
    ip_address INET,
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Índices para logs
CREATE INDEX logs_usuario_idx ON logs_sistema(usuario_id);
CREATE INDEX logs_acao_idx ON logs_sistema(acao);
CREATE INDEX logs_data_idx ON logs_sistema(created_at);

-- Função para atualizar search_vector automaticamente
CREATE OR REPLACE FUNCTION update_search_vector() RETURNS trigger AS $$
BEGIN
    NEW.search_vector := 
        setweight(to_tsvector('portuguese', unaccent(COALESCE(NEW.endereco_completo, ''))), 'A') ||
        setweight(to_tsvector('portuguese', unaccent(COALESCE(NEW.bairro, ''))), 'A') ||
        setweight(to_tsvector('portuguese', unaccent(COALESCE(NEW.cidade, ''))), 'B') ||
        setweight(to_tsvector('portuguese', unaccent(COALESCE(NEW.descricao_completa, ''))), 'C') ||
        setweight(to_tsvector('portuguese', unaccent(COALESCE(NEW.descricao_mobilia, ''))), 'D') ||
        setweight(to_tsvector('portuguese', NEW.quartos::text || ' quartos'), 'C') ||
        setweight(to_tsvector('portuguese', NEW.banheiros::text || ' banheiros'), 'C') ||
        setweight(to_tsvector('portuguese', CASE WHEN NEW.mobiliado THEN 'mobiliado' ELSE 'vazio' END), 'D') ||
        setweight(to_tsvector('portuguese', CASE WHEN NEW.permite_pets THEN 'pets permitidos' ELSE '' END), 'D') ||
        setweight(to_tsvector('portuguese', CASE WHEN NEW.vaga_garagem THEN 'garagem' ELSE '' END), 'D');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger para atualização automática do search_vector
CREATE TRIGGER update_apartamentos_search_vector
    BEFORE INSERT OR UPDATE ON apartamentos
    FOR EACH ROW EXECUTE FUNCTION update_search_vector();

-- Função para gerar número de contrato único
CREATE OR REPLACE FUNCTION generate_contract_number() RETURNS trigger AS $$
BEGIN
    NEW.numero_contrato := 'CT' || TO_CHAR(NOW(), 'YYYY') || LPAD(nextval('contract_sequence')::text, 6, '0');
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Sequence para numeração de contratos
CREATE SEQUENCE contract_sequence START 1;

-- Trigger para gerar número de contrato
CREATE TRIGGER generate_contract_number_trigger
    BEFORE INSERT ON contratos
    FOR EACH ROW EXECUTE FUNCTION generate_contract_number();

-- Função para log automático de alterações
CREATE OR REPLACE FUNCTION log_changes() RETURNS trigger AS $$
BEGIN
    INSERT INTO logs_sistema (acao, recurso, recurso_id, detalhes)
    VALUES (
        TG_OP,
        TG_TABLE_NAME,
        COALESCE(NEW.id, OLD.id),
        jsonb_build_object(
            'old', to_jsonb(OLD),
            'new', to_jsonb(NEW)
        )
    );
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

-- Triggers para auditoria automática
CREATE TRIGGER audit_proprietarios AFTER INSERT OR UPDATE OR DELETE ON proprietarios
    FOR EACH ROW EXECUTE FUNCTION log_changes();

CREATE TRIGGER audit_apartamentos AFTER INSERT OR UPDATE OR DELETE ON apartamentos
    FOR EACH ROW EXECUTE FUNCTION log_changes();

CREATE TRIGGER audit_contratos AFTER INSERT OR UPDATE OR DELETE ON contratos
    FOR EACH ROW EXECUTE FUNCTION log_changes();
```

### Estratégia de Cache: **Redis para Performance**

```typescript
interface CacheStrategy {
  // Tempos de cache em segundos
  propertyList: 300;        // 5 minutos para listagens
  propertyDetails: 900;     // 15 minutos para detalhes
  contractTemplates: 3600;  // 1 hora para templates
  cepLookup: 86400;        // 24 horas para consultas CEP
  userSessions: 1800;      // 30 minutos para sessões
  searchResults: 600;      // 10 minutos para resultados busca
  dashboardMetrics: 1800;  // 30 minutos para métricas admin
}

// Padrões de chave para cache
const CacheKeys = {
  propertyList: (filters: string) => `properties:list:${btoa(filters)}`,
  propertyDetails: (id: string) => `property:${id}`,
  propertyPhotos: (id: string) => `property:${id}:photos`,
  contractTemplate: (id: string) => `template:${id}`,
  cepData: (cep: string) => `cep:${cep}`,
  searchResults: (query: string, filters: string) => `search:${btoa(query + filters)}`,
  userSession: (userId: string) => `session:${userId}`,
  dashboardData: (userId: string) => `dashboard:${userId}`
};

// Implementação do serviço de cache
class CacheService {
  private redis: RedisClient;

  async get<T>(key: string): Promise<T | null> {
    const data = await this.redis.get(key);
    return data ? JSON.parse(data) : null;
  }

  async set<T>(key: string, value: T, ttl: number): Promise<void> {
    await this.redis.setex(key, ttl, JSON.stringify(value));
  }

  async invalidate(pattern: string): Promise<void> {
    const keys = await this.redis.keys(pattern);
    if (keys.length > 0) {
      await this.redis.del(...keys);
    }
  }

  // Cache inteligente para propriedades
  async cacheProperty(property: Property): Promise<void> {
    const key = CacheKeys.propertyDetails(property.id);
    await this.set(key, property, CacheStrategy.propertyDetails);
    
    // Invalidar cache de listagens relacionadas
    await this.invalidate(`properties:list:*${property.cidade}*`);
  }
}
```

---

##  Arquitetura de Storage & Mídia

### Estratégia de Storage: **Abordagem Híbrida**

**Desenvolvimento Local**: MinIO (S3-compatible)  
**Produção**: AWS S3 + CloudFront CDN  

```typescript
interface StorageConfig {
  development: {
    provider: 'minio';
    endpoint: 'localhost:9000';
    accessKey: 'minioadmin';
    secretKey: 'minioadmin';
    bucket: 'rental-website-dev';
    region: 'us-east-1';
  };
  production: {
    provider: 's3';
    region: 'sa-east-1'; // São Paulo
    bucket: 'rental-website-prod';
    cdn: 'https://cdn.imoveis.example.com';
    accessKey: process.env.AWS_ACCESS_KEY;
    secretKey: process.env.AWS_SECRET_KEY;
  };
}

// Organização de arquivos no storage
const StoragePaths = {
  propertyPhotos: 'properties/{propertyId}/photos/{year}/{month}/',
  propertyVideos: 'properties/{propertyId}/videos/{year}/{month}/',
  contractsPDF: 'contracts/{year}/{month}/{contractId}/',
  signedContracts: 'contracts/signed/{year}/{month}/',
  documents: 'documents/{category}/{year}/{month}/',
  thumbnails: 'thumbnails/{size}/{originalId}/',
  tempUploads: 'temp/{userId}/{sessionId}/'
};
```

### Pipeline de Processamento de Imagens

```typescript
interface ImageProcessingConfig {
  thumbnailSizes: [150, 300, 600, 800, 1200, 1600];
  formats: ['webp', 'jpeg', 'png'];
  quality: {
    webp: 85;
    jpeg: 90;
    png: 95;
  };
  watermark: {
    enabled: boolean;
    text?: string;
    image?: string;
    position: 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right' | 'center';
    opacity: number; // 0-100
  };
  optimization: {
    compress: boolean;
    progressive: boolean; // Para JPEGs
    stripMetadata: boolean;
  };
}

// Job de processamento assíncrono
interface MediaProcessingJob {
  id: string;
  type: 'image_resize' | 'video_thumbnail' | 'pdf_watermark' | 'image_optimize';
  sourceUrl: string;
  targetFormats: string[];
  targetSizes: number[];
  watermarkOptions?: WatermarkOptions;
  propertyId: string;
  priority: 'high' | 'normal' | 'low';
  status: 'pending' | 'processing' | 'completed' | 'failed';
  createdAt: Date;
  completedAt?: Date;
  errorMessage?: string;
}

// Serviço de processamento
class MediaProcessingService {
  async processPropertyPhotos(photos: UploadedFile[], propertyId: string): Promise<ProcessedMedia[]> {
    const jobs: MediaProcessingJob[] = photos.map(photo => ({
      id: uuid(),
      type: 'image_resize',
      sourceUrl: photo.url,
      targetFormats: ['webp', 'jpeg'],
      targetSizes: [300, 600, 1200],
      propertyId,
      priority: 'high',
      status: 'pending',
      createdAt: new Date()
    }));

    // Processar em paralelo com limite de concorrência
    const processed = await Promise.allSettled(
      jobs.map(job => this.processJob(job))
    );

    return processed
      .filter(result => result.status === 'fulfilled')
      .map(result => (result as PromiseFulfilledResult<ProcessedMedia>).value);
  }

  private async processJob(job: MediaProcessingJob): Promise<ProcessedMedia> {
    // Implementação usando Sharp para imagens
    // e FFmpeg para vídeos
  }
}
```

---

## 🇧🇷 Integração com Market Brasileiro

### Serviço de Consulta CEP
```typescript
interface CEPService {
  lookupAddress(cep: string): Promise<AddressData>;
  validateCEP(cep: string): boolean;
  getCityFromCEP(cep: string): Promise<string>;
  getNeighborhoodsFromCity(city: string, state: string): Promise<string[]>;
}

class BrazilianCEPService implements CEPService {
  private cacheService: CacheService;

  async lookupAddress(cep: string): Promise<AddressData> {
    // Verificar cache primeiro
    const cacheKey = CacheKeys.cepData(cep);
    let addressData = await this.cacheService.get<AddressData>(cacheKey);
    
    if (!addressData) {
      // Buscar em APIs brasileiras (ViaCEP, PostalCode, etc.)
      addressData = await this.fetchFromViaCEP(cep);
      
      if (addressData) {
        // Cache por 24 horas
        await this.cacheService.set(cacheKey, addressData, 86400);
      }
    }

    return addressData;
  }

  private async fetchFromViaCEP(cep: string): Promise<AddressData> {
    const cleanCEP = cep.replace(/\D/g, '');
    const response = await fetch(`https://viacep.com.br/ws/${cleanCEP}/json/`);
    
    if (!response.ok) {
      throw new Error('CEP service unavailable');
    }

    const data = await response.json();
    
    if (data.erro) {
      throw new Error('CEP not found');
    }

    return {
      cep: data.cep,
      logradouro: data.logradouro,
      complemento: data.complemento,
      bairro: data.bairro,
      localidade: data.localidade,
      uf: data.uf,
      unidade: data.unidade,
      ibge: data.ibge,
      gia: data.gia
    };
  }
}
```

### Validação CPF Brasileira
```typescript
interface CPFService {
  validateFormat(cpf: string): boolean;
  validateChecksum(cpf: string): boolean;
  formatCPF(cpf: string): string;
  cleanCPF(cpf: string): string;
}

class BrazilianCPFService implements CPFService {
  validateFormat(cpf: string): boolean {
    // Verifica formato XXX.XXX.XXX-XX
    const cpfRegex = /^\d{3}\.\d{3}\.\d{3}-\d{2}$/;
    return cpfRegex.test(cpf);
  }

  validateChecksum(cpf: string): boolean {
    const cleanCPF = this.cleanCPF(cpf);
    
    // Verifica sequências inválidas
    if (cleanCPF.length !== 11 || /^(\d)\1{10}$/.test(cleanCPF)) {
      return false;
    }

    // Algoritmo de validação dos dígitos verificadores
    let sum = 0;
    for (let i = 0; i < 9; i++) {
      sum += parseInt(cleanCPF[i]) * (10 - i);
    }
    
    let firstDigit = 11 - (sum % 11);
    if (firstDigit >= 10) firstDigit = 0;

    sum = 0;
    for (let i = 0; i < 10; i++) {
      sum += parseInt(cleanCPF[i]) * (11 - i);
    }
    
    let secondDigit = 11 - (sum % 11);
    if (secondDigit >= 10) secondDigit = 0;

    return (
      parseInt(cleanCPF[9]) === firstDigit &&
      parseInt(cleanCPF[10]) === secondDigit
    );
  }

  formatCPF(cpf: string): string {
    const clean = this.cleanCPF(cpf);
    return clean.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
  }

  cleanCPF(cpf: string): string {
    return cpf.replace(/\D/g, '');
  }
}
```

### Integração PIX (Para Pagamentos Futuros)
```typescript
interface PIXService {
  generateQRCode(paymentData: PIXPaymentData): Promise<PIXCode>;
  validatePIXKey(key: string, type: PIXKeyType): boolean;
  getPaymentStatus(transactionId: string): Promise<PaymentStatus>;
  createPaymentIntent(amount: number, description: string): Promise<PaymentIntent>;
}

interface PIXPaymentData {
  amount: number;
  description: string;
  pixKey: string;
  pixKeyType: 'email' | 'cpf' | 'phone' | 'random';
  merchantName: string;
  merchantCity: string;
  transactionId: string;
}

class PIXPaymentService implements PIXService {
  async generateQRCode(paymentData: PIXPaymentData): Promise<PIXCode> {
    // Implementação do padrão EMV para PIX
    const payload = this.buildEMVPayload(paymentData);
    const qrCodeImage = await QRCode.toBuffer(payload, {
      width: 300,
      margin: 2,
      color: {
        dark: '#000000',
        light: '#FFFFFF'
      }
    });

    return {
      payload,
      qrCodeImage: qrCodeImage.toString('base64'),
      copyPasteCode: payload
    };
  }

  validatePIXKey(key: string, type: PIXKeyType): boolean {
    switch (type) {
      case 'email':
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(key);
      case 'cpf':
        return new BrazilianCPFService().validateChecksum(key);
      case 'phone':
        return /^\+55\d{10,11}$/.test(key);
      case 'random':
        return /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(key);
      default:
        return false;
    }
  }

  private buildEMVPayload(data: PIXPaymentData): string {
    // Implementação do padrão EMV QR Code para PIX
    // Retorna string no formato padrão brasileiro
  }
}
```

---

## 🔐 Segurança & Compliance LGPD

### Estratégia de Proteção de Dados
```typescript
interface LGPDComplianceConfig {
  // Minimização de dados
  dataMinimization: {
    collectOnlyNecessary: true;
    automaticAnonymization: true;
    purposeLimitation: true;
  };

  // Gestão de consentimento
  consentManagement: {
    explicitConsent: true;
    consentTracking: true;
    withdrawalMechanism: true;
    consentRenewPeriod: '2 years';
  };

  // Retenção de dados
  dataRetention: {
    inactiveContracts: '5 years';
    personalDataAfterLastContact: '2 years';
    systemLogs: '6 months';
    auditLogs: '5 years';
    tempFiles: '7 days';
  };

  // Direitos do titular
  subjectRights: {
    dataAccess: true;
    dataPortability: true;
    dataRectification: true;
    dataErasure: true;
    processingRestriction: true;
  };
}

// Controles de privacidade implementados
interface PrivacyControls {
  // Exportação de dados pessoais
  exportPersonalData(userId: string): Promise<PersonalDataExport>;
  
  // Anonimização de dados
  anonymizeUserData(userId: string): Promise<AnonymizationResult>;
  
  // Exclusão de dados pessoais
  erasePersonalData(userId: string): Promise<ErasureResult>;
  
  // Retirada de consentimento
  withdrawConsent(userId: string, consentType: ConsentType): Promise<void>;
  
  // Log de acessos a dados pessoais
  logDataAccess(userId: string, accessor: string, purpose: string): Promise<void>;
  
  // Relatório de conformidade
  generateComplianceReport(period: DateRange): Promise<ComplianceReport>;
}

class LGPDComplianceService implements PrivacyControls {
  async exportPersonalData(userId: string): Promise<PersonalDataExport> {
    // Coletar todos os dados pessoais do usuário
    const userData = await this.collectUserData(userId);
    
    return {
      userId,
      exportDate: new Date(),
      data: {
        personalInfo: userData.personal,
        contracts: userData.contracts,
        communications: userData.communications,
        accessLogs: userData.accessLogs
      },
      format: 'JSON',
      downloadUrl: await this.generateSecureDownloadLink(userData)
    };
  }

  async anonymizeUserData(userId: string): Promise<AnonymizationResult> {
    const anonymizationMap = new Map<string, string>();
    
    // Gerar identificadores anônimos
    const anonId = `ANON_${crypto.randomUUID()}`;
    
    // Anonimizar em todas as tabelas relevantes
    await this.database.transaction(async (tx) => {
      // Substituir dados pessoais por valores anônimos
      await tx.update('contratos')
        .set({
          locatario_dados: this.anonymizeJSON(userData.locatario_dados, anonymizationMap)
        })
        .where('locatario_dados->>"cpf"', userData.cpf);

      // Manter apenas dados essenciais para auditoria
      await tx.update('logs_sistema')
        .set({ usuario_id: anonId })
        .where('usuario_id', userId);
    });

    return {
      anonymizedId: anonId,
      originalDataRemoved: true,
      auditTrailPreserved: true,
      anonymizationDate: new Date()
    };
  }
}
```

### Headers de Segurança & Middleware
```typescript
const securityConfig = {
  helmet: {
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        imgSrc: ["'self'", "https://cdn.imoveis.example.com", "data:"],
        scriptSrc: ["'self'", "'unsafe-inline'", "https://apis.google.com"],
        styleSrc: ["'self'", "'unsafe-inline'", "https://fonts.googleapis.com"],
        fontSrc: ["'self'", "https://fonts.gstatic.com"],
        connectSrc: ["'self'", "https://api.imoveis.example.com"],
        objectSrc: ["'none'"],
        mediaSrc: ["'self'", "https://cdn.imoveis.example.com"]
      }
    },
    crossOriginEmbedderPolicy: false // Para compatibility com uploads
  },
  
  cors: {
    origin: process.env.ALLOWED_ORIGINS?.split(',') || ['http://localhost:3000'],
    credentials: true,
    optionsSuccessStatus: 200,
    methods: ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS']
  },
  
  rateLimit: {
    windowMs: 15 * 60 * 1000, // 15 minutos
    max: 100, // 100 requests por IP por janela
    skipSuccessfulRequests: false,
    skipFailedRequests: false,
    keyGenerator: (req) => {
      return req.ip || req.connection.remoteAddress || 'unknown';
    },
    handler: (req, res) => {
      res.status(429).json({
        error: 'Too Many Requests',
        message: 'Muitas tentativas. Tente novamente em alguns minutos.',
        retryAfter: Math.round(req.rateLimit.msBeforeNext / 1000) || 1
      });
    }
  }
};

// Middleware de segurança personalizado
const securityMiddleware = {
  // Validação de token JWT
  authenticateToken: async (request: FastifyRequest, reply: FastifyReply) => {
    const authHeader = request.headers.authorization;
    const token = authHeader && authHeader.split(' ')[1];

    if (!token) {
      throw new UnauthorizedError('Token de acesso requerido');
    }

    try {
      const decoded = jwt.verify(token, process.env.JWT_SECRET!) as UserPayload;
      request.user = decoded;
    } catch (error) {
      throw new UnauthorizedError('Token inválido');
    }
  },

  // Controle de permissões
  requirePermission: (permission: Permission) => {
    return async (request: FastifyRequest, reply: FastifyReply) => {
      if (!request.user) {
        throw new UnauthorizedError('Usuário não autenticado');
      }

      const hasPermission = request.user.permissions.some(p => 
        (p.resource === permission.resource || p.resource === '*') &&
        (p.action === permission.action || p.action === '*')
      );

      if (!hasPermission) {
        throw new ForbiddenError('Permissão insuficiente');
      }
    };
  },

  // Log de auditoria
  auditLog: async (request: FastifyRequest, reply: FastifyReply) => {
    const logData = {
      userId: request.user?.id,
      action: `${request.method} ${request.url}`,
      ipAddress: request.ip,
      userAgent: request.headers['user-agent'],
      timestamp: new Date()
    };

    // Log assíncrono para não impactar performance
    setImmediate(() => {
      auditLogger.info(logData);
    });
  }
};
```

---

##  Infraestrutura & DevOps

### Recomendações de Hosting (Contexto Brasileiro)

#### **Opção 1: AWS São Paulo (Recomendado para Produção)**
```yaml
Vantagens:
   Baixa latência para usuários brasileiros (<50ms)
   Compliance LGPD completo (residência de dados)
   Ecossistema completo de serviços
   Alta disponibilidade (99.99% SLA)
   Escalabilidade automática

Desvantagens:
   Custo mais alto comparado a outras regiões
   Complexidade de configuração inicial

Configuração Sugerida:
  - EC2: t3.medium (2 vCPU, 4GB RAM) para MVP
  - RDS: PostgreSQL 15 (db.t3.micro para início)
  - S3: Armazenamento com lifecycle policies
  - CloudFront: CDN com edge locations brasileiros
  - ElastiCache: Redis para cache de alta performance
  - Route 53: DNS com health checks

Custo Estimado MVP: ~R$ 800-1.200/mês
```

#### **Opção 2: DigitalOcean + CDN Brasileiro (MVP Econômico)**
```yaml
Vantagens:
   Custo-benefício excelente para MVP
   Simplicidade de deployment e gestão
   Comunidade brasileira ativa
   Interface amigável para desenvolvedores

Desvantagens:
   Menos serviços gerenciados
   Escalabilidade manual
   Sem data centers no Brasil

Configuração Sugerida:
  - Droplet: Premium 4GB RAM, 2 vCPU, 80GB SSD
  - Managed PostgreSQL Database
  - Spaces Object Storage (S3-compatible)
  - CDN próprio + KeyCDN para Brasil

Custo Estimado MVP: ~R$ 400-600/mês
```

#### **Opção 3: Google Cloud Platform São Paulo**
```yaml
Vantagens:
   Performance excepcional
   Serviços de AI/ML para futuras features
   Preços competitivos
   Compliance LGPD

Desvantagens:
   Ecossistema menor que AWS
   Menos material em português

Configuração Sugerida:
  - Compute Engine: e2-standard-2
  - Cloud SQL: PostgreSQL
  - Cloud Storage + Cloud CDN
  - Cloud Redis

Custo Estimado MVP: ~R$ 600-900/mês
```

### Stack de Produção Recomendada

```yaml
Infraestrutura Core:
  Hosting: AWS São Paulo (sa-east-1)
  Compute: EC2 Auto Scaling Group
  Database: RDS PostgreSQL 15 Multi-AZ
  Cache: ElastiCache Redis Cluster
  Storage: S3 + CloudFront CDN
  DNS: Route 53 com health checks
  Load Balancer: Application Load Balancer
  SSL: AWS Certificate Manager (free)

Aplicação:
  Frontend: Next.js 14 deployed on Vercel
  Backend: Node.js + Fastify + PM2
  Container: Docker + ECS Fargate
  CI/CD: GitHub Actions
  Monitoring: DataDog ou CloudWatch
  Error Tracking: Sentry
  Logging: CloudWatch Logs + ELK Stack

Desenvolvimento:
  Local: Docker Compose
  Database: PostgreSQL + Redis containers
  Storage: MinIO (S3-compatible local)
  Proxy: Nginx ou Traefik
  Queue: BullMQ com Redis
```

### Pipeline CI/CD Completo

```yaml
# .github/workflows/deploy-production.yml
name: Deploy Production
on:
  push:
    branches: [main]
  release:
    types: [published]

jobs:
  test:
    name: Run Tests
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
      redis:
        image: redis:7
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'
      
      - name: Install dependencies
        run: npm ci
      
      - name: Run database migrations
        run: npm run db:migrate
        env:
          DATABASE_URL: postgresql://postgres:test@localhost:5432/test
      
      - name: Run unit tests
        run: npm run test:unit
      
      - name: Run integration tests
        run: npm run test:integration
      
      - name: Run E2E tests
        run: npm run test:e2e
        env:
          DATABASE_URL: postgresql://postgres:test@localhost:5432/test
          REDIS_URL: redis://localhost:6379

  build:
    name: Build and Push Docker Image
    needs: test
    runs-on: ubuntu-latest
    outputs:
      image: ${{ steps.build.outputs.image }}
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: sa-east-1
      
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1
      
      - name: Build and push Docker image
        id: build
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: rental-website
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
          echo "image=$ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG" >> $GITHUB_OUTPUT

  deploy:
    name: Deploy to Production
    needs: [test, build]
    runs-on: ubuntu-latest
    environment: production
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: sa-east-1
      
      - name: Update ECS service
        run: |
          aws ecs update-service \
            --cluster rental-website-prod \
            --service rental-website-api \
            --force-new-deployment \
            --task-definition rental-website-api:${{ github.run_number }}
      
      - name: Wait for deployment
        run: |
          aws ecs wait services-stable \
            --cluster rental-website-prod \
            --services rental-website-api
      
      - name: Run health checks
        run: |
          curl -f https://api.imoveis.example.com/health || exit 1
      
      - name: Run database migrations
        run: |
          aws ecs run-task \
            --cluster rental-website-prod \
            --task-definition rental-website-migration \
            --launch-type FARGATE \
            --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"

  notify:
    name: Notify Deployment
    needs: deploy
    runs-on: ubuntu-latest
    if: always()
    
    steps:
      - name: Notify success
        if: success()
        run: |
          curl -X POST https://hooks.slack.com/services/xxx \
            -H 'Content-type: application/json' \
            --data '{"text":" Deploy production successful!"}'
      
      - name: Notify failure
        if: failure()
        run: |
          curl -X POST https://hooks.slack.com/services/xxx \
            -H 'Content-type: application/json' \
            --data '{"text":" Deploy production failed!"}'
```

### Configuração de Ambientes

```typescript
interface EnvironmentConfig {
  // Configuração base
  NODE_ENV: 'development' | 'staging' | 'production';
  PORT: number;
  API_URL: string;
  FRONTEND_URL: string;

  // Database
  DATABASE_URL: string;
  DATABASE_MAX_CONNECTIONS: number;
  DATABASE_SSL: boolean;

  // Redis
  REDIS_URL: string;
  REDIS_MAX_RETRIES: number;

  // Storage
  STORAGE_PROVIDER: 'local' | 's3' | 'minio';
  AWS_REGION: string;
  AWS_BUCKET: string;
  AWS_ACCESS_KEY_ID: string;
  AWS_SECRET_ACCESS_KEY: string;
  CDN_BASE_URL: string;

  // APIs Externas
  VIACEP_API_URL: string;
  CPF_VALIDATION_API_URL?: string;
  EMAIL_SMTP_HOST: string;
  EMAIL_SMTP_PORT: number;
  EMAIL_SMTP_USER: string;
  EMAIL_SMTP_PASS: string;

  // Segurança
  JWT_SECRET: string;
  JWT_EXPIRES_IN: string;
  BCRYPT_ROUNDS: number;
  RATE_LIMIT_WINDOW_MS: number;
  RATE_LIMIT_MAX_REQUESTS: number;

  // Features
  ENABLE_DIGITAL_SIGNATURE: boolean;
  ENABLE_PROPERTY_RECOMMENDATIONS: boolean;
  ENABLE_ANALYTICS_TRACKING: boolean;
  ENABLE_BACKGROUND_JOBS: boolean;

  // Monitoring
  SENTRY_DSN: string;
  DATADOG_API_KEY: string;
  LOG_LEVEL: 'error' | 'warn' | 'info' | 'debug';
}

// Configurações por ambiente
const environmentConfigs = {
  development: {
    NODE_ENV: 'development',
    PORT: 3001,
    API_URL: 'http://localhost:3001',
    FRONTEND_URL: 'http://localhost:3000',
    DATABASE_URL: 'postgresql://user:pass@localhost:5432/rental_dev',
    REDIS_URL: 'redis://localhost:6379',
    STORAGE_PROVIDER: 'local',
    LOG_LEVEL: 'debug',
    ENABLE_DIGITAL_SIGNATURE: false,
    ENABLE_PROPERTY_RECOMMENDATIONS: false,
    ENABLE_ANALYTICS_TRACKING: false
  },
  
  staging: {
    NODE_ENV: 'staging',
    PORT: 3001,
    API_URL: 'https://staging-api.imoveis.example.com',
    FRONTEND_URL: 'https://staging.imoveis.example.com',
    DATABASE_URL: process.env.DATABASE_URL,
    REDIS_URL: process.env.REDIS_URL,
    STORAGE_PROVIDER: 's3',
    LOG_LEVEL: 'info',
    ENABLE_DIGITAL_SIGNATURE: true,
    ENABLE_PROPERTY_RECOMMENDATIONS: true,
    ENABLE_ANALYTICS_TRACKING: false
  },
  
  production: {
    NODE_ENV: 'production',
    PORT: 3001,
    API_URL: 'https://api.imoveis.example.com',
    FRONTEND_URL: 'https://imoveis.example.com',
    DATABASE_URL: process.env.DATABASE_URL,
    REDIS_URL: process.env.REDIS_URL,
    STORAGE_PROVIDER: 's3',
    LOG_LEVEL: 'warn',
    ENABLE_DIGITAL_SIGNATURE: true,
    ENABLE_PROPERTY_RECOMMENDATIONS: true,
    ENABLE_ANALYTICS_TRACKING: true
  }
};
```

---

##  Estratégia de Escalabilidade

### Targets de Performance
```typescript
interface PerformanceTargets {
  mvp: {
    properties: '100-500';
    monthlyUsers: '1K+';
    responseTime: '<500ms';
    concurrentUsers: '100';
    database: 'Single instance';
    storage: '10GB';
    bandwidth: '1TB/month';
  };
  
  growth: {
    properties: '5K+';
    monthlyUsers: '50K+';
    responseTime: '<300ms';
    concurrentUsers: '1K+';
    database: 'Read replicas + connection pooling';
    storage: '100GB+';
    bandwidth: '10TB/month';
  };
  
  scale: {
    properties: '50K+';
    monthlyUsers: '500K+';
    responseTime: '<200ms';
    concurrentUsers: '10K+';
    database: 'Sharded + read replicas';
    storage: '1TB+';
    bandwidth: '100TB/month';
  };
}
```

### Milestones de Escalabilidade
```
Fase 1 - MVP (0-500 propriedades):
├─ Arquitetura monolítica
├─ Servidor único
├─ Database PostgreSQL single instance
├─ Storage local/S3
└─ Cache Redis básico

Fase 2 - Growth (500-5K propriedades):
├─ Otimização database (índices, queries)
├─ CDN implementado
├─ Cache distribuído
├─ Background jobs
└─ Monitoring completo

Fase 3 - Scale (5K+ propriedades):
├─ Microserviços selecionados
├─ Load balancing
├─ Auto-scaling
├─ Database read replicas
└─ Multi-region (futuro)

Fase 4 - Enterprise (10K+ propriedades):
├─ Microserviços completos
├─ Event streaming
├─ Advanced analytics
├─ Machine learning
└─ Multi-tenant architecture
```

### Estratégia de Monitoramento

```typescript
interface MonitoringMetrics {
  // Métricas de aplicação
  application: {
    responseTime: {
      target: 'p95 < 500ms';
      alert: 'p95 > 1s';
    };
    errorRate: {
      target: '< 1%';
      alert: '> 5%';
    };
    uptime: {
      target: '99.9%';
      alert: 'downtime > 5min';
    };
    throughput: {
      target: '> 100 req/s';
      alert: 'sudden 50% drop';
    };
  };

  // Métricas de negócio
  business: {
    contractGenerationTime: {
      target: 'avg < 30s';
      alert: 'avg > 60s';
    };
    propertyViewConversion: {
      target: '> 5%';
      alert: '< 3%';
    };
    searchPerformance: {
      target: 'results < 200ms';
      alert: 'results > 500ms';
    };
    fileUploadSuccess: {
      target: '> 95%';
      alert: '< 90%';
    };
  };

  // Métricas de infraestrutura
  infrastructure: {
    cpuUsage: {
      target: '< 70%';
      alert: '> 85%';
    };
    memoryUsage: {
      target: '< 80%';
      alert: '> 90%';
    };
    diskSpace: {
      target: '< 85%';
      alert: '> 95%';
    };
    databaseConnections: {
      target: '< 80% pool';
      alert: '> 95% pool';
    };
  };
}

// Dashboard configuration
const monitoringDashboards = {
  executive: {
    metrics: [
      'monthly_active_users',
      'contracts_generated_monthly',
      'property_views',
      'conversion_rate',
      'revenue_metrics'
    ],
    updateFrequency: '1 hour'
  },
  
  technical: {
    metrics: [
      'response_times',
      'error_rates',
      'database_performance',
      'cache_hit_rates',
      'storage_usage'
    ],
    updateFrequency: '1 minute'
  },
  
  business: {
    metrics: [
      'property_listing_trends',
      'search_patterns',
      'contract_completion_funnel',
      'user_behavior_flows'
    ],
    updateFrequency: '15 minutes'
  }
};
```

---

##  Roadmap de Implementação

### Fase 1: MVP Foundation (Semanas 1-8)
```
Semana 1-2: Setup & Database
├─ Configuração do ambiente de desenvolvimento
├─ Setup Docker Compose local
├─ Criação do schema PostgreSQL completo
├─ Configuração Redis para cache
└─ Setup inicial Next.js + Fastify

Semana 3-4: Core Properties System
├─ CRUD completo de propriedades
├─ Upload de fotos/vídeos
├─ Sistema de busca com filtros
├─ Listagem pública responsiva
└─ Detalhes de propriedade com galeria

Semana 5-6: Contract Generation (Feature Principal)
├─ Integração com sistema existente
├─ Formulário de dados do locatário
├─ Geração PDF com template
├─ Preview e download do contrato
└─ Upload de contrato assinado

Semana 7-8: Admin Panel & Deploy
├─ Sistema de autenticação
├─ Painel administrativo básico
├─ Gestão de propriedades/proprietários
├─ Deploy em ambiente de staging
└─ Testes completos e ajustes
```

### Fase 2: Enhancement & Optimization (Semanas 9-16)
```
Semana 9-10: User Management & Security
├─ Sistema completo de usuários/roles
├─ Controle de permissões granular
├─ Implementação LGPD básica
├─ Auditoria e logs de sistema
└─ Hardening de segurança

Semana 11-12: Advanced Search & UX
├─ Busca por texto completo (PostgreSQL FTS)
├─ Filtros avançados (mapa, proximidade)
├─ Recomendações de propriedades
├─ Favoritos e comparação
└─ Interface mobile otimizada

Semana 13-14: File Processing & Performance
├─ Processamento assíncrono de imagens
├─ Geração automática de thumbnails
├─ Otimização de performance (cache)
├─ CDN para arquivos estáticos
└─ Compressão e otimização de assets

Semana 15-16: Integration & Automation
├─ Integração APIs brasileiras (CEP, CPF)
├─ Sistema de notificações (email)
├─ Background jobs para tarefas pesadas
├─ Backup automatizado
└─ Monitoring e alertas básicos
```

### Fase 3: Scale & Advanced Features (Semanas 17-24)
```
Semana 17-18: API Optimization & Documentation
├─ Otimização de queries PostgreSQL
├─ Cache distribuído com Redis Cluster
├─ Documentação completa da API
├─ Rate limiting avançado
└─ Health checks e métricas

Semana 19-20: Mobile & PWA
├─ Progressive Web App (PWA)
├─ Capacidades offline básicas
├─ Push notifications
├─ Interface touch otimizada
└─ App shell architecture

Semana 21-22: Analytics & Business Intelligence
├─ Dashboard de métricas de negócio
├─ Relatórios de performance
├─ Analytics de usuário
├─ Funnel de conversão
└─ KPIs automatizados

Semana 23-24: Microservices Preparation
├─ Refatoração para arquitetura modular
├─ Separação de responsabilidades
├─ Event-driven communication
├─ Service discovery preparation
└─ Deployment containerizado
```

---

##  KPIs e Métricas de Sucesso

### KPIs Técnicos
```typescript
interface TechnicalKPIs {
  performance: {
    contractGeneration: {
      metric: 'Tempo médio de geração de contrato';
      target: '< 30 segundos';
      measurement: 'p95';
    };
    searchPerformance: {
      metric: 'Tempo de resposta da busca';
      target: '< 200ms';
      measurement: 'p95';
    };
    fileUpload: {
      metric: 'Tempo de upload com feedback';
      target: 'Progress para arquivos > 2MB';
      measurement: 'User experience';
    };
    mobileExperience: {
      metric: 'Lighthouse performance score';
      target: '> 90';
      measurement: 'Mobile performance';
    };
    seoPerformance: {
      metric: 'Core Web Vitals';
      target: 'Todos em verde';
      measurement: 'Google PageSpeed';
    };
  };
  
  reliability: {
    uptime: {
      metric: 'Disponibilidade do sistema';
      target: '99.9%';
      measurement: 'Monthly';
    };
    errorRate: {
      metric: 'Taxa de erro das APIs';
      target: '< 1%';
      measurement: 'Daily';
    };
    dataIntegrity: {
      metric: 'Integridade dos contratos gerados';
      target: '100%';
      measurement: 'Validation checks';
    };
  };
}
```

### KPIs de Negócio
```typescript
interface BusinessKPIs {
  conversion: {
    propertyToContract: {
      metric: 'Visualização → Geração de contrato';
      target: '> 5%';
      measurement: 'Monthly conversion rate';
    };
    contractCompletion: {
      metric: 'Taxa de conclusão do formulário';
      target: '> 85%';
      measurement: 'Form completion rate';
    };
    returnUsers: {
      metric: 'Usuários que retornam';
      target: '> 30%';
      measurement: 'Monthly retention';
    };
  };
  
  efficiency: {
    propertyManagement: {
      metric: 'Tempo para adicionar nova propriedade';
      target: '< 5 minutos';
      measurement: 'Admin workflow';
    };
    contractManagement: {
      metric: 'Redução no tempo de contrato';
      target: '90% vs processo manual';
      measurement: 'Time saved';
    };
    searchEfficiency: {
      metric: 'Usuário encontra imóvel desejado';
      target: '< 3 buscas';
      measurement: 'Search success rate';
    };
  };
  
  quality: {
    userSatisfaction: {
      metric: 'Satisfação do usuário';
      target: '> 4.5/5';
      measurement: 'User feedback';
    };
    dataAccuracy: {
      metric: 'Precisão das informações';
      target: '> 95%';
      measurement: 'Data validation';
    };
    contractAccuracy: {
      metric: 'Contratos sem erro';
      target: '> 98%';
      measurement: 'Legal validation';
    };
  };
}
```

---

** Documento gerado em**: 2025-09-04  
**👤 Arquiteto**: Claude Code System Architect  
** Status**: Especificação Arquitetural Completa  
**📋 Próximo passo**: Iniciar implementação Fase 1 (MVP Foundation)  

---

##  Histórico de Versões

| Versão | Data | Alterações |
|--------|------|------------|
| 1.0 | 2025-09-04 | Arquitetura técnica completa - Frontend Next.js, Backend Fastify, PostgreSQL, AWS Infrastructure, Brazilian market integrations |

---

Esta arquitetura técnica fornece uma base sólida e escalável para a plataforma de aluguel de apartamentos, integrando perfeitamente com o sistema de contratos já especificado e endereçando todos os requisitos do mercado brasileiro. O design modular permite implementação incremental e crescimento sustentável conforme a plataforma evolui.
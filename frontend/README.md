# Frontend - Portal de Imóveis

React frontend para o sistema de locação de imóveis.

## Stack Tecnológica

- **React 18** - Biblioteca principal
- **TypeScript** - Tipagem estática
- **React Router DOM v6** - Roteamento
- **Axios** - Cliente HTTP
- **CSS Modules** - Estilos componentizados
- **Create React App** - Build e desenvolvimento

## Instalação

### Pré-requisitos
- Node.js 18+
- npm ou yarn

### Configuração

1. **Instalar dependências:**
```bash
npm install --legacy-peer-deps
```

2. **Configurar variáveis de ambiente:**
```bash
cp .env.example .env
```

3. **Editar .env com suas configurações:**
```
REACT_APP_API_URL=http://localhost:8000
REACT_APP_SITE_NAME=Portal de Imóveis
REACT_APP_SITE_DESCRIPTION=Encontre o apartamento perfeito para alugar
REACT_APP_CONTACT_EMAIL=contato@imoveis.com
REACT_APP_CONTACT_PHONE=(48) 3333-4444
```

## Scripts Disponíveis

### Desenvolvimento
```bash
npm start        # Servidor de desenvolvimento (http://localhost:3000)
npm test         # Executar testes
```

### Produção
```bash
npm run build         # Build de produção
npm run deploy        # Build + Deploy FTP
```

### Qualidade de Código
```bash
npm run lint          # ESLint
npm run lint:fix      # ESLint com correções
npm run format        # Prettier
```

### Análise
```bash
npm run build:analyze # Análise do bundle
```

## Estrutura do Projeto

```
src/
├── components/          # Componentes React
│   ├── layout/         # Header, Footer, etc.
│   ├── ui/             # Componentes de UI
│   └── upload/         # Componentes de upload
├── pages/              # Páginas da aplicação
├── services/           # Serviços (API, etc.)
├── hooks/              # Custom hooks
├── styles/             # Estilos globais
├── types/              # Definições TypeScript
├── utils/              # Utilitários
├── App.tsx             # Componente principal
├── routes.tsx          # Configuração de rotas
└── index.tsx           # Entry point
```

## Estilos e Design

### Variáveis CSS
O projeto utiliza CSS custom properties para consistência visual:

```css
:root {
  --primary-color: #2563eb;
  --text-primary: #1e293b;
  --spacing-md: 1rem;
  /* ... */
}
```

### Responsividade
- Mobile-first approach
- Breakpoints: 768px (tablet/desktop)
- Grid e Flexbox para layouts

## Configuração de Deploy

### FTP Deploy
Para hospedar em provedores tradicionais brasileiros:

1. **Configurar .env com credenciais FTP:**
```
FTP_HOST=ftp.seusite.com.br
FTP_USER=usuario_ftp
FTP_PASSWORD=senha_ftp
FTP_REMOTE_PATH=/public_html/
```

2. **Executar deploy:**
```bash
npm run deploy
```

### Build Manual
Se preferir upload manual:
```bash
npm run build
# Fazer upload da pasta 'build/' para o servidor
```

## Testes

### Executar Testes
```bash
npm test                 # Modo watch
npm test -- --coverage  # Com cobertura
```

### Estrutura de Testes
- Testes unitários para componentes
- Testes de integração para hooks
- Coverage mínimo: 80%

## API Integration

### Configuração
```typescript
// src/services/api.ts
const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 30000,
});
```

### Interceptors
- Autenticação automática via token
- Tratamento de erros 401
- Headers padrão

## Troubleshooting

### Problemas Comuns

1. **Erro de dependências ajv/dist/compile/codegen:**
```bash
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
```

2. **TypeScript erros de módulo não encontrado:**
   - Verificar se todas as dependências estão instaladas
   - Verificar tsconfig.json paths

3. **Build falha:**
   - Verificar versões Node.js (usar 16+ ou 18+)
   - Limpar cache: `npm start -- --reset-cache`

### Versões Testadas
- Node.js: 18.x
- npm: 8.x+
- React: 18.2.x

## Próximos Passos

### TASK-021: Components Library
- [ ] Button, Input, Card components
- [ ] Form components
- [ ] Layout components

### TASK-022: State Management
- [ ] Zustand store setup
- [ ] Auth state
- [ ] Properties state

### TASK-023: Pages Implementation
- [ ] Home page with search
- [ ] Properties listing
- [ ] Property details
- [ ] Contract forms

## Padrões de Desenvolvimento

### Naming Conventions
- **Componentes**: PascalCase (`PropertyCard`)
- **Arquivos**: PascalCase para componentes, camelCase para outros
- **CSS Classes**: kebab-case (`property-card`)

### Code Style
- ESLint + Prettier configurados
- 2 espaços de indentação
- Single quotes para strings
- Semicolons obrigatórios

### Imports
```typescript
// Externos primeiro
import React from 'react';
import axios from 'axios';

// Internos depois
import { Button } from '@/components/ui/Button';
import { api } from '@/services/api';
```

## Suporte

Em caso de problemas:

1. Verificar logs no console do navegador
2. Verificar Network tab para requisições da API
3. Verificar se backend está rodando na porta 8000
4. Consultar documentação no projeto backend
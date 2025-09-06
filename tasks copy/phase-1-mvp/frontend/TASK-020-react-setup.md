# TASK-020: React Frontend Setup

**Fase**: Phase 1 MVP  
**Módulo**: Frontend  
**Prioridade**: P0 (Critical)  
**Estimativa**: 5h  
**Status**: TODO  

---

## 📋 Descrição

Configurar ambiente de desenvolvimento React com Create React App, TypeScript, e estrutura de projeto otimizada para hosting tradicional brasileiro. Incluir configuração de build para deploy via FTP.

##  Critérios de Aceite

- [ ] Create React App configurado com TypeScript
- [ ] Estrutura de diretórios organizada por funcionalidade
- [ ] Configuração de build otimizada para hosting tradicional
- [ ] Setup de rotas com React Router DOM v6
- [ ] Configuração de variáveis de ambiente
- [ ] Scripts de deploy FTP configurados
- [ ] CSS modules e/ou styled-components configurados
- [ ] ESLint e Prettier configurados
- [ ] Favicon e meta tags básicos configurados
- [ ] Build de produção testado e funcionando

## 📦 Dependências

- **TASK-001**: Backend Environment Setup (para integração API)

##  Recursos Necessários

- **Arquitetura Frontend**: [ARQUITETURA_REDESENHO_BRASILEIRO.md](../../ARQUITETURA_REDESENHO_BRASILEIRO.md) - Seção "Arquitetura Frontend"
- **Node.js 18+**: Para compatibilidade e performance
- **NPM/Yarn**: Gerenciador de pacotes

##  Arquivos a Criar

```
rental-website-frontend/
├── public/
│   ├── index.html
│   ├── favicon.ico
│   ├── robots.txt
│   └── manifest.json
├── src/
│   ├── components/
│   ├── pages/
│   ├── services/
│   ├── hooks/
│   ├── utils/
│   ├── styles/
│   ├── App.tsx
│   ├── index.tsx
│   └── routes.tsx
├── scripts/
│   └── deploy-ftp.js
├── package.json
├── tsconfig.json
├── .env.example
└── README.md
```

## 🛠️ Implementação

### Step 1: Create React App Setup
```bash
# Criar projeto React com TypeScript
npx create-react-app rental-website-frontend --template typescript
cd rental-website-frontend

# Instalar dependências adicionais
npm install react-router-dom@6 axios zustand
npm install -D @types/node basic-ftp dotenv eslint-config-prettier prettier
```

### Step 2: Package.json Configuration
```json
{
  "name": "rental-website-frontend",
  "version": "1.0.0",
  "private": true,
  "homepage": ".",
  "dependencies": {
    "@types/node": "^20.0.0",
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.8.0",
    "react-scripts": "5.0.1",
    "axios": "^1.6.0",
    "zustand": "^4.4.0",
    "typescript": "^5.0.0"
  },
  "devDependencies": {
    "basic-ftp": "^5.0.3",
    "dotenv": "^16.3.0",
    "eslint-config-prettier": "^9.0.0",
    "prettier": "^3.0.0"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build && npm run build:sitemap",
    "build:sitemap": "node scripts/generate-sitemap.js",
    "build:analyze": "npm run build && npx bundle-analyzer build/static/js/*.js",
    "deploy": "npm run build && node scripts/deploy-ftp.js",
    "test": "react-scripts test",
    "eject": "react-scripts eject",
    "lint": "eslint src --ext .ts,.tsx",
    "lint:fix": "eslint src --ext .ts,.tsx --fix",
    "format": "prettier --write src/**/*.{ts,tsx,css,md}"
  },
  "eslintConfig": {
    "extends": [
      "react-app",
      "react-app/jest",
      "prettier"
    ]
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  }
}
```

### Step 3: TypeScript Configuration
```json
// tsconfig.json
{
  "compilerOptions": {
    "target": "es5",
    "lib": [
      "dom",
      "dom.iterable",
      "es6"
    ],
    "allowJs": true,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "allowSyntheticDefaultImports": true,
    "strict": true,
    "forceConsistentCasingInFileNames": true,
    "noFallthroughCasesInSwitch": true,
    "module": "esnext",
    "moduleResolution": "node",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "baseUrl": "src",
    "paths": {
      "@/*": ["*"],
      "@/components/*": ["components/*"],
      "@/pages/*": ["pages/*"],
      "@/services/*": ["services/*"],
      "@/utils/*": ["utils/*"],
      "@/hooks/*": ["hooks/*"],
      "@/styles/*": ["styles/*"]
    }
  },
  "include": [
    "src"
  ]
}
```

### Step 4: Environment Variables
```bash
# .env.example
REACT_APP_API_URL=http://localhost:8000
REACT_APP_SITE_NAME=Portal de Imóveis
REACT_APP_SITE_DESCRIPTION=Encontre o apartamento perfeito para alugar
REACT_APP_CONTACT_EMAIL=contato@imoveis.com
REACT_APP_CONTACT_PHONE=(48) 3333-4444

# Deploy FTP (apenas em produção)
FTP_HOST=ftp.seusite.com.br
FTP_USER=usuario_ftp
FTP_PASSWORD=senha_ftp
FTP_REMOTE_PATH=/public_html/
```

### Step 5: App Structure & Routing
```tsx
// src/App.tsx
import React from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AppRoutes } from './routes';
import { Header } from './components/layout/Header';
import { Footer } from './components/layout/Footer';
import './styles/globals.css';

function App() {
  return (
    <BrowserRouter>
      <div className="App">
        <Header />
        <main className="main-content">
          <AppRoutes />
        </main>
        <Footer />
      </div>
    </BrowserRouter>
  );
}

export default App;
```

```tsx
// src/routes.tsx
import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { LoadingSpinner } from './components/ui/LoadingSpinner';

// Lazy loading para otimização
const Home = lazy(() => import('./pages/Home'));
const Properties = lazy(() => import('./pages/Properties'));
const PropertyDetail = lazy(() => import('./pages/PropertyDetail'));
const Contract = lazy(() => import('./pages/Contract'));
const NotFound = lazy(() => import('./pages/NotFound'));

export function AppRoutes() {
  return (
    <Suspense fallback={<LoadingSpinner />}>
      <Routes>
        {/* Rotas públicas */}
        <Route path="/" element={<Home />} />
        <Route path="/imoveis" element={<Properties />} />
        <Route path="/imovel/:id" element={<PropertyDetail />} />
        <Route path="/imovel/:id/contrato" element={<Contract />} />
        
        {/* 404 */}
        <Route path="/404" element={<NotFound />} />
        <Route path="*" element={<Navigate to="/404" replace />} />
      </Routes>
    </Suspense>
  );
}
```

### Step 6: API Service Configuration
```tsx
// src/services/api.ts
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use((config) => {
  // Add authentication token if exists
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor para tratamento de erros
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

### Step 7: Global Styles
```css
/* src/styles/globals.css */
:root {
  /* Cores principais */
  --primary-color: #2563eb;
  --primary-hover: #1d4ed8;
  --secondary-color: #64748b;
  --background-color: #ffffff;
  --surface-color: #f8fafc;
  --text-primary: #1e293b;
  --text-secondary: #64748b;
  --border-color: #e2e8f0;
  --error-color: #dc2626;
  --success-color: #16a34a;
  --warning-color: #d97706;

  /* Espaçamentos */
  --spacing-xs: 0.25rem;
  --spacing-sm: 0.5rem;
  --spacing-md: 1rem;
  --spacing-lg: 1.5rem;
  --spacing-xl: 2rem;
  --spacing-2xl: 3rem;

  /* Tipografia */
  --font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
  --font-size-sm: 0.875rem;
  --font-size-base: 1rem;
  --font-size-lg: 1.125rem;
  --font-size-xl: 1.25rem;
  --font-size-2xl: 1.5rem;
  --font-size-3xl: 2rem;

  /* Bordas e sombras */
  --border-radius: 0.5rem;
  --box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06);
  --box-shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-family);
  font-size: var(--font-size-base);
  line-height: 1.6;
  color: var(--text-primary);
  background-color: var(--background-color);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.App {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  padding: var(--spacing-lg);
}

/* Utilitários responsivos */
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--spacing-md);
}

.text-center { text-align: center; }
.text-left { text-align: left; }
.text-right { text-align: right; }

.mb-sm { margin-bottom: var(--spacing-sm); }
.mb-md { margin-bottom: var(--spacing-md); }
.mb-lg { margin-bottom: var(--spacing-lg); }

/* Media queries para responsividade */
@media (max-width: 768px) {
  .main-content {
    padding: var(--spacing-md);
  }
  
  .container {
    padding: 0 var(--spacing-sm);
  }
}
```

### Step 8: Deploy Script
```javascript
// scripts/deploy-ftp.js
const FTP = require('basic-ftp');
const path = require('path');
require('dotenv').config();

async function deployToFTP() {
  const client = new FTP.Client();
  client.ftp.verbose = true;
  
  try {
    console.log(' Conectando ao servidor FTP...');
    await client.access({
      host: process.env.FTP_HOST,
      user: process.env.FTP_USER,
      password: process.env.FTP_PASSWORD,
      secure: false
    });

    console.log(' Navegando para diretório remoto...');
    await client.ensureDir(process.env.FTP_REMOTE_PATH || '/public_html/');

    console.log(' Removendo arquivos antigos...');
    try {
      await client.clearWorkingDir();
    } catch (error) {
      console.log(' Não foi possível limpar diretório (talvez esteja vazio)');
    }

    console.log(' Fazendo upload dos arquivos...');
    await client.uploadFromDir(path.join(__dirname, '../build'));

    console.log(' Deploy concluído com sucesso!');
    console.log(` Site disponível em: https://${process.env.FTP_HOST}`);
  } catch (error) {
    console.error(' Erro no deploy:', error);
    process.exit(1);
  } finally {
    client.close();
  }
}

deployToFTP();
```

##  Validação

### Tests Básicos
```tsx
// src/App.test.tsx
import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('renders without crashing', () => {
  render(<App />);
  // App deve renderizar sem erros
});

test('renders header and footer', () => {
  render(<App />);
  // Verificar se header e footer estão presentes
  // (será implementado quando os componentes existirem)
});
```

### Comandos de Verificação
```bash
# Instalar dependências
npm install

# Iniciar desenvolvimento  
npm start
# Deve abrir http://localhost:3000

# Build de produção
npm run build
# Deve gerar pasta build/

# Verificar build
npx serve -s build -l 3000

# Lint e format
npm run lint
npm run format

# Tests
npm test
```

##  Próximas Tasks

- **TASK-021**: React Components Library
- **TASK-022**: State Management Setup  
- **TASK-023**: Pages Implementation

##  Notas de Implementação

- Build otimizado para hosting tradicional (sem SSR)
- Path absolutos configurados para imports limpos  
- Scripts de deploy FTP para facilitar publicação
- CSS custom properties para consistência visual
- Lazy loading para otimização de performance
- TypeScript para type safety e melhor DX
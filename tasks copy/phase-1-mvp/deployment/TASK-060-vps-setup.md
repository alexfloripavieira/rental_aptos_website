# TASK-060: VPS Setup - Locaweb Configuration

**Fase**: Phase 1 MVP  
**Módulo**: Deployment  
**Prioridade**: P0 (Critical)  
**Estimativa**: 6h  
**Status**: TODO  

---

## 📋 Descrição

Configurar VPS no provedor brasileiro Locaweb com todas as dependências necessárias para deploy da aplicação React + FastAPI + PostgreSQL, incluindo Nginx, SSL, e scripts de deploy automatizado.

##  Critérios de Aceite

- [ ] VPS Locaweb contratado e acessível via SSH
- [ ] Ubuntu 22.04 LTS instalado e atualizado
- [ ] Usuário não-root criado com sudo privileges
- [ ] Firewall (ufw) configurado com regras adequadas
- [ ] Python 3.11+ instalado com pip e venv
- [ ] Node.js 18+ instalado com npm
- [ ] PostgreSQL 15 configurado em produção
- [ ] Nginx instalado e configurado
- [ ] SSL certificate (Let's Encrypt) configurado
- [ ] Scripts de deploy automatizado funcionando
- [ ] Systemd services configurados para auto-start
- [ ] Logs centralizados e monitoramento básico

## 📦 Dependências

- **TASK-040**: PostgreSQL Setup (para configurações de produção)

##  Recursos Necessários

- **VPS Locaweb**: Cloud Server SSD M (2 vCPUs, 4GB RAM, 80GB SSD)
- **Domain Name**: Para configuração SSL
- **SSH Key**: Para acesso seguro ao servidor

##  Arquivos a Criar

```
deployment/
├── server-setup/
│   ├── initial-server-setup.sh    # Setup inicial do servidor
│   ├── install-dependencies.sh    # Instalar dependências
│   ├── configure-firewall.sh      # Configuração firewall
│   └── create-app-user.sh         # Usuário da aplicação
├── nginx/
│   ├── rental-website.conf        # Config Nginx site
│   ├── ssl-setup.sh              # Configurar SSL
│   └── nginx-optimization.conf    # Otimizações Nginx
├── systemd/
│   ├── rental-website.service     # Service FastAPI
│   └── install-services.sh       # Instalar services
├── scripts/
│   ├── deploy.sh                 # Script deploy completo
│   ├── restart-services.sh       # Restart aplicação
│   └── server-health-check.sh    # Health check servidor
└── monitoring/
    ├── setup-logging.sh          # Configurar logs
    └── logrotate.conf            # Rotação logs
```

## 🛠️ Implementação

### Step 1: Initial Server Setup
```bash
#!/bin/bash
# deployment/server-setup/initial-server-setup.sh

set -e

echo " Configuração inicial do servidor VPS Locaweb..."

# Atualizar sistema
echo "📦 Atualizando sistema..."
sudo apt update && sudo apt upgrade -y

# Instalar pacotes essenciais
echo " Instalando pacotes essenciais..."
sudo apt install -y \
    curl \
    wget \
    git \
    unzip \
    software-properties-common \
    apt-transport-https \
    ca-certificates \
    gnupg \
    lsb-release \
    htop \
    nano \
    vim \
    fail2ban

# Configurar timezone para Brasil
echo "🕐 Configurando timezone..."
sudo timedatectl set-timezone America/Sao_Paulo

# Configurar locale pt_BR
echo " Configurando locale pt_BR..."
sudo locale-gen pt_BR.UTF-8
sudo update-locale LANG=pt_BR.UTF-8

# Configurar fail2ban básico
echo " Configurando fail2ban..."
sudo systemctl enable fail2ban
sudo systemctl start fail2ban

echo " Configuração inicial concluída!"
```

### Step 2: Dependencies Installation
```bash
#!/bin/bash
# deployment/server-setup/install-dependencies.sh

set -e

echo "📦 Instalando dependências da aplicação..."

# Python 3.11
echo "🐍 Instalando Python 3.11..."
sudo add-apt-repository ppa:deadsnakes/ppa -y
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip
sudo apt install -y python3.11-distutils

# Criar symlink para python3.11
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1

# Node.js 18 LTS
echo "📦 Instalando Node.js 18..."
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# PostgreSQL 15
echo "🗄️ Instalando PostgreSQL 15..."
wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | sudo apt-key add -
echo "deb http://apt.postgresql.org/pub/repos/apt/ $(lsb_release -cs)-pgdg main" | sudo tee /etc/apt/sources.list.d/pgdg.list
sudo apt update
sudo apt install -y postgresql-15 postgresql-contrib-15 postgresql-client-15

# Nginx
echo " Instalando Nginx..."
sudo apt install -y nginx

# Certbot para SSL
echo "🔒 Instalando Certbot..."
sudo apt install -y certbot python3-certbot-nginx

# Verificar instalações
echo " Verificando instalações..."
python3 --version
node --version
npm --version
psql --version
nginx -version
certbot --version

echo " Todas as dependências instaladas com sucesso!"
```

### Step 3: Application User Setup
```bash
#!/bin/bash
# deployment/server-setup/create-app-user.sh

set -e

echo "👤 Criando usuário da aplicação..."

# Criar usuário rental-app
sudo useradd -m -s /bin/bash rental-app

# Adicionar ao grupo www-data
sudo usermod -a -G www-data rental-app

# Criar diretórios da aplicação
sudo mkdir -p /var/www/rental-website
sudo mkdir -p /var/www/rental-website/backend
sudo mkdir -p /var/www/rental-website/frontend
sudo mkdir -p /var/www/rental-website/logs
sudo mkdir -p /var/backups/rental-website

# Ajustar permissões
sudo chown -R rental-app:www-data /var/www/rental-website
sudo chmod -R 755 /var/www/rental-website

# Criar diretórios de logs
sudo mkdir -p /var/log/rental-website
sudo chown -R rental-app:adm /var/log/rental-website
sudo chmod -R 755 /var/log/rental-website

echo " Usuário rental-app criado com sucesso!"
```

### Step 4: Firewall Configuration
```bash
#!/bin/bash
# deployment/server-setup/configure-firewall.sh

set -e

echo "🔥 Configurando firewall (UFW)..."

# Reset firewall
sudo ufw --force reset

# Configurações padrão
sudo ufw default deny incoming
sudo ufw default allow outgoing

# SSH (porta padrão)
sudo ufw allow ssh
sudo ufw allow 22/tcp

# HTTP e HTTPS
sudo ufw allow 'Nginx Full'
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# PostgreSQL (apenas local)
sudo ufw allow from 127.0.0.1 to any port 5432

# Aplicação FastAPI (apenas local)
sudo ufw allow from 127.0.0.1 to any port 8000

# Ativar firewall
sudo ufw --force enable

# Verificar status
sudo ufw status verbose

echo " Firewall configurado com sucesso!"
```

### Step 5: Nginx Configuration
```nginx
# deployment/nginx/rental-website.conf
server {
    listen 80;
    server_name imoveis.seudominio.com.br www.imoveis.seudominio.com.br;
    
    # Redirecionar para HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name imoveis.seudominio.com.br www.imoveis.seudominio.com.br;
    
    # SSL Certificate (será configurado pelo Certbot)
    ssl_certificate /etc/letsencrypt/live/imoveis.seudominio.com.br/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/imoveis.seudominio.com.br/privkey.pem;
    
    # SSL Configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES128-GCM-SHA256:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-RSA-AES128-SHA256:ECDHE-RSA-AES256-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 1d;
    
    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
    
    # Logs
    access_log /var/log/nginx/rental-website-access.log;
    error_log /var/log/nginx/rental-website-error.log;
    
    # Frontend React (arquivos estáticos)
    location / {
        root /var/www/rental-website/frontend;
        try_files $uri $uri/ /index.html;
        
        # Cache para arquivos estáticos
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, no-transform, immutable";
            add_header Vary "Accept-Encoding";
        }
        
        # Sem cache para HTML
        location ~* \.html$ {
            expires -1;
            add_header Cache-Control "no-store, no-cache, must-revalidate";
        }
    }
    
    # API Backend FastAPI
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # Timeouts para upload de arquivos
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        client_max_body_size 50M;
        
        # Headers de segurança
        proxy_set_header X-Forwarded-Host $server_name;
        proxy_set_header X-Forwarded-Server $host;
    }
    
    # Arquivos de upload (imagens, documentos)
    location /static/uploads/ {
        alias /var/www/rental-website/backend/app/static/uploads/;
        
        # Cache para uploads
        expires 30d;
        add_header Cache-Control "public, no-transform";
        add_header Vary "Accept-Encoding";
        
        # Gzip
        gzip on;
        gzip_vary on;
        gzip_types
            application/javascript
            application/json
            application/xml
            image/svg+xml
            text/css
            text/js
            text/plain
            text/xml;
    }
    
    # Documentação da API
    location /api/v1/docs {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # Block access to sensitive files
    location ~* \.(env|git|htaccess)$ {
        deny all;
        return 404;
    }
}
```

### Step 6: SSL Setup Script
```bash
#!/bin/bash
# deployment/nginx/ssl-setup.sh

set -e

DOMAIN="imoveis.seudominio.com.br"
EMAIL="admin@seudominio.com.br"

echo "🔒 Configurando SSL com Let's Encrypt..."

# Verificar se o domínio está apontando para este servidor
echo "📡 Verificando DNS do domínio $DOMAIN..."
nslookup $DOMAIN

# Obter certificado SSL
echo "📜 Obtendo certificado SSL..."
sudo certbot --nginx \
    -d $DOMAIN \
    -d www.$DOMAIN \
    --email $EMAIL \
    --agree-tos \
    --non-interactive \
    --redirect

# Configurar renovação automática
echo " Configurando renovação automática..."
sudo crontab -l > temp_cron
echo "0 12 * * * /usr/bin/certbot renew --quiet && systemctl reload nginx" >> temp_cron
sudo crontab temp_cron
rm temp_cron

# Testar renovação
echo " Testando renovação..."
sudo certbot renew --dry-run

# Verificar configuração SSL
echo " Verificando configuração SSL..."
sudo nginx -t

# Recarregar Nginx
sudo systemctl reload nginx

echo " SSL configurado com sucesso!"
echo " Site disponível em: https://$DOMAIN"
```

### Step 7: SystemD Service
```ini
# deployment/systemd/rental-website.service
[Unit]
Description=Rental Website API (FastAPI)
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=simple
User=rental-app
Group=www-data
WorkingDirectory=/var/www/rental-website/backend
Environment=PATH=/var/www/rental-website/backend/venv/bin
Environment=VIRTUAL_ENV=/var/www/rental-website/backend/venv
Environment=PYTHONPATH=/var/www/rental-website/backend
EnvironmentFile=/var/www/rental-website/backend/.env

# Comando para executar a aplicação
ExecStart=/var/www/rental-website/backend/venv/bin/uvicorn \
    app.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --workers 2 \
    --worker-class uvicorn.workers.UvicornWorker \
    --log-level info \
    --access-log

# Restart policies
Restart=always
RestartSec=10
KillMode=mixed
TimeoutStopSec=5

# Security settings
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/var/www/rental-website/backend/app/static/uploads
ReadWritePaths=/var/log/rental-website

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
```

### Step 8: Complete Deploy Script
```bash
#!/bin/bash
# deployment/scripts/deploy.sh

set -e

# Configurações
DOMAIN="imoveis.seudominio.com.br"
APP_DIR="/var/www/rental-website"
BACKEND_DIR="$APP_DIR/backend"
FRONTEND_DIR="$APP_DIR/frontend"
REPO_URL="git@github.com:user/rental-website.git"

echo " Iniciando deploy da aplicação..."

# Fazer backup do código atual
if [ -d "$BACKEND_DIR" ]; then
    echo "📦 Criando backup do código atual..."
    sudo cp -r "$BACKEND_DIR" "$BACKEND_DIR.backup.$(date +%Y%m%d_%H%M%S)"
fi

# Clonar/atualizar código
echo "📥 Atualizando código fonte..."
if [ -d "$APP_DIR/.git" ]; then
    cd "$APP_DIR"
    sudo -u rental-app git pull origin main
else
    sudo rm -rf "$APP_DIR"
    sudo -u rental-app git clone "$REPO_URL" "$APP_DIR"
    cd "$APP_DIR"
fi

# Backend deployment
echo "🐍 Configurando backend Python..."
cd "$BACKEND_DIR"

# Criar virtual environment
sudo -u rental-app python3.11 -m venv venv
source venv/bin/activate

# Instalar dependências
sudo -u rental-app pip install -r requirements.txt

# Executar migrações
sudo -u rental-app python -m alembic upgrade head

# Frontend deployment
echo "⚛️ Buildando frontend React..."
cd "$FRONTEND_DIR"

# Instalar dependências
sudo -u rental-app npm ci

# Build para produção
sudo -u rental-app npm run build

# Copiar build para diretório web
sudo rm -rf /var/www/rental-website/frontend/build_old
if [ -d "/var/www/rental-website/frontend/build" ]; then
    sudo mv /var/www/rental-website/frontend/build /var/www/rental-website/frontend/build_old
fi
sudo cp -r build /var/www/rental-website/frontend/

# Ajustar permissões
sudo chown -R rental-app:www-data "$APP_DIR"
sudo chmod -R 755 "$APP_DIR"

# Reiniciar serviços
echo " Reiniciando serviços..."
sudo systemctl restart rental-website
sudo systemctl reload nginx

# Health check
echo "🏥 Verificando saúde da aplicação..."
sleep 5

# Verificar backend
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo " Backend: OK"
else
    echo " Backend: ERRO"
    exit 1
fi

# Verificar frontend
if curl -f "https://$DOMAIN" > /dev/null 2>&1; then
    echo " Frontend: OK"
else
    echo " Frontend: ERRO"
    exit 1
fi

echo " Deploy concluído com sucesso!"
echo " Site: https://$DOMAIN"
echo "📖 API Docs: https://$DOMAIN/api/v1/docs"
```

##  Validação

### Health Check Script
```bash
# deployment/scripts/server-health-check.sh
#!/bin/bash

echo "🏥 Verificação de saúde do servidor..."

# Sistema
echo "💻 Sistema:"
uptime
df -h /
free -h

# Serviços
echo " Serviços:"
systemctl is-active postgresql
systemctl is-active nginx
systemctl is-active rental-website

# Conectividade
echo " Conectividade:"
curl -I http://localhost:8000/health
curl -I https://imoveis.seudominio.com.br

# Logs recentes
echo "📋 Logs recentes:"
sudo tail -5 /var/log/rental-website/app.log
sudo tail -5 /var/log/nginx/rental-website-error.log

echo " Verificação de saúde concluída!"
```

### Comandos de Verificação
```bash
# Configurar servidor inicial
sudo bash deployment/server-setup/initial-server-setup.sh
sudo bash deployment/server-setup/install-dependencies.sh
sudo bash deployment/server-setup/create-app-user.sh
sudo bash deployment/server-setup/configure-firewall.sh

# Configurar Nginx
sudo cp deployment/nginx/rental-website.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/rental-website.conf /etc/nginx/sites-enabled/
sudo nginx -t

# Configurar SSL
sudo bash deployment/nginx/ssl-setup.sh

# Instalar systemd service
sudo cp deployment/systemd/rental-website.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable rental-website

# Deploy completo
bash deployment/scripts/deploy.sh

# Health check
bash deployment/scripts/server-health-check.sh
```

##  Próximas Tasks

- **TASK-061**: Deploy Automation
- **TASK-062**: Monitoring Setup

##  Notas de Implementação

- VPS Locaweb com suporte brasileiro 24/7
- Ubuntu 22.04 LTS para estabilidade e suporte prolongado
- Nginx como reverse proxy e servidor de arquivos estáticos
- SSL/TLS com Let's Encrypt e renovação automática
- Systemd para gerenciamento de serviços
- Firewall configurado com regras restritivas
- Logs centralizados para debugging e monitoring
- Deploy script automatizado para agilizar atualizações
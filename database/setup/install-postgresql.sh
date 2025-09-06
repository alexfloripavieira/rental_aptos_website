#!/bin/bash
# database/setup/install-postgresql.sh
# Script para instalação e configuração inicial do PostgreSQL 15

set -e  # Exit on error

echo "🗄️ Instalando PostgreSQL 15 para Sistema de Locação..."
echo "=================================================="

# Verificar se é Ubuntu/Debian
if ! command -v apt &> /dev/null; then
    echo " Este script é para sistemas Ubuntu/Debian com apt"
    exit 1
fi

# Verificar se já está instalado
if command -v psql &> /dev/null; then
    echo " PostgreSQL já está instalado:"
    psql --version
    read -p "Continuar mesmo assim? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 0
    fi
fi

echo "📦 Atualizando sistema..."
sudo apt update

echo " Instalando PostgreSQL 15 e dependências..."
sudo apt install -y postgresql-15 postgresql-contrib-15 postgresql-client-15

echo "🐍 Instalando dependências Python para psycopg2..."
sudo apt install -y python3-dev libpq-dev

echo " PostgreSQL instalado com sucesso!"
echo ""

echo " Verificando status do serviço..."
sudo systemctl status postgresql --no-pager -l

echo ""
echo " Verificando versão instalada..."
sudo -u postgres psql -c "SELECT version();"

echo ""
echo " Configurando PostgreSQL para desenvolvimento..."

# Habilitar na inicialização
echo "⚙️ Habilitando PostgreSQL na inicialização..."
sudo systemctl enable postgresql

# Backup da configuração atual
echo "💾 Criando backup da configuração atual..."
sudo cp /etc/postgresql/15/main/pg_hba.conf /etc/postgresql/15/main/pg_hba.conf.backup

# Configurar autenticação para desenvolvimento local
echo "🔐 Configurando autenticação md5 para desenvolvimento..."
sudo sed -i 's/local   all             all                                     peer/local   all             all                                     md5/' /etc/postgresql/15/main/pg_hba.conf

# Configurar escuta em localhost
echo " Configurando escuta em localhost..."
sudo sed -i "s/#listen_addresses = 'localhost'/listen_addresses = 'localhost'/" /etc/postgresql/15/main/postgresql.conf

# Reiniciar PostgreSQL para aplicar configurações
echo " Reiniciando PostgreSQL..."
sudo systemctl restart postgresql

echo ""
echo " PostgreSQL configurado para desenvolvimento!"
echo ""
echo " Próximos passos:"
echo "1. Execute: sudo -u postgres psql -f database/setup/create-database.sql"
echo "2. Configure senha do usuário postgres: sudo -u postgres psql -c \"ALTER USER postgres PASSWORD 'postgres';\""
echo ""
echo " Para conectar:"
echo "   psql -U rental_user -d rental_website_db -h localhost"
echo ""
echo "📋 Status final:"
sudo systemctl is-active postgresql
sudo systemctl is-enabled postgresql

echo " Instalação concluída com sucesso!"
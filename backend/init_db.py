#!/usr/bin/env python3
"""
Script de inicialização do banco de dados.
Cria tabelas e usuário administrativo inicial.
"""

import sys
from pathlib import Path

# Add app directory to path
sys.path.append(str(Path(__file__).parent / "app"))

from app.database import SessionLocal, create_tables
from app.models.user import User


def init_database():
    """Inicializa o banco de dados criando tabelas."""
    print("🔄 Criando tabelas do banco de dados...")
    
    try:
        create_tables()
        print("✅ Tabelas criadas com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao criar tabelas: {e}")
        return False
    
    return True


def create_admin_user():
    """Cria usuário administrador inicial."""
    print("🔄 Criando usuário administrador inicial...")
    
    db = SessionLocal()
    try:
        # Verificar se já existe um admin
        existing_admin = db.query(User).filter(User.admin == True).first()
        
        if existing_admin:
            print(f"✅ Usuário administrador já existe: {existing_admin.email}")
            return True
        
        # Criar novo admin
        admin_user = User(
            nome_completo="Administrador Sistema",
            email="admin@sistema.com",
            telefone="(11) 99999-9999",
            admin=True,
            ativo=True,
            email_verificado=True,
            primeiro_acesso=False
        )
        
        # Definir senha padrão
        admin_user.set_password("admin123")
        
        # Salvar no banco
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("✅ Usuário administrador criado com sucesso!")
        print("📧 Email: admin@sistema.com")
        print("🔑 Senha: admin123")
        print("⚠️  ALTERE A SENHA APÓS O PRIMEIRO LOGIN!")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao criar usuário admin: {e}")
        db.rollback()
        return False
    finally:
        db.close()


def main():
    """Função principal de inicialização."""
    print("=" * 60)
    print("🏠 INICIALIZANDO SISTEMA DE LOCAÇÃO")
    print("=" * 60)
    
    # Verificar se banco existe
    db_path = Path("rental_website.db")
    if db_path.exists():
        print(f"📁 Banco de dados encontrado: {db_path}")
    else:
        print("📁 Criando novo banco de dados...")
    
    # Inicializar banco
    if not init_database():
        print("❌ Falha na inicialização do banco de dados")
        sys.exit(1)
    
    # Criar usuário admin
    if not create_admin_user():
        print("❌ Falha na criação do usuário administrador")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("✅ INICIALIZAÇÃO CONCLUÍDA COM SUCESSO!")
    print("=" * 60)
    print("\n📋 PRÓXIMOS PASSOS:")
    print("1. Ative o ambiente virtual: source venv/bin/activate")
    print("2. Inicie o servidor: python app/main.py")
    print("3. Acesse: http://localhost:8000/api/v1/docs")
    print("4. Faça login com: admin@sistema.com / admin123")
    print("\n🚀 Bom uso!")


if __name__ == "__main__":
    main()
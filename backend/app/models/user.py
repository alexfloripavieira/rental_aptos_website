from sqlalchemy import Column, String, Boolean, DateTime, Integer
from passlib.context import CryptContext
from datetime import datetime, timedelta
from .base import BaseModel

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class User(BaseModel):
    """
    Modelo para usuários administrativos do sistema.
    Controla acesso e permissões dos usuários.
    """
    __tablename__ = "usuarios"

    # Dados básicos obrigatórios
    nome_completo = Column(
        String(255), 
        nullable=False,
        comment="Nome completo do usuário"
    )
    email = Column(
        String(255), 
        unique=True, 
        nullable=False, 
        index=True,
        comment="Email único para login"
    )
    hashed_password = Column(
        String(255), 
        nullable=False,
        comment="Senha hasheada com bcrypt"
    )
    
    # Dados pessoais opcionais
    telefone = Column(
        String(20),
        comment="Telefone para contato"
    )
    cargo = Column(
        String(100),
        comment="Cargo ou função do usuário"
    )
    departamento = Column(
        String(100),
        comment="Departamento do usuário"
    )
    
    # Status da conta
    ativo = Column(
        Boolean, 
        default=True,
        nullable=False,
        index=True,
        comment="Se o usuário está ativo no sistema"
    )
    email_verificado = Column(
        Boolean, 
        default=False,
        comment="Se o email foi verificado"
    )
    primeiro_acesso = Column(
        Boolean, 
        default=True,
        comment="Se é o primeiro acesso (precisa trocar senha)"
    )
    
    # Permissões de sistema
    admin = Column(
        Boolean, 
        default=False,
        comment="Se é administrador do sistema"
    )
    can_create_properties = Column(
        Boolean, 
        default=True,
        comment="Se pode criar propriedades"
    )
    can_edit_properties = Column(
        Boolean, 
        default=True,
        comment="Se pode editar propriedades"
    )
    can_delete_properties = Column(
        Boolean, 
        default=False,
        comment="Se pode deletar propriedades"
    )
    can_generate_contracts = Column(
        Boolean, 
        default=True,
        comment="Se pode gerar contratos"
    )
    can_manage_owners = Column(
        Boolean, 
        default=True,
        comment="Se pode gerenciar proprietários"
    )
    can_manage_users = Column(
        Boolean, 
        default=False,
        comment="Se pode gerenciar outros usuários"
    )
    can_view_reports = Column(
        Boolean, 
        default=True,
        comment="Se pode visualizar relatórios"
    )
    can_export_data = Column(
        Boolean, 
        default=False,
        comment="Se pode exportar dados do sistema"
    )
    
    # Controle de acesso e segurança
    ultimo_login = Column(
        DateTime(timezone=True),
        comment="Timestamp do último login"
    )
    tentativas_login_falho = Column(
        Integer, 
        default=0,
        comment="Número de tentativas de login falhadas consecutivas"
    )
    conta_bloqueada_até = Column(
        DateTime(timezone=True),
        comment="Data/hora até quando a conta está bloqueada"
    )
    token_reset_senha = Column(
        String(255),
        comment="Token para reset de senha"
    )
    token_reset_expira = Column(
        DateTime(timezone=True),
        comment="Expiração do token de reset"
    )
    
    # Configurações pessoais
    timezone = Column(
        String(50), 
        default="America/Sao_Paulo",
        comment="Fuso horário preferido do usuário"
    )
    idioma = Column(
        String(5), 
        default="pt-BR",
        comment="Idioma preferido"
    )
    tema_interface = Column(
        String(20), 
        default="light",
        comment="Tema da interface (light/dark)"
    )

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', nome='{self.nome_completo}')>"

    # Métodos de autenticação
    def verify_password(self, password: str) -> bool:
        """Verifica se a senha fornecida está correta"""
        return pwd_context.verify(password, self.hashed_password)

    def set_password(self, password: str):
        """Define nova senha (hasheada)"""
        self.hashed_password = pwd_context.hash(password)

    @staticmethod
    def hash_password(password: str) -> str:
        """Hashea uma senha usando bcrypt"""
        return pwd_context.hash(password)

    # Métodos de controle de acesso
    def is_active(self) -> bool:
        """Verifica se o usuário está ativo e pode fazer login"""
        return (
            self.ativo and 
            not self.is_locked() and 
            self.email_verificado
        )

    def is_locked(self) -> bool:
        """Verifica se a conta está temporariamente bloqueada"""
        if not self.conta_bloqueada_até:
            return False
        return datetime.now() < self.conta_bloqueada_até

    def lock_account(self, minutes: int = 30):
        """Bloqueia a conta temporariamente"""
        self.conta_bloqueada_até = datetime.now() + timedelta(minutes=minutes)
        self.tentativas_login_falho = 0

    def unlock_account(self):
        """Desbloqueia a conta"""
        self.conta_bloqueada_até = None
        self.tentativas_login_falho = 0

    def increment_login_attempts(self):
        """Incrementa tentativas de login falhadas"""
        self.tentativas_login_falho = (self.tentativas_login_falho or 0) + 1
        
        # Bloquear após 5 tentativas falhadas
        if self.tentativas_login_falho >= 5:
            self.lock_account(30)  # 30 minutos

    def successful_login(self):
        """Registra login bem-sucedido"""
        self.ultimo_login = datetime.now()
        self.tentativas_login_falho = 0
        self.conta_bloqueada_até = None
        if self.primeiro_acesso:
            self.primeiro_acesso = False

    # Métodos de permissões
    def has_permission(self, permission: str) -> bool:
        """Verifica se o usuário tem uma permissão específica"""
        if not self.is_active():
            return False
        
        if self.admin:  # Administradores têm todas as permissões
            return True
        
        permission_map = {
            'create_properties': self.can_create_properties,
            'edit_properties': self.can_edit_properties,
            'delete_properties': self.can_delete_properties,
            'generate_contracts': self.can_generate_contracts,
            'manage_owners': self.can_manage_owners,
            'manage_users': self.can_manage_users,
            'view_reports': self.can_view_reports,
            'export_data': self.can_export_data,
        }
        
        return permission_map.get(permission, False)

    def get_all_permissions(self) -> list:
        """Retorna lista com todas as permissões do usuário"""
        permissions = []
        
        if self.admin:
            return ['admin']  # Administradores têm todas as permissões
        
        permission_checks = {
            'create_properties': self.can_create_properties,
            'edit_properties': self.can_edit_properties,
            'delete_properties': self.can_delete_properties,
            'generate_contracts': self.can_generate_contracts,
            'manage_owners': self.can_manage_owners,
            'manage_users': self.can_manage_users,
            'view_reports': self.can_view_reports,
            'export_data': self.can_export_data,
        }
        
        for permission, has_permission in permission_checks.items():
            if has_permission:
                permissions.append(permission)
        
        return permissions

    # Métodos de token para reset de senha
    def generate_reset_token(self) -> str:
        """Gera token para reset de senha"""
        import secrets
        token = secrets.token_urlsafe(32)
        self.token_reset_senha = token
        self.token_reset_expira = datetime.now() + timedelta(hours=24)
        return token

    def verify_reset_token(self, token: str) -> bool:
        """Verifica se o token de reset é válido"""
        if not self.token_reset_senha or not self.token_reset_expira:
            return False
        
        if datetime.now() > self.token_reset_expira:
            return False
        
        return self.token_reset_senha == token

    def clear_reset_token(self):
        """Limpa o token de reset após uso"""
        self.token_reset_senha = None
        self.token_reset_expira = None

    # Métodos utilitários
    def get_profile_data(self) -> dict:
        """Retorna dados básicos do perfil do usuário"""
        return {
            'id': str(self.id),
            'nome_completo': self.nome_completo,
            'email': self.email,
            'cargo': self.cargo,
            'departamento': self.departamento,
            'admin': self.admin,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None,
            'permissions': self.get_all_permissions()
        }

    def get_security_info(self) -> dict:
        """Retorna informações de segurança da conta"""
        return {
            'ativo': self.ativo,
            'email_verificado': self.email_verificado,
            'primeiro_acesso': self.primeiro_acesso,
            'conta_bloqueada': self.is_locked(),
            'tentativas_login_falho': self.tentativas_login_falho,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None
        }
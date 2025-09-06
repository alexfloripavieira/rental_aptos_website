from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, validator


class UserLogin(BaseModel):
    """Schema para login de usuário."""

    email: EmailStr = Field(..., description="Email do usuário")
    password: str = Field(
        ..., min_length=6, max_length=100, description="Senha do usuário"
    )


class UserRegister(BaseModel):
    """Schema para registro de novo usuário."""

    nome_completo: str = Field(
        ..., min_length=2, max_length=255, description="Nome completo do usuário"
    )
    email: EmailStr = Field(..., description="Email único para login")
    password: str = Field(
        ..., min_length=6, max_length=100, description="Senha para a conta"
    )
    telefone: Optional[str] = Field(
        None, max_length=20, description="Telefone de contato"
    )
    cargo: Optional[str] = Field(None, max_length=100, description="Cargo ou função")
    departamento: Optional[str] = Field(
        None, max_length=100, description="Departamento"
    )

    @validator("password")
    def validate_password(cls, v):
        """Valida força da senha."""
        if len(v) < 6:
            raise ValueError("Senha deve ter pelo menos 6 caracteres")

        # Pelo menos uma letra e um número
        has_letter = any(c.isalpha() for c in v)
        has_number = any(c.isdigit() for c in v)

        if not (has_letter and has_number):
            raise ValueError("Senha deve conter pelo menos uma letra e um número")

        return v

    @validator("telefone")
    def validate_telefone(cls, v):
        """Valida formato do telefone brasileiro."""
        if v is None:
            return v

        # Remove caracteres não numéricos
        digits = "".join(filter(str.isdigit, v))

        # Valida tamanho (10 ou 11 dígitos)
        if len(digits) not in [10, 11]:
            raise ValueError("Telefone deve ter 10 ou 11 dígitos")

        return v


class TokenResponse(BaseModel):
    """Schema para resposta de autenticação com tokens."""

    access_token: str = Field(..., description="Token JWT para acesso à API")
    refresh_token: str = Field(..., description="Token para renovar access_token")
    token_type: str = Field(default="bearer", description="Tipo do token")
    expires_in: int = Field(default=1800, description="Tempo de expiração em segundos")
    user: "UserProfile" = Field(..., description="Dados do usuário autenticado")


class RefreshTokenRequest(BaseModel):
    """Schema para renovação de token."""

    refresh_token: str = Field(..., description="Token de refresh válido")


class PasswordChangeRequest(BaseModel):
    """Schema para alteração de senha."""

    current_password: str = Field(..., description="Senha atual")
    new_password: str = Field(
        ..., min_length=6, max_length=100, description="Nova senha"
    )

    @validator("new_password")
    def validate_new_password(cls, v):
        """Valida nova senha."""
        if len(v) < 6:
            raise ValueError("Nova senha deve ter pelo menos 6 caracteres")

        has_letter = any(c.isalpha() for c in v)
        has_number = any(c.isdigit() for c in v)

        if not (has_letter and has_number):
            raise ValueError("Nova senha deve conter pelo menos uma letra e um número")

        return v


class PasswordResetRequest(BaseModel):
    """Schema para solicitação de reset de senha."""

    email: EmailStr = Field(..., description="Email do usuário")


class PasswordResetConfirm(BaseModel):
    """Schema para confirmação de reset de senha."""

    token: str = Field(..., description="Token de reset de senha")
    new_password: str = Field(
        ..., min_length=6, max_length=100, description="Nova senha"
    )

    @validator("new_password")
    def validate_new_password(cls, v):
        """Valida nova senha."""
        if len(v) < 6:
            raise ValueError("Nova senha deve ter pelo menos 6 caracteres")

        has_letter = any(c.isalpha() for c in v)
        has_number = any(c.isdigit() for c in v)

        if not (has_letter and has_number):
            raise ValueError("Nova senha deve conter pelo menos uma letra e um número")

        return v


class UserProfile(BaseModel):
    """Schema para perfil do usuário."""

    id: UUID = Field(..., description="ID único do usuário")
    nome_completo: str = Field(..., description="Nome completo")
    email: EmailStr = Field(..., description="Email do usuário")
    telefone: Optional[str] = Field(None, description="Telefone de contato")
    cargo: Optional[str] = Field(None, description="Cargo ou função")
    departamento: Optional[str] = Field(None, description="Departamento")
    admin: bool = Field(default=False, description="Se é administrador")
    ativo: bool = Field(default=True, description="Se o usuário está ativo")
    email_verificado: bool = Field(
        default=False, description="Se o email foi verificado"
    )
    primeiro_acesso: bool = Field(default=True, description="Se é o primeiro acesso")
    ultimo_login: Optional[datetime] = Field(None, description="Data do último login")
    permissions: List[str] = Field(
        default_factory=list, description="Lista de permissões"
    )
    timezone: str = Field(default="America/Sao_Paulo", description="Fuso horário")
    idioma: str = Field(default="pt-BR", description="Idioma preferido")
    tema_interface: str = Field(default="light", description="Tema da interface")

    class Config:
        from_attributes = True
        json_encoders = {
            UUID: lambda v: str(v),
            datetime: lambda v: v.isoformat() if v else None,
        }


class UserSettings(BaseModel):
    """Schema para atualização de configurações do usuário."""

    nome_completo: Optional[str] = Field(None, min_length=2, max_length=255)
    telefone: Optional[str] = Field(None, max_length=20)
    cargo: Optional[str] = Field(None, max_length=100)
    departamento: Optional[str] = Field(None, max_length=100)
    timezone: Optional[str] = Field(None, max_length=50)
    idioma: Optional[str] = Field(None, max_length=5)
    tema_interface: Optional[str] = Field(None, max_length=20)

    @validator("telefone")
    def validate_telefone(cls, v):
        """Valida formato do telefone brasileiro."""
        if v is None:
            return v

        digits = "".join(filter(str.isdigit, v))

        if len(digits) not in [10, 11]:
            raise ValueError("Telefone deve ter 10 ou 11 dígitos")

        return v

    @validator("tema_interface")
    def validate_tema(cls, v):
        """Valida tema da interface."""
        if v is not None and v not in ["light", "dark"]:
            raise ValueError('Tema deve ser "light" ou "dark"')
        return v

    @validator("idioma")
    def validate_idioma(cls, v):
        """Valida idioma."""
        if v is not None and v not in ["pt-BR", "en-US"]:
            raise ValueError('Idioma deve ser "pt-BR" ou "en-US"')
        return v


class UserSecurityInfo(BaseModel):
    """Schema para informações de segurança do usuário."""

    ativo: bool = Field(..., description="Se o usuário está ativo")
    email_verificado: bool = Field(..., description="Se o email foi verificado")
    primeiro_acesso: bool = Field(..., description="Se é o primeiro acesso")
    conta_bloqueada: bool = Field(..., description="Se a conta está bloqueada")
    tentativas_login_falho: int = Field(..., description="Tentativas de login falhadas")
    ultimo_login: Optional[datetime] = Field(None, description="Data do último login")

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None,
        }


class UserProfileComplete(BaseModel):
    """Schema para perfil completo do usuário com informações de segurança."""

    id: UUID
    nome_completo: str
    email: EmailStr
    telefone: Optional[str] = None
    cargo: Optional[str] = None
    departamento: Optional[str] = None
    admin: bool = False
    permissions: List[str] = Field(default_factory=list)
    security: UserSecurityInfo
    configuracoes: dict = Field(default_factory=dict)

    class Config:
        from_attributes = True
        json_encoders = {
            UUID: lambda v: str(v),
            datetime: lambda v: v.isoformat() if v else None,
        }


class ApiResponse(BaseModel):
    """Schema padrão para respostas da API."""

    success: bool = Field(..., description="Se a operação foi bem-sucedida")
    message: str = Field(..., description="Mensagem da resposta")
    data: Optional[dict] = Field(None, description="Dados da resposta")


class LoginAttempt(BaseModel):
    """Schema para tentativas de login (logs)."""

    email: str
    success: bool
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime

    class Config:
        json_encoders = {datetime: lambda v: v.isoformat()}


# Atualizar referências forward
TokenResponse.model_rebuild()

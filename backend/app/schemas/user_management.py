from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, validator


class UserListFilters(BaseModel):
    """
    Filtros para listagem de usuários.
    """

    page: int = Field(default=1, ge=1, description="Página atual")
    limit: int = Field(
        default=20, ge=1, le=100, description="Itens por página"
    )
    search: Optional[str] = Field(None, description="Termo de busca")
    active_only: bool = Field(
        default=False, description="Apenas usuários ativos"
    )
    sort_by: str = Field(
        default="created_at",
        description="Campo para ordenação",
        pattern="^(created_at|nome_completo|email|ultimo_login)$",
    )
    sort_order: str = Field(
        default="desc", description="Ordem", pattern="^(asc|desc)$"
    )


class UserCreateRequest(BaseModel):
    """
    Dados para criação de usuário.
    """

    nome_completo: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Nome completo do usuário",
    )
    email: EmailStr = Field(..., description="Email único do usuário")
    telefone: Optional[str] = Field(
        None, max_length=20, description="Telefone do usuário"
    )
    cargo: Optional[str] = Field(
        None, max_length=50, description="Cargo do usuário"
    )
    departamento: Optional[str] = Field(
        None,
        max_length=50,
        description="Departamento do usuário",
    )
    admin: bool = Field(
        default=False, description="Se o usuário é administrador"
    )
    ativo: bool = Field(default=True, description="Se o usuário está ativo")
    email_verificado: bool = Field(
        default=False, description="Se o email foi verificado"
    )
    send_welcome_email: bool = Field(
        default=True, description="Enviar email de boas-vindas"
    )
    password: Optional[str] = Field(
        None,
        min_length=6,
        max_length=100,
        description="Senha (opcional, gera automática se não fornecida)",
    )

    @validator("nome_completo")
    def validate_nome_completo(cls, v):
        """Valida o nome completo."""
        if not v or v.strip() == "":
            raise ValueError("Nome completo é obrigatório")
        return v.strip()

    @validator("telefone")
    def validate_telefone(cls, v):
        """Valida o telefone."""
        if v:
            # Remover caracteres não numéricos
            telefone_limpo = "".join(filter(str.isdigit, v))
            if len(telefone_limpo) < 10:
                raise ValueError("Telefone deve ter pelo menos 10 dígitos")
        return v


class UserUpdateRequest(BaseModel):
    """
    Dados para atualização de usuário.
    """

    nome_completo: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="Nome completo do usuário",
    )
    telefone: Optional[str] = Field(
        None, max_length=20, description="Telefone do usuário"
    )
    cargo: Optional[str] = Field(
        None, max_length=50, description="Cargo do usuário"
    )
    departamento: Optional[str] = Field(
        None,
        max_length=50,
        description="Departamento do usuário",
    )
    admin: Optional[bool] = Field(
        None, description="Se o usuário é administrador"
    )
    ativo: Optional[bool] = Field(None, description="Se o usuário está ativo")
    email_verificado: Optional[bool] = Field(
        None, description="Se o email foi verificado"
    )

    @validator("nome_completo")
    def validate_nome_completo(cls, v):
        """Valida o nome completo."""
        if v is not None:
            if not v or v.strip() == "":
                raise ValueError("Nome completo não pode ser vazio")
            return v.strip()
        return v

    @validator("telefone")
    def validate_telefone(cls, v):
        """Valida o telefone."""
        if v is not None and v:
            # Remover caracteres não numéricos
            telefone_limpo = "".join(filter(str.isdigit, v))
            if len(telefone_limpo) < 10:
                raise ValueError("Telefone deve ter pelo menos 10 dígitos")
        return v


class UserPasswordResetRequest(BaseModel):
    """
    Solicitação de reset de senha.
    """

    send_email: bool = Field(
        default=True, description="Enviar email com nova senha"
    )


class UserBulkUpdateRequest(BaseModel):
    """
    Atualização em lote de usuários.
    """

    user_ids: list[UUID] = Field(..., description="Lista de IDs dos usuários")
    update_data: dict = Field(..., description="Dados para atualização")

    @validator("user_ids")
    def validate_user_ids(cls, v):
        """Valida a lista de IDs."""
        if not v:
            raise ValueError("Lista de usuários não pode estar vazia")
        if len(v) > 100:
            raise ValueError("Máximo de 100 usuários por operação em lote")
        return v

    @validator("update_data")
    def validate_update_data(cls, v):
        """Valida os dados de atualização."""
        allowed_fields = {"ativo", "admin", "cargo", "departamento"}
        if not v:
            raise ValueError("Dados de atualização são obrigatórios")

        invalid_fields = set(v.keys()) - allowed_fields
        if invalid_fields:
            invalid_list = ", ".join(invalid_fields)
            raise ValueError(f"Campos não permitidos: {invalid_list}")

        return v


class UserSummary(BaseModel):
    """
    Resumo básico do usuário.
    """

    id: str
    nome_completo: str
    email: str
    cargo: Optional[str]
    departamento: Optional[str]
    admin: bool
    ativo: bool
    created_at: Optional[datetime]
    ultimo_login: Optional[datetime]

    class Config:
        from_attributes = True


class UserDetails(BaseModel):
    """
    Detalhes completos do usuário.
    """

    id: str
    nome_completo: str
    email: str
    telefone: Optional[str]
    cargo: Optional[str]
    departamento: Optional[str]
    admin: bool
    ativo: bool
    email_verificado: bool
    primeiro_acesso: bool
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    ultimo_login: Optional[datetime]
    tentativas_login_falho: Optional[int]
    conta_bloqueada_ate: Optional[datetime]
    is_locked: Optional[bool]
    security_info: Optional[dict]

    class Config:
        from_attributes = True


class UserPaginatedResponse(BaseModel):
    """
    Resposta paginada de usuários.
    """

    users: list[UserSummary]
    pagination: dict
    filters: dict


class UserStatistics(BaseModel):
    """
    Estatísticas dos usuários.
    """

    total_users: int
    active_users: int
    inactive_users: int
    admin_users: int
    locked_users: int
    new_users_last_30_days: int
    activation_rate: float


class UserPasswordResetResponse(BaseModel):
    """
    Resposta do reset de senha.
    """

    message: str
    temporary_password: Optional[str] = None


class UserBulkUpdateResponse(BaseModel):
    """
    Resposta da atualização em lote.
    """

    updated_count: int
    skipped_count: int
    message: Optional[str] = None


class UserOperationResponse(BaseModel):
    """
    Resposta genérica de operação com usuário.
    """

    success: bool
    message: str
    user: Optional[UserSummary] = None

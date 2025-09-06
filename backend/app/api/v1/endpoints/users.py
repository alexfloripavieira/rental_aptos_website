from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.user_management import (UserBulkUpdateRequest,
                                         UserBulkUpdateResponse,
                                         UserCreateRequest, UserDetails,
                                         UserOperationResponse,
                                         UserPaginatedResponse,
                                         UserPasswordResetRequest,
                                         UserPasswordResetResponse,
                                         UserStatistics, UserSummary,
                                         UserUpdateRequest)
from app.services.user_management_service import UserManagementService

router = APIRouter()


def get_user_management_service(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserManagementService:
    """Dependency para obter o serviço de gerenciamento de usuários."""
    return UserManagementService(db, current_user)


@router.get(
    "/",
    response_model=UserPaginatedResponse,
    summary="Listar usuários",
    description="Lista todos os usuários com paginação e filtros "
    "(apenas administradores)",
)
async def list_users(
    page: int = Query(1, ge=1, description="Página atual"),
    limit: int = Query(20, ge=1, le=100, description="Itens por página"),
    search: str = Query(
        None, description="Buscar por nome, email, cargo ou departamento"
    ),
    active_only: bool = Query(False, description="Apenas usuários ativos"),
    sort_by: str = Query(
        "created_at",
        pattern="^(created_at|nome_completo|email|ultimo_login)$",
        description="Campo para ordenação",
    ),
    sort_order: str = Query(
        "desc", pattern="^(asc|desc)$", description="Ordem da listagem"
    ),
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Lista usuários com paginação e filtros.

    - **page**: Número da página (começando em 1)
    - **limit**: Quantidade de itens por página (máximo 100)
    - **search**: Termo de busca em nome, email, cargo ou departamento
    - **active_only**: Se deve mostrar apenas usuários ativos
    - **sort_by**: Campo para ordenação (created_at, nome_completo, "
    "email, ultimo_login)
    - **sort_order**: Ordem (asc ou desc)
    """
    try:
        result = user_service.get_all_users(
            page=page,
            limit=limit,
            search=search,
            active_only=active_only,
            sort_by=sort_by,
            sort_order=sort_order,
        )
        return UserPaginatedResponse(**result)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao listar usuários: {str(e)}",
        )


@router.get(
    "/statistics",
    response_model=UserStatistics,
    summary="Estatísticas de usuários",
    description="Obtém estatísticas gerais dos usuários "
    "(apenas administradores)",
)
async def get_user_statistics(
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Retorna estatísticas dos usuários do sistema:

    - Total de usuários
    - Usuários ativos/inativos
    - Administradores
    - Contas bloqueadas
    - Novos usuários nos últimos 30 dias
    - Taxa de ativação
    """
    try:
        stats = user_service.get_user_statistics()
        return UserStatistics(**stats)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter estatísticas: {str(e)}",
        )


@router.post(
    "/",
    response_model=UserSummary,
    status_code=status.HTTP_201_CREATED,
    summary="Criar usuário",
    description="Cria um novo usuário no sistema (apenas administradores)",
)
async def create_user(
    user_data: UserCreateRequest,
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Cria um novo usuário no sistema.

    - **nome_completo**: Nome completo do usuário (obrigatório)
    - **email**: Email único do usuário (obrigatório)
    - **telefone**: Telefone do usuário (opcional)
    - **cargo**: Cargo do usuário (opcional)
    - **departamento**: Departamento do usuário (opcional)
    - **admin**: Se é administrador (padrão: false)
    - **ativo**: Se está ativo (padrão: true)
    - **email_verificado**: Se email foi verificado (padrão: false)
    - **send_welcome_email**: Enviar email de boas-vindas (padrão: true)
    - **password**: Senha (opcional, gera automaticamente se não fornecida)
    """
    try:
        user = user_service.create_user(
            user_data=user_data.dict(exclude={"send_welcome_email"}),
            send_welcome_email=user_data.send_welcome_email,
        )
        return UserSummary(
            id=str(user.id),
            nome_completo=user.nome_completo,
            email=user.email,
            cargo=user.cargo,
            departamento=user.departamento,
            admin=user.admin,
            ativo=user.ativo,
            created_at=user.created_at,
            ultimo_login=user.ultimo_login,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar usuário: {str(e)}",
        )


@router.get(
    "/{user_id}",
    response_model=UserDetails,
    summary="Detalhes do usuário",
    description="Obtém detalhes completos de um usuário "
    "(apenas administradores)",
)
async def get_user_details(
    user_id: UUID,
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Obtém detalhes completos de um usuário específico.

    Inclui informações de segurança como tentativas de login,
    status da conta e histórico de atividade.
    """
    try:
        user_data = user_service.get_user_details(user_id)
        return UserDetails(**user_data)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter detalhes do usuário: {str(e)}",
        )


@router.put(
    "/{user_id}",
    response_model=UserSummary,
    summary="Atualizar usuário",
    description="Atualiza dados de um usuário (apenas administradores)",
)
async def update_user(
    user_id: UUID,
    update_data: UserUpdateRequest,
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Atualiza dados de um usuário existente.

    Apenas campos fornecidos serão atualizados.
    Administradores não podem desativar a própria conta.
    """
    try:
        # Remover campos None para atualizar apenas campos fornecidos
        clean_data = {
            k: v for k, v in update_data.dict().items() if v is not None
        }

        user = user_service.update_user(user_id, clean_data)
        return UserSummary(
            id=str(user.id),
            nome_completo=user.nome_completo,
            email=user.email,
            cargo=user.cargo,
            departamento=user.departamento,
            admin=user.admin,
            ativo=user.ativo,
            created_at=user.created_at,
            ultimo_login=user.ultimo_login,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar usuário: {str(e)}",
        )


@router.patch(
    "/{user_id}/toggle-status",
    response_model=UserOperationResponse,
    summary="Alternar status do usuário",
    description="Ativa ou desativa um usuário (apenas administradores)",
)
async def toggle_user_status(
    user_id: UUID,
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Alterna o status ativo/inativo de um usuário.

    Administradores não podem desativar a própria conta.
    """
    try:
        user = user_service.toggle_user_status(user_id)
        status_text = "ativado" if user.ativo else "desativado"

        return UserOperationResponse(
            success=True,
            message=f"Usuário {status_text} com sucesso",
            user=UserSummary(
                id=str(user.id),
                nome_completo=user.nome_completo,
                email=user.email,
                cargo=user.cargo,
                departamento=user.departamento,
                admin=user.admin,
                ativo=user.ativo,
                created_at=user.created_at,
                ultimo_login=user.ultimo_login,
            ),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao alterar status: {str(e)}",
        )


@router.post(
    "/{user_id}/reset-password",
    response_model=UserPasswordResetResponse,
    summary="Resetar senha do usuário",
    description="Reseta a senha de um usuário (apenas administradores)",
)
async def reset_user_password(
    user_id: UUID,
    reset_data: UserPasswordResetRequest,
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Reseta a senha de um usuário para uma senha temporária.

    - Se **send_email** for true, envia email com link de reset
    - Se **send_email** for false, retorna a senha temporária

    A conta será desbloqueada se estiver bloqueada.
    """
    try:
        result = user_service.reset_user_password(
            user_id=user_id, send_email=reset_data.send_email
        )
        return UserPasswordResetResponse(**result)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao resetar senha: {str(e)}",
        )


@router.post(
    "/bulk-update",
    response_model=UserBulkUpdateResponse,
    summary="Atualização em lote",
    description="Atualiza múltiplos usuários simultaneamente "
    "(apenas administradores)",
)
async def bulk_update_users(
    bulk_data: UserBulkUpdateRequest,
    user_service: UserManagementService = Depends(get_user_management_service),
):
    """
    Atualiza múltiplos usuários em uma única operação.

    - **user_ids**: Lista de IDs dos usuários (máximo 100)
    - **update_data**: Dados para atualização (apenas campos permitidos)

    Campos permitidos: ativo, admin, cargo, departamento

    A conta do administrador atual nunca será incluída na atualização.
    """
    try:
        result = user_service.bulk_update_users(
            user_ids=bulk_data.user_ids, update_data=bulk_data.update_data
        )

        message = (
            f"Atualização concluída: "
            f"{result['updated_count']} usuários atualizados"
        )
        if result["skipped_count"] > 0:
            message += f", {result['skipped_count']} usuários ignorados"

        return UserBulkUpdateResponse(
            updated_count=result["updated_count"],
            skipped_count=result["skipped_count"],
            message=message,
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro na atualização em lote: {str(e)}",
        )

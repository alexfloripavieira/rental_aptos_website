from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.auth import (ApiResponse, PasswordChangeRequest,
                              PasswordResetConfirm, PasswordResetRequest,
                              RefreshTokenRequest, TokenResponse, UserLogin,
                              UserProfile, UserProfileComplete, UserRegister,
                              UserSettings)
from app.services.auth_service import AuthenticationService
from app.services.email_service import EmailService

router = APIRouter()
security = HTTPBearer()


def get_auth_service(db: Session = Depends(get_db)) -> AuthenticationService:
    """Dependency para obter o serviço de autenticação."""
    return AuthenticationService(db)


def get_email_service() -> EmailService:
    """Dependency para obter o serviço de email."""
    return EmailService()


def get_client_info(request: Request) -> Dict[str, str]:
    """Extrai informações do cliente para logs."""
    return {
        "ip_address": request.client.host if request.client else "unknown",
        "user_agent": request.headers.get("User-Agent", "unknown"),
    }


@router.post(
    "/register", response_model=UserProfile, status_code=status.HTTP_201_CREATED
)
async def register(
    user_data: UserRegister,
    request: Request,
    auth_service: AuthenticationService = Depends(get_auth_service),
    email_service: EmailService = Depends(get_email_service),
):
    """
    Registra um novo usuário no sistema.

    - **nome_completo**: Nome completo do usuário
    - **email**: Email único para login
    - **password**: Senha para a conta (mínimo 6 caracteres)
    - **telefone**: Telefone de contato (opcional)
    - **cargo**: Cargo ou função (opcional)
    - **departamento**: Departamento (opcional)
    """
    try:
        user = auth_service.register_user(user_data.dict())

        # Log da criação
        client_info = get_client_info(request)
        print(f"Novo usuário registrado: {user.email} de {client_info['ip_address']}")

        # Enviar email de boas-vindas
        try:
            email_sent = email_service.send_welcome_email(user)
            welcome_status = "enviado" if email_sent else "falhou"
            print(f"Email de boas-vindas para {user.email}: {welcome_status}")
        except Exception as email_error:
            print(f"Erro ao enviar email de boas-vindas para {user.email}: {str(email_error)}")

        return UserProfile.from_orm(user)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno no registro: {str(e)}",
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: UserLogin,
    request: Request,
    auth_service: AuthenticationService = Depends(get_auth_service),
):
    """
    Autentica um usuário e retorna tokens JWT.

    - **email**: Email do usuário
    - **password**: Senha do usuário

    Retorna access_token e refresh_token para autenticação.
    """
    try:
        client_info = get_client_info(request)

        # Tentar autenticar
        user = auth_service.authenticate_user(login_data.email, login_data.password)

        if not user:
            # Log da tentativa falhada
            print(
                f"Login falhado para {login_data.email} de {client_info['ip_address']}"
            )

            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email ou senha incorretos",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Gerar tokens
        access_token = auth_service.create_access_token(user)
        refresh_token = auth_service.create_refresh_token(user)

        # Log do login bem-sucedido
        print(f"Login bem-sucedido: {user.email} de {client_info['ip_address']}")

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=auth_service.access_token_expire_minutes * 60,
            user=UserProfile.from_orm(user),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro interno no login: {str(e)}",
        )


@router.post("/refresh", response_model=Dict[str, Any])
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    auth_service: AuthenticationService = Depends(get_auth_service),
):
    """
    Renova o access token usando refresh token.

    - **refresh_token**: Token de refresh válido

    Retorna novo access_token.
    """
    try:
        new_access_token = auth_service.refresh_access_token(refresh_data.refresh_token)

        if not new_access_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token inválido ou expirado",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return {
            "access_token": new_access_token,
            "token_type": "bearer",
            "expires_in": auth_service.access_token_expire_minutes * 60,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao renovar token: {str(e)}",
        )


@router.get("/me", response_model=UserProfileComplete)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    auth_service: AuthenticationService = Depends(get_auth_service),
):
    """
    Retorna perfil completo do usuário autenticado.

    Inclui dados pessoais, permissões, configurações e informações de segurança.
    """
    try:
        profile_data = auth_service.get_user_profile(current_user)
        return UserProfileComplete(**profile_data)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao obter perfil: {str(e)}",
        )


@router.put("/me", response_model=UserProfile)
async def update_user_settings(
    settings: UserSettings,
    current_user: User = Depends(get_current_user),
    auth_service: AuthenticationService = Depends(get_auth_service),
):
    """
    Atualiza configurações do usuário autenticado.

    - **nome_completo**: Nome completo (opcional)
    - **telefone**: Telefone de contato (opcional)
    - **cargo**: Cargo ou função (opcional)
    - **departamento**: Departamento (opcional)
    - **timezone**: Fuso horário (opcional)
    - **idioma**: Idioma preferido (opcional)
    - **tema_interface**: Tema da interface (opcional)
    """
    try:
        # Remover campos None para usar apenas campos fornecidos
        update_data = {k: v for k, v in settings.dict().items() if v is not None}

        updated_user = auth_service.update_user_settings(current_user, update_data)

        return UserProfile.from_orm(updated_user)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar configurações: {str(e)}",
        )


@router.post("/change-password", response_model=ApiResponse)
async def change_password(
    password_data: PasswordChangeRequest,
    current_user: User = Depends(get_current_user),
    auth_service: AuthenticationService = Depends(get_auth_service),
):
    """
    Altera a senha do usuário autenticado.

    - **current_password**: Senha atual
    - **new_password**: Nova senha (mínimo 6 caracteres)
    """
    try:
        success = auth_service.change_password(
            current_user, password_data.current_password, password_data.new_password
        )

        if success:
            return ApiResponse(success=True, message="Senha alterada com sucesso")
        else:
            return ApiResponse(success=False, message="Erro ao alterar senha")

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao alterar senha: {str(e)}",
        )


@router.post("/forgot-password", response_model=ApiResponse)
async def forgot_password(
    reset_data: PasswordResetRequest,
    request: Request,
    auth_service: AuthenticationService = Depends(get_auth_service),
    email_service: EmailService = Depends(get_email_service),
):
    """
    Solicita reset de senha por email.

    - **email**: Email do usuário

    Retorna sempre sucesso por segurança, mesmo se email não existir.
    """
    try:
        client_info = get_client_info(request)

        # Buscar usuário e gerar token de reset
        user = auth_service.db.query(User).filter(User.email == reset_data.email).first()
        
        if user:
            reset_token = auth_service.reset_password_request(reset_data.email)
            
            if reset_token:
                # Enviar email de reset
                reset_url = "https://localhost:3000/reset-password"
                email_sent = email_service.send_password_reset_email(
                    user=user,
                    reset_token=reset_token,
                    reset_url=reset_url
                )
                
                # Log da solicitação
                ip = client_info['ip_address']
                status_msg = "enviado" if email_sent else "falhou"
                print(f"Reset de senha para {reset_data.email} de {ip} - Email {status_msg}")

        # Sempre retornar sucesso por segurança
        return ApiResponse(
            success=True,
            message="Se o email existir, você receberá instruções para reset",
        )

    except Exception as e:
        # Sempre retornar sucesso por segurança
        print(f"Erro no reset de senha: {str(e)}")
        return ApiResponse(
            success=True,
            message="Se o email existir, você receberá instruções para reset",
        )


@router.post("/reset-password", response_model=ApiResponse)
async def reset_password(
    reset_data: PasswordResetConfirm,
    request: Request,
    auth_service: AuthenticationService = Depends(get_auth_service),
):
    """
    Completa o reset de senha usando token.

    - **token**: Token de reset recebido por email
    - **new_password**: Nova senha (mínimo 6 caracteres)
    """
    try:
        client_info = get_client_info(request)

        success = auth_service.reset_password(reset_data.token, reset_data.new_password)

        if success:
            print(f"Senha resetada com sucesso de {client_info['ip_address']}")
            return ApiResponse(success=True, message="Senha alterada com sucesso")

    except HTTPException as e:
        if e.status_code == status.HTTP_400_BAD_REQUEST:
            return ApiResponse(success=False, message="Token inválido ou expirado")
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao resetar senha: {str(e)}",
        )


@router.post("/logout", response_model=ApiResponse)
async def logout(request: Request, current_user: User = Depends(get_current_user)):
    """
    Logout do usuário (invalida token no lado cliente).

    Como JWT é stateless, o logout é feito no frontend removendo o token.
    Este endpoint serve para logs e possível blacklist futura.
    """
    try:
        client_info = get_client_info(request)

        # Log do logout
        print(f"Logout do usuário {current_user.email} de {client_info['ip_address']}")

        return ApiResponse(success=True, message="Logout realizado com sucesso")

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro no logout: {str(e)}",
        )


@router.get("/validate-token", response_model=UserProfile)
async def validate_token(current_user: User = Depends(get_current_user)):
    """
    Valida se o token JWT atual é válido.

    Retorna dados do usuário se token válido.
    Útil para verificar autenticação no frontend.
    """
    try:
        return UserProfile.from_orm(current_user)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro na validação: {str(e)}",
        )

from datetime import datetime, timedelta
from typing import Dict, Optional
from uuid import UUID

from fastapi import HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.models.user import User


class AuthenticationService:
    """
    Serviço de autenticação para gerenciar login, JWT tokens e segurança de usuários.
    """

    def __init__(
        self,
        db: Session,
        secret_key: str = "your-secret-key-here",
        algorithm: str = "HS256",
    ):
        self.db = db
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = 30
        self.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Autentica um usuário com email e senha.

        Args:
            email: Email do usuário
            password: Senha em texto plano

        Returns:
            User object se autenticado com sucesso, None caso contrário
        """
        try:
            # Buscar usuário por email
            user = self.db.query(User).filter(User.email == email).first()

            if not user:
                return None

            # Verificar se conta está bloqueada
            if user.is_locked():
                return None

            # Verificar senha
            if not user.verify_password(password):
                # Incrementar tentativas de login falhadas
                user.increment_login_attempts()
                self.db.commit()
                return None

            # Verificar se usuário está ativo
            if not user.is_active():
                return None

            # Login bem-sucedido
            user.successful_login()
            self.db.commit()

            return user

        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro interno durante autenticação: {str(e)}",
            )

    def create_access_token(self, user: User) -> str:
        """
        Cria um token JWT para o usuário.

        Args:
            user: Usuário autenticado

        Returns:
            Token JWT como string
        """
        try:
            # Dados do payload
            to_encode = {
                "sub": str(user.id),
                "email": user.email,
                "nome": user.nome_completo,
                "admin": user.admin,
                "permissions": user.get_all_permissions(),
                "exp": datetime.utcnow()
                + timedelta(minutes=self.access_token_expire_minutes),
                "iat": datetime.utcnow(),
                "type": "access",
            }

            # Codificar token
            encoded_jwt = jwt.encode(
                to_encode, self.secret_key, algorithm=self.algorithm
            )
            return encoded_jwt

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao gerar token: {str(e)}",
            )

    def create_refresh_token(self, user: User) -> str:
        """
        Cria um token de refresh para o usuário.

        Args:
            user: Usuário autenticado

        Returns:
            Refresh token JWT como string
        """
        try:
            to_encode = {
                "sub": str(user.id),
                "exp": datetime.utcnow() + timedelta(days=7),  # 7 dias
                "iat": datetime.utcnow(),
                "type": "refresh",
            }

            encoded_jwt = jwt.encode(
                to_encode, self.secret_key, algorithm=self.algorithm
            )
            return encoded_jwt

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao gerar refresh token: {str(e)}",
            )

    def verify_token(self, token: str) -> Optional[Dict]:
        """
        Verifica e decodifica um token JWT.

        Args:
            token: Token JWT

        Returns:
            Payload decodificado ou None se inválido
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None

    def get_user_from_token(self, token: str) -> Optional[User]:
        """
        Obtém usuário a partir de um token JWT.

        Args:
            token: Token JWT

        Returns:
            User object ou None se token inválido
        """
        try:
            payload = self.verify_token(token)
            if not payload:
                return None

            user_id = payload.get("sub")
            if not user_id:
                return None

            # Verificar se é um access token
            if payload.get("type") != "access":
                return None

            user = self.db.query(User).filter(User.id == UUID(user_id)).first()

            # Verificar se usuário ainda está ativo
            if user and not user.is_active():
                return None

            return user

        except Exception:
            return None

    def refresh_access_token(self, refresh_token: str) -> Optional[str]:
        """
        Gera novo access token usando refresh token.

        Args:
            refresh_token: Token de refresh válido

        Returns:
            Novo access token ou None se refresh inválido
        """
        try:
            payload = self.verify_token(refresh_token)
            if not payload:
                return None

            # Verificar se é um refresh token
            if payload.get("type") != "refresh":
                return None

            user_id = payload.get("sub")
            if not user_id:
                return None

            user = self.db.query(User).filter(User.id == UUID(user_id)).first()
            if not user or not user.is_active():
                return None

            # Gerar novo access token
            return self.create_access_token(user)

        except Exception:
            return None

    def register_user(self, user_data: Dict) -> User:
        """
        Registra um novo usuário no sistema.

        Args:
            user_data: Dados do usuário para registro

        Returns:
            Usuário criado
        """
        try:
            # Verificar se email já existe
            existing_user = (
                self.db.query(User).filter(User.email == user_data["email"]).first()
            )
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email já está em uso",
                )

            # Criar novo usuário
            user = User(
                nome_completo=user_data["nome_completo"],
                email=user_data["email"],
                hashed_password=self.pwd_context.hash(user_data["password"]),
                telefone=user_data.get("telefone"),
                cargo=user_data.get("cargo"),
                departamento=user_data.get("departamento"),
                email_verificado=False,  # Precisa verificar email
                primeiro_acesso=True,
            )

            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)

            return user

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao criar usuário: {str(e)}",
            )

    def change_password(
        self, user: User, current_password: str, new_password: str
    ) -> bool:
        """
        Altera a senha do usuário.

        Args:
            user: Usuário
            current_password: Senha atual
            new_password: Nova senha

        Returns:
            True se alteração bem-sucedida
        """
        try:
            # Verificar senha atual
            if not user.verify_password(current_password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Senha atual incorreta",
                )

            # Definir nova senha
            user.set_password(new_password)
            user.primeiro_acesso = False

            self.db.commit()
            return True

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao alterar senha: {str(e)}",
            )

    def reset_password_request(self, email: str) -> Optional[str]:
        """
        Inicia processo de reset de senha.

        Args:
            email: Email do usuário

        Returns:
            Token de reset ou None se usuário não encontrado
        """
        try:
            user = self.db.query(User).filter(User.email == email).first()
            if not user:
                return None

            token = user.generate_reset_token()
            self.db.commit()

            return token

        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao gerar token de reset: {str(e)}",
            )

    def reset_password(self, token: str, new_password: str) -> bool:
        """
        Completa o reset de senha usando token.

        Args:
            token: Token de reset válido
            new_password: Nova senha

        Returns:
            True se reset bem-sucedido
        """
        try:
            user = self.db.query(User).filter(User.token_reset_senha == token).first()
            if not user or not user.verify_reset_token(token):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Token de reset inválido ou expirado",
                )

            # Alterar senha
            user.set_password(new_password)
            user.clear_reset_token()
            user.primeiro_acesso = False
            user.unlock_account()  # Desbloquear se estava bloqueada

            self.db.commit()
            return True

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao resetar senha: {str(e)}",
            )

    def get_user_profile(self, user: User) -> Dict:
        """
        Obtém perfil completo do usuário.

        Args:
            user: Usuário

        Returns:
            Dados do perfil
        """
        profile_data = user.get_profile_data()
        security_info = user.get_security_info()

        return {
            **profile_data,
            "security": security_info,
            "configuracoes": {
                "timezone": user.timezone,
                "idioma": user.idioma,
                "tema_interface": user.tema_interface,
            },
        }

    def update_user_settings(self, user: User, settings_data: Dict) -> User:
        """
        Atualiza configurações do usuário.

        Args:
            user: Usuário
            settings_data: Novos dados de configuração

        Returns:
            Usuário atualizado
        """
        try:
            # Atualizar campos permitidos
            allowed_fields = {
                "nome_completo",
                "telefone",
                "cargo",
                "departamento",
                "timezone",
                "idioma",
                "tema_interface",
            }

            for field, value in settings_data.items():
                if field in allowed_fields and hasattr(user, field):
                    setattr(user, field, value)

            self.db.commit()
            self.db.refresh(user)

            return user

        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao atualizar configurações: {str(e)}",
            )

    def notify_account_locked(self, user: User, email_service=None) -> bool:
        """
        Notifica usuário sobre conta bloqueada.

        Args:
            user: Usuário com conta bloqueada
            email_service: Serviço de email (opcional)

        Returns:
            True se notificação enviada com sucesso
        """
        try:
            if email_service and user.conta_bloqueada_ate:
                return email_service.send_account_locked_email(
                    user=user,
                    unlock_time=user.conta_bloqueada_ate
                )
            return False
        except Exception as e:
            print(f"Erro ao notificar conta bloqueada para {user.email}: {str(e)}")
            return False

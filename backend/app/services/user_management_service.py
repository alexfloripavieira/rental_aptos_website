from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import desc, func, or_
from sqlalchemy.orm import Session

from app.models.user import User
from app.services.email_service import EmailService


class UserManagementService:
    """
    Serviço de gerenciamento de usuários para administradores.
    """

    def __init__(self, db: Session, current_admin: User):
        """
        Inicializa o serviço de gerenciamento de usuários.

        Args:
            db: Sessão do banco de dados
            current_admin: Usuário administrador atual
        """
        self.db = db
        self.current_admin = current_admin

        if not current_admin.admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso negado. Apenas administradores podem "
                "gerenciar usuários.",
            )

    def get_all_users(
        self,
        page: int = 1,
        limit: int = 20,
        search: Optional[str] = None,
        active_only: bool = False,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Dict:
        """
        Lista todos os usuários com paginação e filtros.

        Args:
            page: Página atual
            limit: Limite de usuários por página
            search: Termo de busca (nome ou email)
            active_only: Filtrar apenas usuários ativos
            sort_by: Campo para ordenação
            sort_order: Ordem (asc ou desc)

        Returns:
            Dict com lista de usuários e metadata de paginação
        """
        try:
            # Query base
            query = self.db.query(User)

            # Aplicar filtros
            if search:
                search_term = f"%{search.lower()}%"
                query = query.filter(
                    or_(
                        func.lower(User.nome_completo).contains(search_term),
                        func.lower(User.email).contains(search_term),
                        func.lower(User.cargo).contains(search_term),
                        func.lower(User.departamento).contains(search_term),
                    )
                )

            if active_only:
                query = query.filter(User.ativo is True)

            # Total de registros (antes da paginação)
            total = query.count()

            # Aplicar ordenação
            sort_column = getattr(User, sort_by, User.created_at)
            if sort_order.lower() == "desc":
                query = query.order_by(desc(sort_column))
            else:
                query = query.order_by(sort_column)

            # Aplicar paginação
            offset = (page - 1) * limit
            users = query.offset(offset).limit(limit).all()

            # Calcular metadata da paginação
            total_pages = (total + limit - 1) // limit

            return {
                "users": [self._format_user_data(user) for user in users],
                "pagination": {
                    "current_page": page,
                    "total_pages": total_pages,
                    "total_items": total,
                    "items_per_page": limit,
                    "has_next": page < total_pages,
                    "has_previous": page > 1,
                },
                "filters": {
                    "search": search,
                    "active_only": active_only,
                    "sort_by": sort_by,
                    "sort_order": sort_order,
                },
            }

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao listar usuários: {str(e)}",
            )

    def get_user_details(self, user_id: UUID) -> Dict:
        """
        Obtém detalhes completos de um usuário.

        Args:
            user_id: ID do usuário

        Returns:
            Dados completos do usuário
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuário não encontrado",
                )

            return self._format_user_data(user, include_security=True)

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao obter dados do usuário: {str(e)}",
            )

    def create_user(
        self, user_data: Dict, send_welcome_email: bool = True
    ) -> User:
        """
        Cria um novo usuário (apenas administradores).

        Args:
            user_data: Dados do novo usuário
            send_welcome_email: Enviar email de boas-vindas

        Returns:
            Usuário criado
        """
        try:
            # Verificar se email já existe
            existing_user = (
                self.db.query(User)
                .filter(User.email == user_data["email"])
                .first()
            )
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email já está em uso por outro usuário",
                )

            # Gerar senha temporária se não fornecida
            temporary_password = user_data.get(
                "password", self._generate_temp_password()
            )

            # Criar usuário
            user = User(
                nome_completo=user_data["nome_completo"],
                email=user_data["email"],
                telefone=user_data.get("telefone"),
                cargo=user_data.get("cargo"),
                departamento=user_data.get("departamento"),
                admin=user_data.get("admin", False),
                ativo=user_data.get("ativo", True),
                email_verificado=user_data.get("email_verificado", False),
                primeiro_acesso=True,
                created_by=self.current_admin.id,
            )

            # Definir senha
            user.set_password(temporary_password)

            # Salvar no banco
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)

            # Enviar email de boas-vindas
            if send_welcome_email:
                try:
                    email_service = EmailService()
                    email_service.send_welcome_email(
                        user=user, temporary_password=temporary_password
                    )
                except Exception as email_error:
                    print(
                        f"Erro ao enviar email de boas-vindas: {email_error}"
                    )

            return user

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao criar usuário: {str(e)}",
            )

    def update_user(self, user_id: UUID, update_data: Dict) -> User:
        """
        Atualiza dados de um usuário.

        Args:
            user_id: ID do usuário
            update_data: Dados para atualização

        Returns:
            Usuário atualizado
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuário não encontrado",
                )

            # Não permitir que admin se desative
            if (
                user.id == self.current_admin.id
                and update_data.get("ativo") is False
            ):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Administrador não pode desativar a própria conta",
                )

            # Campos permitidos para atualização
            allowed_fields = {
                "nome_completo",
                "telefone",
                "cargo",
                "departamento",
                "admin",
                "ativo",
                "email_verificado",
            }

            # Aplicar atualizações
            for field, value in update_data.items():
                if field in allowed_fields and hasattr(user, field):
                    setattr(user, field, value)

            user.updated_at = datetime.utcnow()

            self.db.commit()
            self.db.refresh(user)

            return user

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao atualizar usuário: {str(e)}",
            )

    def reset_user_password(
        self, user_id: UUID, send_email: bool = True
    ) -> Dict[str, str]:
        """
        Reseta a senha de um usuário.

        Args:
            user_id: ID do usuário
            send_email: Enviar email com nova senha

        Returns:
            Dict com resultado da operação
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuário não encontrado",
                )

            # Gerar nova senha temporária
            temp_password = self._generate_temp_password()

            # Atualizar senha
            user.set_password(temp_password)
            user.primeiro_acesso = True
            user.unlock_account()  # Desbloquear conta se estava bloqueada

            self.db.commit()

            # Enviar email com nova senha
            if send_email:
                try:
                    email_service = EmailService()
                    # Usar template de reset para nova senha
                    reset_token = user.generate_reset_token()
                    self.db.commit()

                    email_service.send_password_reset_email(
                        user=user,
                        reset_token=reset_token,
                        reset_url="https://localhost:3000/reset-password",
                    )
                    return {
                        "message": "Senha resetada. Email enviado ao usuário."
                    }
                except Exception:
                    return {
                        "message": "Senha resetada, mas falha no envio "
                        "do email.",
                        "temporary_password": temp_password,
                    }

            return {"temporary_password": temp_password}

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao resetar senha: {str(e)}",
            )

    def toggle_user_status(self, user_id: UUID) -> User:
        """
        Ativa/desativa um usuário.

        Args:
            user_id: ID do usuário

        Returns:
            Usuário atualizado
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuário não encontrado",
                )

            # Não permitir desativar o próprio usuário
            if user.id == self.current_admin.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Não é possível desativar a própria conta",
                )

            # Alternar status
            user.ativo = not user.ativo
            user.updated_at = datetime.utcnow()

            self.db.commit()
            self.db.refresh(user)

            return user

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao alterar status do usuário: {str(e)}",
            )

    def get_user_statistics(self) -> Dict:
        """
        Obtém estatísticas gerais dos usuários.

        Returns:
            Estatísticas dos usuários
        """
        try:
            total_users = self.db.query(User).count()
            active_users = (
                self.db.query(User).filter(User.ativo is True).count()
            )
            admin_users = (
                self.db.query(User).filter(User.admin is True).count()
            )
            locked_users = (
                self.db.query(User)
                .filter(User.conta_bloqueada_ate > datetime.utcnow())
                .count()
            )

            # Usuários criados nos últimos 30 dias
            thirty_days_ago = datetime.utcnow().replace(
                day=datetime.utcnow().day - 30
            )
            new_users = (
                self.db.query(User)
                .filter(User.created_at >= thirty_days_ago)
                .count()
            )

            return {
                "total_users": total_users,
                "active_users": active_users,
                "inactive_users": total_users - active_users,
                "admin_users": admin_users,
                "locked_users": locked_users,
                "new_users_last_30_days": new_users,
                "activation_rate": (
                    round((active_users / total_users) * 100, 2)
                    if total_users > 0
                    else 0
                ),
            }

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao obter estatísticas: {str(e)}",
            )

    def bulk_update_users(
        self, user_ids: List[UUID], update_data: Dict
    ) -> Dict[str, int]:
        """
        Atualiza múltiplos usuários em lote.

        Args:
            user_ids: Lista de IDs dos usuários
            update_data: Dados para atualização

        Returns:
            Resultado da operação em lote
        """
        try:
            # Filtrar para não incluir o próprio admin
            filtered_ids = [
                uid for uid in user_ids if uid != self.current_admin.id
            ]

            # Campos permitidos
            allowed_fields = {"ativo", "admin", "cargo", "departamento"}
            clean_data = {
                k: v for k, v in update_data.items() if k in allowed_fields
            }

            if not clean_data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Nenhum campo válido fornecido para atualização",
                )

            # Atualizar usuários
            updated_count = (
                self.db.query(User)
                .filter(User.id.in_(filtered_ids))
                .update(clean_data, synchronize_session=False)
            )

            self.db.commit()

            return {
                "updated_count": updated_count,
                "skipped_count": len(user_ids) - len(filtered_ids),
            }

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro na atualização em lote: {str(e)}",
            )

    def _format_user_data(
        self, user: User, include_security: bool = False
    ) -> Dict:
        """
        Formata dados do usuário para resposta.

        Args:
            user: Usuário
            include_security: Incluir informações de segurança

        Returns:
            Dados formatados
        """
        data = {
            "id": str(user.id),
            "nome_completo": user.nome_completo,
            "email": user.email,
            "telefone": user.telefone,
            "cargo": user.cargo,
            "departamento": user.departamento,
            "admin": user.admin,
            "ativo": user.ativo,
            "email_verificado": user.email_verificado,
            "primeiro_acesso": user.primeiro_acesso,
            "created_at": (
                user.created_at.isoformat() if user.created_at else None
            ),
            "updated_at": (
                user.updated_at.isoformat() if user.updated_at else None
            ),
            "ultimo_login": (
                user.ultimo_login.isoformat() if user.ultimo_login else None
            ),
        }

        if include_security:
            data.update(
                {
                    "tentativas_login_falho": user.tentativas_login_falho,
                    "conta_bloqueada_ate": (
                        user.conta_bloqueada_ate.isoformat()
                        if user.conta_bloqueada_ate
                        else None
                    ),
                    "is_locked": user.is_locked(),
                    "security_info": user.get_security_info(),
                }
            )

        return data

    def _generate_temp_password(self) -> str:
        """
        Gera uma senha temporária segura.

        Returns:
            Senha temporária
        """
        import secrets
        import string

        # Gerar senha com letras, números e símbolos
        chars = string.ascii_letters + string.digits + "!@#$%&*"
        password = "".join(secrets.choice(chars) for _ in range(12))

        return password

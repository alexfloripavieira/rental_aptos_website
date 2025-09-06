import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List, Optional

from fastapi import HTTPException, status
from jinja2 import Environment, FileSystemLoader
from sqlalchemy.orm import Session

from app.models.user import User


class EmailService:
    """
    Serviço de email para envio de notificações e recuperação de senha.
    """

    def __init__(
        self,
        smtp_server: str = "smtp.gmail.com",
        smtp_port: int = 587,
        smtp_username: str = "",
        smtp_password: str = "",
        from_email: str = "",
        from_name: str = "Sistema de Locação",
    ):
        """
        Inicializa o serviço de email.

        Args:
            smtp_server: Servidor SMTP
            smtp_port: Porta SMTP
            smtp_username: Usuário SMTP
            smtp_password: Senha SMTP
            from_email: Email remetente
            from_name: Nome do remetente
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.from_email = from_email
        self.from_name = from_name

        # Configurar Jinja2 para templates
        self.jinja_env = Environment(
            loader=FileSystemLoader("app/templates/email"), autoescape=True
        )

    def _create_smtp_connection(self):
        """Cria conexão SMTP segura."""
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_username, self.smtp_password)
            return server
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro na conexão SMTP: {str(e)}",
            )

    def _render_template(self, template_name: str, context: Dict) -> str:
        """
        Renderiza template de email com contexto.

        Args:
            template_name: Nome do template
            context: Dados para o template

        Returns:
            HTML renderizado
        """
        try:
            template = self.jinja_env.get_template(template_name)
            return template.render(**context)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Erro ao renderizar template: {str(e)}",
            )

    def send_email(
        self,
        to_email: str,
        subject: str,
        html_content: str,
        text_content: Optional[str] = None,
        attachments: Optional[List[str]] = None,
    ) -> bool:
        """
        Envia email usando SMTP.

        Args:
            to_email: Destinatário
            subject: Assunto
            html_content: Conteúdo HTML
            text_content: Conteúdo texto simples (opcional)
            attachments: Lista de arquivos anexos (opcional)

        Returns:
            True se enviado com sucesso
        """
        try:
            # Criar mensagem
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"{self.from_name} <{self.from_email}>"
            msg["To"] = to_email
            msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")

            # Adicionar conteúdo texto
            if text_content:
                part1 = MIMEText(text_content, "plain", "utf-8")
                msg.attach(part1)

            # Adicionar conteúdo HTML
            part2 = MIMEText(html_content, "html", "utf-8")
            msg.attach(part2)

            # TODO: Implementar anexos se necessário

            # Enviar email
            with self._create_smtp_connection() as server:
                server.send_message(msg)

            print(f"Email enviado com sucesso para {to_email}: {subject}")
            return True

        except Exception as e:
            print(f"Erro ao enviar email para {to_email}: {str(e)}")
            return False

    def send_password_reset_email(
        self, user: User, reset_token: str, reset_url: str
    ) -> bool:
        """
        Envia email de recuperação de senha.

        Args:
            user: Usuário
            reset_token: Token de reset
            reset_url: URL base para reset

        Returns:
            True se enviado com sucesso
        """
        try:
            # URL completa para reset
            full_reset_url = f"{reset_url}?token={reset_token}"

            # Contexto para o template
            context = {
                "user_name": user.nome_completo,
                "user_email": user.email,
                "reset_url": full_reset_url,
                "reset_token": reset_token,
                "valid_hours": 24,
                "company_name": "Sistema de Locação",
                "support_email": self.from_email,
                "current_year": datetime.now().year,
            }

            # Renderizar template
            html_content = self._render_template("password_reset.html", context)
            text_content = self._render_template("password_reset.txt", context)

            # Enviar email
            return self.send_email(
                to_email=user.email,
                subject="Recuperação de Senha - Sistema de Locação",
                html_content=html_content,
                text_content=text_content,
            )

        except Exception as e:
            print(f"Erro ao enviar email de reset para {user.email}: {e}")
            return False

    def send_welcome_email(
        self, user: User, temporary_password: Optional[str] = None
    ) -> bool:
        """
        Envia email de boas-vindas para novo usuário.

        Args:
            user: Usuário
            temporary_password: Senha temporária (opcional)

        Returns:
            True se enviado com sucesso
        """
        try:
            context = {
                "user_name": user.nome_completo,
                "user_email": user.email,
                "temporary_password": temporary_password,
                "login_url": "https://seudominio.com/login",
                "company_name": "Sistema de Locação",
                "support_email": self.from_email,
                "current_year": datetime.now().year,
            }

            html_content = self._render_template("welcome.html", context)
            text_content = self._render_template("welcome.txt", context)

            return self.send_email(
                to_email=user.email,
                subject="Bem-vindo ao Sistema de Locação!",
                html_content=html_content,
                text_content=text_content,
            )

        except Exception as e:
            msg = f"Erro ao enviar email de boas-vindas para {user.email}: {e}"
            print(msg)
            return False

    def send_account_locked_email(self, user: User, unlock_time: datetime) -> bool:
        """
        Envia email de notificação de conta bloqueada.

        Args:
            user: Usuário
            unlock_time: Horário de desbloqueio

        Returns:
            True se enviado com sucesso
        """
        try:
            context = {
                "user_name": user.nome_completo,
                "user_email": user.email,
                "unlock_time": unlock_time.strftime("%d/%m/%Y às %H:%M"),
                "failed_attempts": user.tentativas_login_falho,
                "company_name": "Sistema de Locação",
                "support_email": self.from_email,
                "current_year": datetime.now().year,
            }

            html_content = self._render_template("account_locked.html", context)
            text_content = self._render_template("account_locked.txt", context)

            return self.send_email(
                to_email=user.email,
                subject="Conta Bloqueada - Sistema de Locação",
                html_content=html_content,
                text_content=text_content,
            )

        except Exception as e:
            print(f"Erro ao enviar email de bloqueio para {user.email}: {e}")
            return False

    def send_contract_notification(
        self, user: User, contract_data: Dict, notification_type: str
    ) -> bool:
        """
        Envia notificações relacionadas a contratos.

        Args:
            user: Usuário
            contract_data: Dados do contrato
            notification_type: Tipo de notificação

        Returns:
            True se enviado com sucesso
        """
        try:
            # Mapear tipos de notificação
            type_mapping = {
                "created": ("Novo Contrato Criado", "contract_created.html"),
                "renewed": ("Contrato Renovado", "contract_renewed.html"),
                "cancelled": ("Contrato Cancelado", "contract_cancelled.html"),
                "expiring": (
                    "Contrato Próximo ao Vencimento",
                    "contract_expiring.html",
                ),
                "expired": ("Contrato Vencido", "contract_expired.html"),
            }

            if notification_type not in type_mapping:
                msg = f"Tipo de notificação inválido: {notification_type}"
                raise ValueError(msg)

            subject, template_name = type_mapping[notification_type]

            context = {
                "user_name": user.nome_completo,
                "contract_data": contract_data,
                "notification_type": notification_type,
                "company_name": "Sistema de Locação",
                "support_email": self.from_email,
                "current_year": datetime.now().year,
            }

            html_content = self._render_template(template_name, context)
            text_template = template_name.replace(".html", ".txt")
            text_content = self._render_template(text_template, context)

            return self.send_email(
                to_email=user.email,
                subject=f"{subject} - Sistema de Locação",
                html_content=html_content,
                text_content=text_content,
            )

        except Exception as e:
            msg = f"Erro ao enviar notificação de contrato: {user.email}: {e}"
            print(msg)
            return False

    def send_bulk_email(
        self,
        recipients: List[str],
        subject: str,
        template_name: str,
        context: Dict,
    ) -> Dict[str, bool]:
        """
        Envia email em massa para múltiplos destinatários.

        Args:
            recipients: Lista de emails
            subject: Assunto
            template_name: Nome do template
            context: Contexto para o template

        Returns:
            Dict com resultado para cada destinatário
        """
        results = {}

        try:
            # Renderizar templates uma vez
            html_template = template_name + ".html"
            text_template = template_name + ".txt"
            html_content = self._render_template(html_template, context)
            text_content = self._render_template(text_template, context)

            # Enviar para cada destinatário
            for email in recipients:
                try:
                    success = self.send_email(
                        to_email=email,
                        subject=subject,
                        html_content=html_content,
                        text_content=text_content,
                    )
                    results[email] = success
                except Exception as e:
                    print(f"Erro ao enviar email para {email}: {str(e)}")
                    results[email] = False

            return results

        except Exception as e:
            print(f"Erro no envio em massa: {str(e)}")
            return {email: False for email in recipients}

    def test_email_connection(self) -> bool:
        """
        Testa a conexão SMTP.

        Returns:
            True se conexão bem-sucedida
        """
        try:
            with self._create_smtp_connection():
                print("Conexão SMTP testada com sucesso")
                return True
        except Exception as e:
            print(f"Erro na conexão SMTP: {str(e)}")
            return False

    def get_email_stats(self, db: Session, days: int = 30) -> Dict:
        """
        Obtém estatísticas de emails enviados.

        Args:
            db: Sessão do banco
            days: Número de dias para estatísticas

        Returns:
            Estatísticas de email
        """
        # TODO: Implementar tabela de logs de email
        # Por enquanto, retornar mock
        return {
            "total_sent": 0,
            "success_rate": 0.0,
            "failed_count": 0,
            "period_days": days,
            "last_sent": None,
        }

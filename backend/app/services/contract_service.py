import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from fastapi import HTTPException
from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from app.models.contract import Contract
from app.models.property import Property

logger = logging.getLogger(__name__)


class ContractService:
    """
    Serviço para gerenciamento de contratos de locação.
    Implementa todas as operações CRUD e lógicas de negócio para contratos.
    """

    def __init__(self, db: Session):
        self.db = db

    def create_contract(self, contract_data: Dict[str, Any]) -> Contract:
        """
        Cria um novo contrato de locação

        Args:
            contract_data: Dados do contrato

        Returns:
            Contract: Contrato criado

        Raises:
            HTTPException: Se houver erro na validação ou criação
        """
        try:
            # Validar dados obrigatórios
            self._validate_contract_data(contract_data)

            # Verificar se o apartamento existe e está disponível
            apartamento_id = contract_data.get("apartamento_id")
            property_obj = self.db.query(Property).filter(Property.id == apartamento_id).first()
            if not property_obj:
                raise HTTPException(status_code=404, detail="Propriedade não encontrada")

            if not property_obj.disponivel:
                raise HTTPException(status_code=400, detail="Propriedade não está disponível para locação")

            # Verificar se não há contrato ativo para esta propriedade
            if self._has_active_contract(apartamento_id):
                raise HTTPException(status_code=400, detail="Já existe um contrato ativo para esta propriedade")

            # Gerar número do contrato se não fornecido
            if not contract_data.get("numero_contrato"):
                contract_data["numero_contrato"] = self._generate_contract_number()

            # Validar datas
            self._validate_contract_dates(contract_data)

            # Criar instância do contrato
            contract = Contract(**contract_data)

            # Adicionar ao histórico
            contract.adicionar_historico(
                acao="Contrato criado",
                usuario_id=contract_data.get("created_by"),
                detalhes={"status_inicial": contract.status},
            )

            # Salvar no banco
            self.db.add(contract)
            self.db.commit()
            self.db.refresh(contract)

            # Marcar propriedade como indisponível se contrato for ativo
            if contract.status in ["ativo", "assinado"]:
                property_obj.disponivel = False
                self.db.commit()

            logger.info(f"Contrato criado com sucesso: {contract.numero_contrato}")
            return contract

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Erro ao criar contrato: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao criar contrato: {str(e)}")

    def get_contract_by_id(self, contract_id: uuid.UUID) -> Optional[Contract]:
        """
        Busca contrato por ID

        Args:
            contract_id: ID do contrato

        Returns:
            Contract: Contrato encontrado ou None
        """
        return self.db.query(Contract).filter(Contract.id == contract_id).first()

    def get_contract_by_number(self, numero_contrato: str) -> Optional[Contract]:
        """
        Busca contrato por número

        Args:
            numero_contrato: Número do contrato

        Returns:
            Contract: Contrato encontrado ou None
        """
        return self.db.query(Contract).filter(Contract.numero_contrato == numero_contrato).first()

    def list_contracts(
        self,
        skip: int = 0,
        limit: int = 100,
        status_filter: Optional[str] = None,
        property_id: Optional[uuid.UUID] = None,
        expiring_soon: bool = False,
    ) -> List[Contract]:
        """
        Lista contratos com filtros opcionais

        Args:
            skip: Número de registros para pular
            limit: Limite de registros
            status_filter: Filtro por status
            property_id: Filtro por propriedade
            expiring_soon: Se deve buscar apenas contratos vencendo em breve

        Returns:
            List[Contract]: Lista de contratos
        """
        query = self.db.query(Contract)

        # Aplicar filtros
        if status_filter:
            query = query.filter(Contract.status == status_filter)

        if property_id:
            query = query.filter(Contract.apartamento_id == property_id)

        if expiring_soon:
            # Contratos que vencem nos próximos 60 dias
            sixty_days_later = datetime.now() + timedelta(days=60)
            query = query.filter(
                and_(
                    Contract.data_fim <= sixty_days_later,
                    Contract.data_fim >= datetime.now(),
                    Contract.status == "ativo",
                )
            )

        # Ordenar por data de criação (mais recentes primeiro)
        query = query.order_by(Contract.created_at.desc())

        return query.offset(skip).limit(limit).all()

    def update_contract(self, contract_id: uuid.UUID, update_data: Dict[str, Any]) -> Contract:
        """
        Atualiza um contrato existente

        Args:
            contract_id: ID do contrato
            update_data: Dados para atualização

        Returns:
            Contract: Contrato atualizado

        Raises:
            HTTPException: Se contrato não encontrado ou erro na validação
        """
        try:
            contract = self.get_contract_by_id(contract_id)
            if not contract:
                raise HTTPException(status_code=404, detail="Contrato não encontrado")

            # Verificar se contrato pode ser alterado
            if not self._can_be_modified(contract):
                raise HTTPException(status_code=400, detail="Contrato não pode ser modificado no status atual")

            # Armazenar dados originais para histórico
            original_data = {
                "status": contract.status,
                "valor_aluguel": contract.valor_aluguel,
                "data_fim": contract.data_fim,
            }

            # Validar alterações específicas
            if "data_fim" in update_data or "data_inicio" in update_data:
                merged_data = {**contract.__dict__, **update_data}
                self._validate_contract_dates(merged_data)

            # Aplicar atualizações
            for key, value in update_data.items():
                if hasattr(contract, key):
                    setattr(contract, key, value)

            # Adicionar ao histórico
            changes = {k: v for k, v in update_data.items() if k in original_data and original_data[k] != v}
            if changes:
                contract.adicionar_historico(
                    acao="Contrato atualizado",
                    usuario_id=update_data.get("updated_by"),
                    detalhes={"alteracoes": changes, "dados_anteriores": original_data},
                )

            self.db.commit()
            self.db.refresh(contract)

            logger.info(f"Contrato {contract.numero_contrato} atualizado com sucesso")
            return contract

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Erro ao atualizar contrato {contract_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao atualizar contrato: {str(e)}")

    def change_contract_status(
        self, contract_id: uuid.UUID, new_status: str, user_id: Optional[str] = None
    ) -> Contract:
        """
        Altera status do contrato

        Args:
            contract_id: ID do contrato
            new_status: Novo status
            user_id: ID do usuário que está alterando

        Returns:
            Contract: Contrato com status alterado

        Raises:
            HTTPException: Se transição inválida ou erro
        """
        try:
            contract = self.get_contract_by_id(contract_id)
            if not contract:
                raise HTTPException(status_code=404, detail="Contrato não encontrado")

            # Validar transição de status
            if not self._is_valid_status_transition(contract.status, new_status):
                raise HTTPException(
                    status_code=400, detail=f"Transição inválida de '{contract.status}' para '{new_status}'"
                )

            old_status = contract.status
            contract.status = new_status

            # Atualizar disponibilidade da propriedade baseado no novo status
            self._update_property_availability(contract, new_status)

            # Adicionar ao histórico
            contract.adicionar_historico(
                acao=f"Status alterado para {new_status}",
                usuario_id=user_id,
                detalhes={"status_anterior": old_status, "status_novo": new_status},
            )

            self.db.commit()
            self.db.refresh(contract)

            logger.info(f"Status do contrato {contract.numero_contrato} alterado de '{old_status}' para '{new_status}'")
            return contract

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Erro ao alterar status do contrato {contract_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao alterar status: {str(e)}")

    def cancel_contract(self, contract_id: uuid.UUID, reason: str, user_id: Optional[str] = None) -> Contract:
        """
        Cancela um contrato

        Args:
            contract_id: ID do contrato
            reason: Motivo do cancelamento
            user_id: ID do usuário

        Returns:
            Contract: Contrato cancelado
        """
        try:
            contract = self.get_contract_by_id(contract_id)
            if not contract:
                raise HTTPException(status_code=404, detail="Contrato não encontrado")

            if not contract.pode_ser_cancelado():
                raise HTTPException(status_code=400, detail="Contrato não pode ser cancelado no status atual")

            old_status = contract.status
            contract.status = "cancelado"

            # Liberar propriedade
            if contract.apartamento:
                contract.apartamento.disponivel = True

            # Adicionar ao histórico
            contract.adicionar_historico(
                acao="Contrato cancelado",
                usuario_id=user_id,
                detalhes={
                    "status_anterior": old_status,
                    "motivo_cancelamento": reason,
                    "data_cancelamento": datetime.now().isoformat(),
                },
            )

            self.db.commit()
            self.db.refresh(contract)

            logger.info(f"Contrato {contract.numero_contrato} cancelado")
            return contract

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Erro ao cancelar contrato {contract_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao cancelar contrato: {str(e)}")

    def renew_contract(self, contract_id: uuid.UUID, renewal_data: Dict[str, Any]) -> Contract:
        """
        Renova um contrato criando um novo contrato

        Args:
            contract_id: ID do contrato original
            renewal_data: Dados para renovação

        Returns:
            Contract: Novo contrato (renovação)
        """
        try:
            original_contract = self.get_contract_by_id(contract_id)
            if not original_contract:
                raise HTTPException(status_code=404, detail="Contrato original não encontrado")

            if not original_contract.pode_ser_renovado():
                raise HTTPException(status_code=400, detail="Contrato não pode ser renovado")

            # Preparar dados para novo contrato
            new_contract_data = {
                "apartamento_id": original_contract.apartamento_id,
                "locatario_dados": original_contract.locatario_dados,
                "valor_aluguel": renewal_data.get("valor_aluguel", original_contract.valor_aluguel),
                "valor_caucao": renewal_data.get("valor_caucao", original_contract.valor_caucao),
                "valor_condominio": renewal_data.get("valor_condominio", original_contract.valor_condominio),
                "valor_iptu": renewal_data.get("valor_iptu", original_contract.valor_iptu),
                "dia_vencimento": renewal_data.get("dia_vencimento", original_contract.dia_vencimento),
                "data_inicio": renewal_data.get("data_inicio", original_contract.data_fim + timedelta(days=1)),
                "data_fim": renewal_data["data_fim"],  # Obrigatório para renovação
                "status": "rascunho",
                "renovacao_automatica": renewal_data.get(
                    "renovacao_automatica", original_contract.renovacao_automatica
                ),
                "clausulas_especiais": renewal_data.get("clausulas_especiais", original_contract.clausulas_especiais),
                "observacoes": f"Renovação do contrato {original_contract.numero_contrato}",
                "created_by": renewal_data.get("created_by"),
            }

            # Criar novo contrato
            new_contract = self.create_contract(new_contract_data)

            # Finalizar contrato original
            original_contract.status = "finalizado"
            original_contract.adicionar_historico(
                acao="Contrato finalizado por renovação",
                usuario_id=renewal_data.get("created_by"),
                detalhes={
                    "novo_contrato_id": str(new_contract.id),
                    "novo_contrato_numero": new_contract.numero_contrato,
                },
            )

            # Adicionar referência no novo contrato
            new_contract.adicionar_historico(
                acao="Contrato criado por renovação",
                usuario_id=renewal_data.get("created_by"),
                detalhes={
                    "contrato_original_id": str(original_contract.id),
                    "contrato_original_numero": original_contract.numero_contrato,
                },
            )

            self.db.commit()
            self.db.refresh(new_contract)

            logger.info(
                f"Contrato {original_contract.numero_contrato} renovado. Novo contrato: {new_contract.numero_contrato}"
            )
            return new_contract

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Erro ao renovar contrato {contract_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao renovar contrato: {str(e)}")

    def get_contracts_expiring_soon(self, days_ahead: int = 60) -> List[Contract]:
        """
        Busca contratos que vencem em breve

        Args:
            days_ahead: Número de dias à frente para considerar

        Returns:
            List[Contract]: Contratos vencendo
        """
        cutoff_date = datetime.now() + timedelta(days=days_ahead)

        return (
            self.db.query(Contract)
            .filter(
                and_(Contract.data_fim <= cutoff_date, Contract.data_fim >= datetime.now(), Contract.status == "ativo")
            )
            .order_by(Contract.data_fim)
            .all()
        )

    def get_contract_statistics(self) -> Dict[str, Any]:
        """
        Retorna estatísticas dos contratos

        Returns:
            Dict: Estatísticas diversas
        """
        try:
            stats = {}

            # Contagem por status
            status_counts = self.db.query(Contract.status, func.count(Contract.id)).group_by(Contract.status).all()

            stats["por_status"] = {status: count for status, count in status_counts}

            # Total de contratos
            stats["total_contratos"] = self.db.query(Contract).count()

            # Contratos ativos
            stats["contratos_ativos"] = self.db.query(Contract).filter(Contract.status == "ativo").count()

            # Contratos vencendo (próximos 30 dias)
            thirty_days_later = datetime.now() + timedelta(days=30)
            stats["vencendo_30_dias"] = (
                self.db.query(Contract)
                .filter(
                    and_(
                        Contract.data_fim <= thirty_days_later,
                        Contract.data_fim >= datetime.now(),
                        Contract.status == "ativo",
                    )
                )
                .count()
            )

            # Valor total mensal de aluguéis ativos
            total_mensal = (
                self.db.query(func.sum(Contract.valor_aluguel)).filter(Contract.status == "ativo").scalar() or 0
            )

            stats["valor_total_mensal"] = float(total_mensal)

            # Duração média dos contratos (em meses)
            avg_duration = (
                self.db.query(
                    func.avg(func.extract("epoch", Contract.data_fim - Contract.data_inicio) / (30 * 24 * 3600))
                )
                .filter(Contract.data_fim.is_not(None))
                .scalar()
                or 0
            )

            stats["duracao_media_meses"] = round(float(avg_duration), 1)

            return stats

        except Exception as e:
            logger.error(f"Erro ao calcular estatísticas: {str(e)}")
            return {}

    def delete_contract(self, contract_id: uuid.UUID) -> bool:
        """
        Remove um contrato (apenas se for rascunho)

        Args:
            contract_id: ID do contrato

        Returns:
            bool: True se removido com sucesso

        Raises:
            HTTPException: Se não pode ser removido
        """
        try:
            contract = self.get_contract_by_id(contract_id)
            if not contract:
                raise HTTPException(status_code=404, detail="Contrato não encontrado")

            if contract.status != "rascunho":
                raise HTTPException(status_code=400, detail="Apenas contratos em rascunho podem ser removidos")

            self.db.delete(contract)
            self.db.commit()

            logger.info(f"Contrato {contract.numero_contrato} removido")
            return True

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Erro ao remover contrato {contract_id}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Erro ao remover contrato: {str(e)}")

    # Métodos auxiliares privados

    def _validate_contract_data(self, contract_data: Dict[str, Any]) -> None:
        """Valida dados obrigatórios do contrato"""
        required_fields = [
            "apartamento_id",
            "locatario_dados",
            "valor_aluguel",
            "valor_caucao",
            "data_inicio",
            "data_fim",
            "dia_vencimento",
        ]

        missing_fields = [field for field in required_fields if not contract_data.get(field)]
        if missing_fields:
            raise HTTPException(status_code=400, detail=f"Campos obrigatórios ausentes: {', '.join(missing_fields)}")

        # Validar dados do locatário
        locatario_dados = contract_data.get("locatario_dados", {})
        if not isinstance(locatario_dados, dict) or not locatario_dados.get("locatario"):
            raise HTTPException(status_code=400, detail="Dados do locatário são obrigatórios")

        locatario = locatario_dados.get("locatario", {})
        required_tenant_fields = ["nome_completo", "cpf", "email", "telefone"]
        missing_tenant_fields = [field for field in required_tenant_fields if not locatario.get(field)]

        if missing_tenant_fields:
            raise HTTPException(
                status_code=400, detail=f"Campos obrigatórios do locatário ausentes: {', '.join(missing_tenant_fields)}"
            )

    def _validate_contract_dates(self, contract_data: Dict[str, Any]) -> None:
        """Valida datas do contrato"""
        data_inicio = contract_data.get("data_inicio")
        data_fim = contract_data.get("data_fim")

        if isinstance(data_inicio, str):
            data_inicio = datetime.fromisoformat(data_inicio.replace("Z", "+00:00"))
        if isinstance(data_fim, str):
            data_fim = datetime.fromisoformat(data_fim.replace("Z", "+00:00"))

        if data_inicio >= data_fim:
            raise HTTPException(status_code=400, detail="Data de início deve ser anterior à data de fim")

        # Contrato deve ter duração mínima de 30 dias
        if (data_fim - data_inicio).days < 30:
            raise HTTPException(status_code=400, detail="Contrato deve ter duração mínima de 30 dias")

    def _has_active_contract(self, apartamento_id: uuid.UUID) -> bool:
        """Verifica se propriedade tem contrato ativo"""
        return (
            self.db.query(Contract)
            .filter(
                and_(
                    Contract.apartamento_id == apartamento_id,
                    Contract.status.in_(["ativo", "assinado"]),
                    Contract.data_fim >= datetime.now(),
                )
            )
            .first()
            is not None
        )

    def _generate_contract_number(self) -> str:
        """Gera número único para o contrato"""
        year = datetime.now().year

        # Contar contratos do ano atual
        count = self.db.query(Contract).filter(Contract.numero_contrato.like(f"CTR-{year}-%")).count()

        next_number = count + 1
        return f"CTR-{year}-{next_number:03d}"

    def _can_be_modified(self, contract: Contract) -> bool:
        """Verifica se contrato pode ser modificado"""
        return contract.status in ["rascunho", "gerado", "assinado"]

    def _is_valid_status_transition(self, current_status: str, new_status: str) -> bool:
        """Valida transição de status"""
        valid_transitions = {
            "rascunho": ["gerado", "cancelado"],
            "gerado": ["assinado", "cancelado"],
            "assinado": ["ativo", "cancelado"],
            "ativo": ["finalizado", "cancelado"],
            "cancelado": [],  # Status final
            "finalizado": [],  # Status final
        }

        return new_status in valid_transitions.get(current_status, [])

    def _update_property_availability(self, contract: Contract, new_status: str) -> None:
        """Atualiza disponibilidade da propriedade baseado no status"""
        if contract.apartamento:
            if new_status in ["ativo", "assinado"]:
                contract.apartamento.disponivel = False
            elif new_status in ["cancelado", "finalizado"]:
                contract.apartamento.disponivel = True

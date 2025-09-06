from sqlalchemy import Column, String, Float, Integer, Boolean, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import BaseModel, UUID

class Contract(BaseModel):
    """
    Modelo para contratos de locação.
    Armazena todos os dados do contrato, incluindo informações do locatário em formato JSON.
    """
    __tablename__ = "contratos"

    # Identificação única do contrato
    numero_contrato = Column(
        String(50), 
        unique=True, 
        nullable=False,
        index=True,
        comment="Número único do contrato (ex: CTR-2025-001)"
    )
    
    # Relacionamento com o apartamento
    apartamento_id = Column(
        UUID(), 
        ForeignKey("apartamentos.id"),
        nullable=False,
        index=True,
        comment="ID do apartamento sendo locado"
    )
    
    # Dados completos do locatário armazenados como JSONB
    # Permite flexibilidade para diferentes tipos de locatários
    locatario_dados = Column(
        JSON, 
        nullable=False,
        comment="Dados completos do locatário em formato JSON"
    )
    
    # Período de vigência do contrato
    data_inicio = Column(
        DateTime(timezone=True), 
        nullable=False,
        comment="Data de início da locação"
    )
    data_fim = Column(
        DateTime(timezone=True), 
        nullable=False,
        comment="Data de fim da locação"
    )
    data_assinatura = Column(
        DateTime(timezone=True),
        comment="Data em que o contrato foi assinado"
    )
    
    # Valores financeiros
    valor_aluguel = Column(
        Float, 
        nullable=False,
        comment="Valor mensal do aluguel em R$"
    )
    valor_caucao = Column(
        Float, 
        nullable=False,
        comment="Valor da caução em R$"
    )
    valor_condominio = Column(
        Float,
        comment="Valor do condomínio (se aplicável)"
    )
    valor_iptu = Column(
        Float,
        comment="Valor do IPTU mensal"
    )
    dia_vencimento = Column(
        Integer, 
        nullable=False,
        comment="Dia do mês para vencimento do aluguel"
    )
    
    # Status e controle do contrato
    status = Column(
        String(50), 
        default="rascunho", 
        nullable=False,
        index=True,
        comment="Status atual: rascunho, gerado, assinado, ativo, cancelado, finalizado"
    )
    
    # Documentos e arquivos
    pdf_path = Column(
        String(500),
        comment="Caminho para o PDF do contrato"
    )
    pdf_assinado_path = Column(
        String(500),
        comment="Caminho para o PDF assinado"
    )
    hash_documento = Column(
        String(255),
        comment="Hash do documento para verificação de integridade"
    )
    assinado_digitalmente = Column(
        Boolean, 
        default=False,
        comment="Se foi assinado digitalmente"
    )
    
    # Termos e condições especiais
    observacoes = Column(
        Text,
        comment="Observações gerais sobre o contrato"
    )
    clausulas_especiais = Column(
        Text,
        comment="Cláusulas especiais adicionais"
    )
    condicoes_especiais = Column(
        JSON,
        comment="Condições especiais em formato estruturado"
    )
    
    # Histórico e auditoria
    historico_mudancas = Column(
        JSON,
        default=list,
        comment="Histórico de mudanças no contrato"
    )
    
    # Dados para renovação
    renovacao_automatica = Column(
        Boolean, 
        default=False,
        comment="Se permite renovação automática"
    )
    meses_aviso_renovacao = Column(
        Integer, 
        default=2,
        comment="Meses de antecedência para aviso de renovação"
    )
    
    # Relacionamentos
    apartamento = relationship(
        "Property", 
        back_populates="contratos"
    )

    def __repr__(self):
        return f"<Contract(id={self.id}, numero='{self.numero_contrato}', status='{self.status}')>"

    # Propriedades derivadas dos dados do locatário
    @property
    def locatario_nome(self) -> str:
        """Extrai nome completo do locatário dos dados JSON"""
        if not self.locatario_dados:
            return ""
        
        locatario = self.locatario_dados.get('locatario', {})
        return locatario.get('nome_completo', '')

    @property
    def locatario_cpf(self) -> str:
        """Extrai CPF do locatário dos dados JSON"""
        if not self.locatario_dados:
            return ""
        
        locatario = self.locatario_dados.get('locatario', {})
        return locatario.get('cpf', '')

    @property
    def locatario_email(self) -> str:
        """Extrai email do locatário dos dados JSON"""
        if not self.locatario_dados:
            return ""
        
        locatario = self.locatario_dados.get('locatario', {})
        return locatario.get('email', '')

    @property
    def locatario_telefone(self) -> str:
        """Extrai telefone do locatário dos dados JSON"""
        if not self.locatario_dados:
            return ""
        
        locatario = self.locatario_dados.get('locatario', {})
        return locatario.get('telefone', '')

    # Cálculos de datas
    @property
    def duracao_meses(self) -> int:
        """Duração do contrato em meses"""
        if not self.data_inicio or not self.data_fim:
            return 0
        
        delta = self.data_fim - self.data_inicio
        return int(delta.days / 30)  # Aproximação

    @property
    def dias_restantes(self) -> int:
        """Dias restantes até o fim do contrato"""
        if not self.data_fim:
            return 0
        
        hoje = datetime.now().date()
        fim = self.data_fim.date() if hasattr(self.data_fim, 'date') else self.data_fim
        
        if fim > hoje:
            return (fim - hoje).days
        return 0

    @property
    def esta_ativo(self) -> bool:
        """Verifica se o contrato está ativo (dentro do período de vigência)"""
        if self.status not in ['ativo', 'assinado']:
            return False
        
        hoje = datetime.now()
        return (self.data_inicio <= hoje <= self.data_fim)

    @property
    def esta_vencendo(self) -> bool:
        """Verifica se o contrato está próximo do vencimento (< 60 dias)"""
        return 0 < self.dias_restantes <= 60

    @property
    def precisa_renovacao(self) -> bool:
        """Verifica se precisa iniciar processo de renovação"""
        dias_aviso = self.meses_aviso_renovacao * 30
        return 0 < self.dias_restantes <= dias_aviso

    # Valores calculados
    @property
    def valor_total_mensal(self) -> float:
        """Valor total mensal (aluguel + condomínio + IPTU)"""
        total = self.valor_aluguel or 0
        if self.valor_condominio:
            total += self.valor_condominio
        if self.valor_iptu:
            total += self.valor_iptu
        return total

    @property
    def valor_total_contrato(self) -> float:
        """Valor total do contrato (todos os aluguéis)"""
        return self.valor_total_mensal * self.duracao_meses

    # Métodos de negócio
    def gerar_numero_contrato(self) -> str:
        """Gera número único para o contrato"""
        ano = datetime.now().year
        # Implementar lógica de numeração sequencial
        # Por exemplo: CTR-2025-001, CTR-2025-002, etc.
        return f"CTR-{ano}-{str(self.id).split('-')[0].upper()}"

    def adicionar_historico(self, acao: str, usuario_id: str = None, detalhes: dict = None):
        """Adiciona entrada ao histórico de mudanças"""
        if not self.historico_mudancas:
            self.historico_mudancas = []
        
        entrada = {
            'timestamp': datetime.now().isoformat(),
            'acao': acao,
            'usuario_id': usuario_id,
            'detalhes': detalhes or {}
        }
        
        self.historico_mudancas.append(entrada)

    def pode_ser_cancelado(self) -> bool:
        """Verifica se o contrato pode ser cancelado"""
        return self.status in ['rascunho', 'gerado', 'assinado', 'ativo']

    def pode_ser_renovado(self) -> bool:
        """Verifica se o contrato pode ser renovado"""
        return (
            self.status == 'ativo' and 
            self.precisa_renovacao and
            self.renovacao_automatica
        )

    def get_proximos_vencimentos(self, quantidade: int = 12) -> list:
        """Retorna lista com próximos vencimentos de aluguel"""
        if not self.data_inicio:
            return []
        
        vencimentos = []
        data_base = self.data_inicio.replace(day=self.dia_vencimento)
        
        # Se o dia do vencimento já passou no mês de início, começar no próximo mês
        if data_base < self.data_inicio:
            if data_base.month == 12:
                data_base = data_base.replace(year=data_base.year + 1, month=1)
            else:
                data_base = data_base.replace(month=data_base.month + 1)
        
        for i in range(quantidade):
            if data_base > self.data_fim:
                break
            
            vencimentos.append({
                'mes': data_base.strftime('%m/%Y'),
                'data': data_base,
                'valor': self.valor_total_mensal,
                'numero_parcela': i + 1
            })
            
            # Próximo mês
            if data_base.month == 12:
                data_base = data_base.replace(year=data_base.year + 1, month=1)
            else:
                data_base = data_base.replace(month=data_base.month + 1)
        
        return vencimentos

    def get_dados_completos_locatario(self) -> dict:
        """Retorna dados completos do locatário de forma estruturada"""
        if not self.locatario_dados:
            return {}
        
        return self.locatario_dados

    def get_resumo_financeiro(self) -> dict:
        """Retorna resumo financeiro do contrato"""
        return {
            'valor_aluguel': self.valor_aluguel,
            'valor_caucao': self.valor_caucao,
            'valor_condominio': self.valor_condominio,
            'valor_iptu': self.valor_iptu,
            'valor_mensal_total': self.valor_total_mensal,
            'valor_total_contrato': self.valor_total_contrato,
            'dia_vencimento': self.dia_vencimento,
            'duracao_meses': self.duracao_meses
        }
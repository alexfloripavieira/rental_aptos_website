from sqlalchemy import Column, String, Boolean, Text
from sqlalchemy.orm import relationship
from .base import BaseModel

class Owner(BaseModel):
    """
    Modelo para proprietários de imóveis.
    Armazena dados pessoais e de contato dos proprietários.
    """
    __tablename__ = "proprietarios"

    # Dados pessoais obrigatórios
    nome_completo = Column(
        String(255), 
        nullable=False,
        comment="Nome completo do proprietário"
    )
    cpf = Column(
        String(14), 
        unique=True, 
        nullable=False,
        index=True,
        comment="CPF do proprietário (formato: xxx.xxx.xxx-xx)"
    )
    
    # Dados pessoais opcionais
    nacionalidade = Column(
        String(50), 
        default='brasileiro',
        comment="Nacionalidade do proprietário"
    )
    estado_civil = Column(
        String(50),
        comment="Estado civil (solteiro, casado, divorciado, viúvo)"
    )
    profissao = Column(
        String(100),
        comment="Profissão do proprietário"
    )
    
    # Endereço residencial
    endereco_completo = Column(
        Text,
        comment="Endereço completo para correspondência"
    )
    cidade = Column(
        String(100),
        comment="Cidade de residência"
    )
    estado = Column(
        String(2),
        comment="Estado (UF) - formato: SP, RJ, etc"
    )
    cep = Column(
        String(9),
        comment="CEP (formato: xxxxx-xxx)"
    )
    
    # Contato e dados financeiros
    email_contato = Column(
        String(255),
        comment="Email para contato e comunicações"
    )
    telefone = Column(
        String(20),
        comment="Telefone para contato"
    )
    pix_pagamento = Column(
        String(255),
        comment="Chave PIX para recebimento de aluguéis"
    )
    banco_nome = Column(
        String(100),
        comment="Nome do banco para transferências"
    )
    banco_agencia = Column(
        String(10),
        comment="Agência bancária"
    )
    banco_conta = Column(
        String(20),
        comment="Conta bancária"
    )
    
    # Configurações e status
    ativo = Column(
        Boolean, 
        default=True,
        nullable=False,
        comment="Se o proprietário está ativo no sistema"
    )
    observacoes = Column(
        Text,
        comment="Observações internas sobre o proprietário"
    )
    
    # Relacionamentos
    propriedades = relationship(
        "Property", 
        back_populates="proprietario",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )

    def __repr__(self):
        return f"<Owner(id={self.id}, nome='{self.nome_completo}', cpf='{self.cpf}')>"

    @property
    def total_propriedades(self) -> int:
        """Número total de propriedades deste proprietário"""
        return self.propriedades.count()

    @property
    def propriedades_ativas(self):
        """Propriedades disponíveis para locação"""
        return self.propriedades.filter_by(disponivel=True)

    @property
    def propriedades_ocupadas(self):
        """Propriedades atualmente ocupadas"""
        return self.propriedades.filter_by(disponivel=False)

    def get_contatos(self) -> dict:
        """Retorna todos os meios de contato disponíveis"""
        contatos = {}
        if self.email_contato:
            contatos['email'] = self.email_contato
        if self.telefone:
            contatos['telefone'] = self.telefone
        return contatos

    def get_dados_pagamento(self) -> dict:
        """Retorna dados para pagamento de aluguéis"""
        dados = {}
        if self.pix_pagamento:
            dados['pix'] = self.pix_pagamento
        if self.banco_nome:
            dados['banco'] = {
                'nome': self.banco_nome,
                'agencia': self.banco_agencia,
                'conta': self.banco_conta
            }
        return dados
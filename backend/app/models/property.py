from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from .base import BaseModel, UUID

class Property(BaseModel):
    """
    Modelo para apartamentos/propriedades para locação.
    Armazena todas as informações do imóvel incluindo características, valores e mídia.
    """
    __tablename__ = "apartamentos"

    # Relacionamento com proprietário
    proprietario_id = Column(
        UUID(), 
        ForeignKey("proprietarios.id"),
        nullable=False,
        index=True,
        comment="ID do proprietário deste imóvel"
    )
    
    # Identificação do imóvel
    numero_unidade = Column(
        String(10), 
        nullable=False,
        comment="Número do apartamento/unidade"
    )
    codigo_referencia = Column(
        String(20),
        unique=True,
        comment="Código único para referência interna"
    )
    
    # Localização completa
    endereco_completo = Column(
        Text, 
        nullable=False,
        comment="Endereço completo do imóvel"
    )
    bairro = Column(
        String(100),
        comment="Bairro onde está localizado"
    )
    cidade = Column(
        String(100),
        nullable=False,
        comment="Cidade do imóvel"
    )
    estado = Column(
        String(2),
        nullable=False,
        comment="Estado (UF) do imóvel"
    )
    cep = Column(
        String(9),
        comment="CEP do imóvel (formato: xxxxx-xxx)"
    )
    tipo_imovel = Column(
        String(100), 
        default="apartamento",
        comment="Tipo do imóvel (apartamento, casa, kitnet, etc.)"
    )
    
    # Descrições do imóvel
    descricao_completa = Column(
        Text, 
        nullable=False,
        comment="Descrição detalhada do imóvel"
    )
    descricao_mobilia = Column(
        Text,
        comment="Descrição detalhada da mobília incluída"
    )
    descricao_localizacao = Column(
        Text,
        comment="Descrição da localização e pontos de referência"
    )
    
    # Características físicas
    quartos = Column(
        Integer, 
        default=1,
        nullable=False,
        comment="Número de quartos"
    )
    banheiros = Column(
        Integer, 
        default=1,
        nullable=False,
        comment="Número de banheiros"
    )
    area_m2 = Column(
        Float,
        comment="Área em metros quadrados"
    )
    andar = Column(
        Integer,
        comment="Andar do apartamento"
    )
    
    # Características e comodidades
    mobiliado = Column(
        Boolean, 
        default=True,
        nullable=False,
        comment="Se o imóvel é mobiliado"
    )
    permite_pets = Column(
        Boolean, 
        default=False,
        nullable=False,
        comment="Se permite animais de estimação"
    )
    vaga_garagem = Column(
        Boolean, 
        default=False,
        nullable=False,
        comment="Se inclui vaga de garagem"
    )
    varanda = Column(
        Boolean, 
        default=False,
        comment="Se possui varanda"
    )
    churrasqueira = Column(
        Boolean, 
        default=False,
        comment="Se possui churrasqueira"
    )
    
    # Eletrodomésticos e equipamentos
    ar_condicionado = Column(
        Boolean, 
        default=False,
        comment="Se possui ar condicionado"
    )
    internet_inclusa = Column(
        Boolean, 
        default=False,
        comment="Se internet está incluída no aluguel"
    )
    tv_cabo_inclusa = Column(
        Boolean, 
        default=False,
        comment="Se TV a cabo está incluída"
    )
    
    # Valores financeiros
    valor_aluguel = Column(
        Float, 
        nullable=False,
        comment="Valor mensal do aluguel em R$"
    )
    valor_condominio = Column(
        Float,
        comment="Valor do condomínio em R$ (se aplicável)"
    )
    valor_iptu = Column(
        Float,
        comment="Valor mensal do IPTU em R$"
    )
    valor_agua = Column(
        Float,
        comment="Valor estimado da conta de água"
    )
    valor_energia = Column(
        Float,
        comment="Valor estimado da conta de energia"
    )
    dia_vencimento_sugerido = Column(
        Integer, 
        default=10,
        comment="Dia sugerido para vencimento do aluguel"
    )
    
    # Status e configurações
    disponivel = Column(
        Boolean, 
        default=True,
        nullable=False,
        index=True,
        comment="Se o imóvel está disponível para locação"
    )
    destacado = Column(
        Boolean, 
        default=False,
        comment="Se deve ser destacado nas listagens"
    )
    publicado = Column(
        Boolean, 
        default=True,
        comment="Se está publicado no site"
    )
    
    # Mídia - armazenado como JSONB para flexibilidade
    fotos = Column(
        JSON, 
        default=list,
        comment="Array com informações das fotos do imóvel"
    )
    videos = Column(
        JSON, 
        default=list,
        comment="Array com informações dos vídeos do imóvel"
    )
    documentos = Column(
        JSON, 
        default=list,
        comment="Array com informações dos documentos do imóvel"
    )
    
    # Informações para SEO e marketing
    palavras_chave = Column(
        String(500),
        comment="Palavras-chave para busca (separadas por vírgula)"
    )
    observacoes_internas = Column(
        Text,
        comment="Observações internas não exibidas publicamente"
    )
    
    # Relacionamentos
    proprietario = relationship(
        "Owner", 
        back_populates="propriedades"
    )
    contratos = relationship(
        "Contract", 
        back_populates="apartamento",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )

    def __repr__(self):
        return f"<Property(id={self.id}, unidade='{self.numero_unidade}', endereco='{self.endereco_completo[:50]}...')>"

    # Propriedades calculadas
    @property
    def valor_caucao(self) -> float:
        """Caução é igual ao valor do aluguel (padrão brasileiro)"""
        return self.valor_aluguel

    @property 
    def valor_caucao_50_pct(self) -> float:
        """50% da caução (valor pago na assinatura do contrato)"""
        return self.valor_aluguel * 0.5

    @property
    def valor_total_mensal(self) -> float:
        """Valor total mensal (aluguel + condomínio + IPTU)"""
        total = self.valor_aluguel
        if self.valor_condominio:
            total += self.valor_condominio
        if self.valor_iptu:
            total += self.valor_iptu
        return total

    @property
    def endereco_resumido(self) -> str:
        """Endereço resumido para exibição"""
        partes = [self.bairro, self.cidade, self.estado]
        return ", ".join(filter(None, partes))

    @property
    def titulo_resumido(self) -> str:
        """Título resumido para listagens"""
        tipo = self.tipo_imovel.title()
        quartos = f"{self.quartos} quarto{'s' if self.quartos > 1 else ''}"
        return f"{tipo} {quartos} - {self.bairro}"

    # Métodos de negócio
    def get_caracteristicas(self) -> list:
        """Retorna lista de características do imóvel"""
        caracteristicas = []
        
        if self.quartos:
            caracteristicas.append(f"{self.quartos} quarto{'s' if self.quartos > 1 else ''}")
        if self.banheiros:
            caracteristicas.append(f"{self.banheiros} banheiro{'s' if self.banheiros > 1 else ''}")
        if self.area_m2:
            caracteristicas.append(f"{self.area_m2}m²")
        if self.mobiliado:
            caracteristicas.append("Mobiliado")
        if self.vaga_garagem:
            caracteristicas.append("Garagem")
        if self.permite_pets:
            caracteristicas.append("Aceita pets")
        if self.ar_condicionado:
            caracteristicas.append("Ar condicionado")
        if self.internet_inclusa:
            caracteristicas.append("Internet incluída")
            
        return caracteristicas

    def get_custos_adicionais(self) -> dict:
        """Retorna dicionário com custos adicionais"""
        custos = {}
        
        if self.valor_condominio:
            custos['condominio'] = self.valor_condominio
        if self.valor_iptu:
            custos['iptu'] = self.valor_iptu
        if self.valor_agua:
            custos['agua'] = self.valor_agua
        if self.valor_energia:
            custos['energia'] = self.valor_energia
            
        return custos

    def get_total_fotos(self) -> int:
        """Retorna total de fotos do imóvel"""
        return len(self.fotos) if self.fotos else 0

    def get_total_videos(self) -> int:
        """Retorna total de vídeos do imóvel"""
        return len(self.videos) if self.videos else 0

    def tem_contrato_ativo(self) -> bool:
        """Verifica se há contrato ativo para este imóvel"""
        from datetime import datetime
        from app.models.contract import Contract
        return self.contratos.filter(
            Contract.status == 'ativo',
            Contract.data_fim >= datetime.now()
        ).first() is not None

    def get_contrato_atual(self):
        """Retorna o contrato ativo atual, se houver"""
        from datetime import datetime
        from app.models.contract import Contract
        return self.contratos.filter(
            Contract.status == 'ativo',
            Contract.data_fim >= datetime.now()
        ).first()


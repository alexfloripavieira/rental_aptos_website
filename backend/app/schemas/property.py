from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

class PropertyBase(BaseModel):
    numero_unidade: str = Field(..., description="Número do apartamento/unidade")
    codigo_referencia: Optional[str] = Field(None, description="Código único para referência interna")
    endereco_completo: str = Field(..., description="Endereço completo do imóvel")
    bairro: Optional[str] = Field(None, description="Bairro onde está localizado")
    cidade: str = Field(..., description="Cidade do imóvel")
    estado: str = Field(..., description="Estado (UF) do imóvel")
    cep: Optional[str] = Field(None, description="CEP do imóvel")
    tipo_imovel: str = Field(default="apartamento", description="Tipo do imóvel")
    descricao_completa: str = Field(..., description="Descrição detalhada do imóvel")
    descricao_mobilia: Optional[str] = Field(None, description="Descrição da mobília")
    descricao_localizacao: Optional[str] = Field(None, description="Descrição da localização")
    quartos: int = Field(default=1, ge=1, description="Número de quartos")
    banheiros: int = Field(default=1, ge=1, description="Número de banheiros")
    area_m2: Optional[float] = Field(None, ge=0, description="Área em metros quadrados")
    andar: Optional[int] = Field(None, description="Andar do apartamento")
    mobiliado: bool = Field(default=True, description="Se o imóvel é mobiliado")
    permite_pets: bool = Field(default=False, description="Se permite pets")
    vaga_garagem: bool = Field(default=False, description="Se inclui vaga de garagem")
    varanda: bool = Field(default=False, description="Se possui varanda")
    churrasqueira: bool = Field(default=False, description="Se possui churrasqueira")
    ar_condicionado: bool = Field(default=False, description="Se possui ar condicionado")
    internet_inclusa: bool = Field(default=False, description="Se internet está incluída")
    tv_cabo_inclusa: bool = Field(default=False, description="Se TV a cabo está incluída")
    valor_aluguel: float = Field(..., ge=0, description="Valor mensal do aluguel")
    valor_condominio: Optional[float] = Field(None, ge=0, description="Valor do condomínio")
    valor_iptu: Optional[float] = Field(None, ge=0, description="Valor mensal do IPTU")
    valor_agua: Optional[float] = Field(None, ge=0, description="Valor estimado da água")
    valor_energia: Optional[float] = Field(None, ge=0, description="Valor estimado da energia")
    dia_vencimento_sugerido: int = Field(default=10, ge=1, le=31, description="Dia sugerido para vencimento")
    disponivel: bool = Field(default=True, description="Se está disponível para locação")
    destacado: bool = Field(default=False, description="Se deve ser destacado")
    publicado: bool = Field(default=True, description="Se está publicado no site")
    palavras_chave: Optional[str] = Field(None, description="Palavras-chave para busca")
    observacoes_internas: Optional[str] = Field(None, description="Observações internas")

    @validator('estado')
    def validate_estado(cls, v):
        if len(v) != 2:
            raise ValueError('Estado deve ter exatamente 2 caracteres')
        return v.upper()

    @validator('cep')
    def validate_cep(cls, v):
        if v and len(v.replace('-', '').replace(' ', '')) != 8:
            raise ValueError('CEP deve ter 8 dígitos')
        return v

class PropertyCreate(PropertyBase):
    pass

class PropertyUpdate(BaseModel):
    numero_unidade: Optional[str] = None
    codigo_referencia: Optional[str] = None
    endereco_completo: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = None
    cep: Optional[str] = None
    tipo_imovel: Optional[str] = None
    descricao_completa: Optional[str] = None
    descricao_mobilia: Optional[str] = None
    descricao_localizacao: Optional[str] = None
    quartos: Optional[int] = Field(None, ge=1)
    banheiros: Optional[int] = Field(None, ge=1)
    area_m2: Optional[float] = Field(None, ge=0)
    andar: Optional[int] = None
    mobiliado: Optional[bool] = None
    permite_pets: Optional[bool] = None
    vaga_garagem: Optional[bool] = None
    varanda: Optional[bool] = None
    churrasqueira: Optional[bool] = None
    ar_condicionado: Optional[bool] = None
    internet_inclusa: Optional[bool] = None
    tv_cabo_inclusa: Optional[bool] = None
    valor_aluguel: Optional[float] = Field(None, ge=0)
    valor_condominio: Optional[float] = Field(None, ge=0)
    valor_iptu: Optional[float] = Field(None, ge=0)
    valor_agua: Optional[float] = Field(None, ge=0)
    valor_energia: Optional[float] = Field(None, ge=0)
    dia_vencimento_sugerido: Optional[int] = Field(None, ge=1, le=31)
    disponivel: Optional[bool] = None
    destacado: Optional[bool] = None
    publicado: Optional[bool] = None
    fotos: Optional[List[Dict[str, Any]]] = None
    videos: Optional[List[Dict[str, Any]]] = None
    documentos: Optional[List[Dict[str, Any]]] = None
    palavras_chave: Optional[str] = None
    observacoes_internas: Optional[str] = None

class PropertyResponse(PropertyBase):
    id: UUID
    proprietario_id: UUID
    created_at: datetime
    updated_at: datetime
    fotos: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    videos: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    documentos: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    valor_caucao: float
    valor_caucao_50_pct: float
    valor_total_mensal: float
    endereco_resumido: str
    titulo_resumido: str
    caracteristicas: List[str]
    custos_adicionais: Dict[str, float]
    total_fotos: int
    total_videos: int

    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, property_obj):
        data = {}
        for field in cls.__fields__:
            if hasattr(property_obj, field):
                data[field] = getattr(property_obj, field)
            elif field == 'caracteristicas':
                data[field] = property_obj.get_caracteristicas()
            elif field == 'custos_adicionais':
                data[field] = property_obj.get_custos_adicionais()
            elif field == 'total_fotos':
                data[field] = property_obj.get_total_fotos()
            elif field == 'total_videos':
                data[field] = property_obj.get_total_videos()
        return cls(**data)

class PropertySearchParams(BaseModel):
    cidade: Optional[str] = None
    bairro: Optional[str] = None
    tipo_imovel: Optional[str] = None
    quartos_min: Optional[int] = Field(None, ge=1)
    quartos_max: Optional[int] = Field(None, ge=1)
    valor_min: Optional[float] = Field(None, ge=0)
    valor_max: Optional[float] = Field(None, ge=0)
    mobiliado: Optional[bool] = None
    permite_pets: Optional[bool] = None
    vaga_garagem: Optional[bool] = None
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=1000)

class PropertyListResponse(BaseModel):
    properties: List[PropertyResponse]
    total_count: int
    page: int
    per_page: int
    has_more: bool
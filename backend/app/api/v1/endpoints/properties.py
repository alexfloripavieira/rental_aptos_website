from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
import logging

from app.database import get_db
from app.services.property_service import PropertyService
from app.schemas.property import (
    PropertyCreate, PropertyUpdate, PropertyResponse, 
    PropertyListResponse
)
from app.schemas.common import ApiResponse
from app.utils.responses import create_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/", response_model=ApiResponse, status_code=status.HTTP_201_CREATED)
async def create_property(
    property_data: PropertyCreate,
    owner_id: UUID = Query(..., description="ID do proprietário"),
    db: Session = Depends(get_db)
):
    """
    Criar nova propriedade
    
    Cria uma nova propriedade associada a um proprietário específico.
    """
    try:
        property_service = PropertyService(db)
        
        if property_data.codigo_referencia:
            existing = property_service.get_property_by_reference_code(property_data.codigo_referencia)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Código de referência já existe"
                )
        
        new_property = property_service.create_property(property_data, owner_id)
        property_response = PropertyResponse.from_orm(new_property)
        
        return create_response(
            data=property_response,
            message="Propriedade criada com sucesso"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao criar propriedade: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.get("/", response_model=ApiResponse)
async def list_properties(
    skip: int = Query(default=0, ge=0, description="Número de registros para pular"),
    limit: int = Query(default=100, ge=1, le=1000, description="Número máximo de registros"),
    owner_id: Optional[UUID] = Query(None, description="Filtrar por proprietário"),
    available_only: bool = Query(default=False, description="Apenas propriedades disponíveis"),
    db: Session = Depends(get_db)
):
    """
    Listar propriedades
    
    Lista propriedades com paginação e filtros opcionais.
    """
    try:
        property_service = PropertyService(db)
        
        if owner_id:
            properties = property_service.get_properties_by_owner(owner_id, skip, limit)
            total_count = property_service.get_properties_count(owner_id)
        elif available_only:
            properties = property_service.get_available_properties(skip, limit)
            total_count = property_service.get_available_properties_count()
        else:
            properties = property_service.get_available_properties(skip, limit)
            total_count = property_service.get_available_properties_count()
        
        properties_response = [PropertyResponse.from_orm(prop) for prop in properties]
        
        response_data = PropertyListResponse(
            properties=properties_response,
            total_count=total_count,
            page=skip // limit + 1,
            per_page=limit,
            has_more=(skip + limit) < total_count
        )
        
        return create_response(
            data=response_data,
            message=f"Encontradas {len(properties)} propriedades"
        )
        
    except Exception as e:
        logger.error(f"Erro ao listar propriedades: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.get("/search", response_model=ApiResponse)
async def search_properties(
    cidade: Optional[str] = Query(None, description="Filtrar por cidade"),
    bairro: Optional[str] = Query(None, description="Filtrar por bairro"),
    tipo_imovel: Optional[str] = Query(None, description="Tipo de imóvel"),
    quartos_min: Optional[int] = Query(None, ge=1, description="Número mínimo de quartos"),
    quartos_max: Optional[int] = Query(None, ge=1, description="Número máximo de quartos"),
    valor_min: Optional[float] = Query(None, ge=0, description="Valor mínimo do aluguel"),
    valor_max: Optional[float] = Query(None, ge=0, description="Valor máximo do aluguel"),
    mobiliado: Optional[bool] = Query(None, description="Filtrar por mobiliado"),
    permite_pets: Optional[bool] = Query(None, description="Permite pets"),
    vaga_garagem: Optional[bool] = Query(None, description="Tem vaga de garagem"),
    skip: int = Query(default=0, ge=0, description="Registros para pular"),
    limit: int = Query(default=100, ge=1, le=1000, description="Máximo de registros"),
    db: Session = Depends(get_db)
):
    """
    Buscar propriedades
    
    Busca propriedades com múltiplos filtros de pesquisa.
    """
    try:
        property_service = PropertyService(db)
        
        properties = property_service.search_properties(
            cidade=cidade,
            bairro=bairro,
            tipo_imovel=tipo_imovel,
            quartos_min=quartos_min,
            quartos_max=quartos_max,
            valor_min=valor_min,
            valor_max=valor_max,
            mobiliado=mobiliado,
            permite_pets=permite_pets,
            vaga_garagem=vaga_garagem,
            skip=skip,
            limit=limit
        )
        
        properties_response = [PropertyResponse.from_orm(prop) for prop in properties]
        
        return create_response(
            data={"properties": properties_response, "total": len(properties)},
            message=f"Encontradas {len(properties)} propriedades"
        )
        
    except Exception as e:
        logger.error(f"Erro ao buscar propriedades: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.get("/advanced-search", response_model=ApiResponse)
async def advanced_search_properties(
    query_text: Optional[str] = Query(None, description="Busca por texto livre"),
    cidade: Optional[str] = Query(None, description="Filtrar por cidade"),
    bairro: Optional[str] = Query(None, description="Filtrar por bairro"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    cep: Optional[str] = Query(None, description="Filtrar por CEP"),
    tipo_imovel: Optional[str] = Query(None, description="Tipo de imóvel"),
    quartos_min: Optional[int] = Query(None, ge=1, description="Número mínimo de quartos"),
    quartos_max: Optional[int] = Query(None, ge=1, description="Número máximo de quartos"),
    banheiros_min: Optional[int] = Query(None, ge=1, description="Número mínimo de banheiros"),
    banheiros_max: Optional[int] = Query(None, ge=1, description="Número máximo de banheiros"),
    area_min: Optional[float] = Query(None, ge=0, description="Área mínima em m²"),
    area_max: Optional[float] = Query(None, ge=0, description="Área máxima em m²"),
    valor_min: Optional[float] = Query(None, ge=0, description="Valor mínimo do aluguel"),
    valor_max: Optional[float] = Query(None, ge=0, description="Valor máximo do aluguel"),
    mobiliado: Optional[bool] = Query(None, description="Filtrar por mobiliado"),
    permite_pets: Optional[bool] = Query(None, description="Permite pets"),
    vaga_garagem: Optional[bool] = Query(None, description="Tem vaga de garagem"),
    aceita_financiamento: Optional[bool] = Query(None, description="Aceita financiamento"),
    tem_elevador: Optional[bool] = Query(None, description="Tem elevador"),
    tem_portaria: Optional[bool] = Query(None, description="Tem portaria"),
    tem_piscina: Optional[bool] = Query(None, description="Tem piscina"),
    tem_academia: Optional[bool] = Query(None, description="Tem academia"),
    tem_area_churrasco: Optional[bool] = Query(None, description="Tem área de churrasco"),
    order_by: str = Query(default="created_at", description="Campo para ordenação"),
    order_direction: str = Query(default="desc", description="Direção da ordenação (asc/desc)"),
    page: int = Query(default=1, ge=1, description="Número da página"),
    page_size: int = Query(default=20, ge=1, le=100, description="Itens por página"),
    db: Session = Depends(get_db)
):
    """
    Busca avançada de propriedades
    
    Busca propriedades com filtros avançados e paginação completa.
    """
    try:
        property_service = PropertyService(db)
        
        result = property_service.advanced_search(
            query_text=query_text,
            cidade=cidade,
            bairro=bairro,
            estado=estado,
            cep=cep,
            tipo_imovel=tipo_imovel,
            quartos_min=quartos_min,
            quartos_max=quartos_max,
            banheiros_min=banheiros_min,
            banheiros_max=banheiros_max,
            area_min=area_min,
            area_max=area_max,
            valor_min=valor_min,
            valor_max=valor_max,
            mobiliado=mobiliado,
            permite_pets=permite_pets,
            vaga_garagem=vaga_garagem,
            aceita_financiamento=aceita_financiamento,
            tem_elevador=tem_elevador,
            tem_portaria=tem_portaria,
            tem_piscina=tem_piscina,
            tem_academia=tem_academia,
            tem_area_churrasco=tem_area_churrasco,
            order_by=order_by,
            order_direction=order_direction,
            page=page,
            page_size=page_size
        )
        
        properties_response = [PropertyResponse.from_orm(prop) for prop in result["items"]]
        
        return create_response(
            data={
                "properties": properties_response,
                "pagination": result["pagination"],
                "filters_applied": result["filters_applied"]
            },
            message=f"Encontradas {result['pagination']['total_items']} propriedades"
        )
        
    except Exception as e:
        logger.error(f"Erro na busca avançada: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )


@router.get("/suggestions", response_model=ApiResponse)
async def get_property_suggestions(
    query: str = Query(description="Texto para sugestões de busca"),
    limit: int = Query(default=5, ge=1, le=10, description="Número de sugestões"),
    db: Session = Depends(get_db)
):
    """
    Obter sugestões de busca
    
    Retorna sugestões de cidades, bairros e tipos de imóveis baseadas no texto de busca.
    """
    try:
        property_service = PropertyService(db)
        suggestions = property_service.get_property_suggestions(query, limit)
        
        return create_response(
            data=suggestions,
            message="Sugestões obtidas com sucesso"
        )
        
    except Exception as e:
        logger.error(f"Erro ao obter sugestões: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )


@router.get("/stats", response_model=ApiResponse)
async def get_property_stats(db: Session = Depends(get_db)):
    """
    Obter estatísticas de propriedades
    
    Retorna estatísticas gerais como preço médio, faixas de valores e distribuição por tipos.
    """
    try:
        property_service = PropertyService(db)
        stats = property_service.get_property_stats()
        
        return create_response(
            data=stats,
            message="Estatísticas obtidas com sucesso"
        )
        
    except Exception as e:
        logger.error(f"Erro ao obter estatísticas: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.get("/{property_id}", response_model=ApiResponse)
async def get_property(
    property_id: UUID = Path(..., description="ID da propriedade"),
    db: Session = Depends(get_db)
):
    """
    Obter propriedade por ID
    
    Retorna os detalhes completos de uma propriedade específica.
    """
    try:
        property_service = PropertyService(db)
        property_obj = property_service.get_property_by_id(property_id)
        
        if not property_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Propriedade não encontrada"
            )
        
        property_response = PropertyResponse.from_orm(property_obj)
        
        return create_response(
            data=property_response,
            message="Propriedade encontrada"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter propriedade {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.put("/{property_id}", response_model=ApiResponse)
async def update_property(
    property_data: PropertyUpdate,
    property_id: UUID = Path(..., description="ID da propriedade"),
    db: Session = Depends(get_db)
):
    """
    Atualizar propriedade
    
    Atualiza os dados de uma propriedade existente.
    """
    try:
        property_service = PropertyService(db)
        
        existing_property = property_service.get_property_by_id(property_id)
        if not existing_property:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Propriedade não encontrada"
            )
        
        update_data = property_data.model_dump(exclude_unset=True)
        
        if property_data.codigo_referencia and property_data.codigo_referencia != existing_property.codigo_referencia:
            existing = property_service.get_property_by_reference_code(property_data.codigo_referencia)
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Código de referência já existe"
                )
        
        updated_property = property_service.update_property(property_id, update_data)
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao atualizar propriedade"
            )
        
        property_response = PropertyResponse.from_orm(updated_property)
        
        return create_response(
            data=property_response,
            message="Propriedade atualizada com sucesso"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao atualizar propriedade {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.delete("/{property_id}", response_model=ApiResponse)
async def delete_property(
    property_id: UUID = Path(..., description="ID da propriedade"),
    db: Session = Depends(get_db)
):
    """
    Excluir propriedade
    
    Remove uma propriedade do sistema (apenas se não tiver contratos ativos).
    """
    try:
        property_service = PropertyService(db)
        
        property_obj = property_service.get_property_by_id(property_id)
        if not property_obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Propriedade não encontrada"
            )
        
        if property_obj.tem_contrato_ativo():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Não é possível excluir propriedade com contrato ativo"
            )
        
        success = property_service.delete_property(property_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao excluir propriedade"
            )
        
        return create_response(
            message="Propriedade excluída com sucesso"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao excluir propriedade {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.patch("/{property_id}/availability", response_model=ApiResponse)
async def toggle_property_availability(
    disponivel: bool = Query(..., description="Disponibilidade da propriedade"),
    property_id: UUID = Path(..., description="ID da propriedade"),
    db: Session = Depends(get_db)
):
    """
    Alterar disponibilidade
    
    Altera o status de disponibilidade de uma propriedade.
    """
    try:
        property_service = PropertyService(db)
        
        updated_property = property_service.set_property_availability(property_id, disponivel)
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Propriedade não encontrada"
            )
        
        status_text = "disponível" if disponivel else "indisponível"
        return create_response(
            message=f"Propriedade marcada como {status_text}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao alterar disponibilidade da propriedade {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )

@router.patch("/{property_id}/featured", response_model=ApiResponse)
async def toggle_property_featured(
    destacado: bool = Query(..., description="Se a propriedade deve ser destacada"),
    property_id: UUID = Path(..., description="ID da propriedade"),
    db: Session = Depends(get_db)
):
    """
    Alterar destaque
    
    Altera o status de destaque de uma propriedade.
    """
    try:
        property_service = PropertyService(db)
        
        updated_property = property_service.set_property_featured(property_id, destacado)
        if not updated_property:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Propriedade não encontrada"
            )
        
        status_text = "destacada" if destacado else "não destacada"
        return create_response(
            message=f"Propriedade marcada como {status_text}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao alterar destaque da propriedade {property_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro interno do servidor"
        )
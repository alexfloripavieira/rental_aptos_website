from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from typing import List, Optional, Dict, Any
from uuid import UUID
import logging

from app.models.property import Property
from app.schemas.property import PropertyCreate

logger = logging.getLogger(__name__)

class PropertyService:
    def __init__(self, db: Session):
        self.db = db

    def create_property(self, property_data: PropertyCreate, owner_id: UUID) -> Property:
        db_property = Property(
            proprietario_id=owner_id,
            **property_data.model_dump()
        )
        self.db.add(db_property)
        self.db.commit()
        self.db.refresh(db_property)
        logger.info(f"Created property {db_property.id} for owner {owner_id}")
        return db_property

    def get_property_by_id(self, property_id: UUID) -> Optional[Property]:
        return self.db.query(Property).filter(Property.id == property_id).first()

    def get_property_by_reference_code(self, reference_code: str) -> Optional[Property]:
        return self.db.query(Property).filter(
            Property.codigo_referencia == reference_code
        ).first()

    def get_properties_by_owner(self, owner_id: UUID, skip: int = 0, limit: int = 100) -> List[Property]:
        return (
            self.db.query(Property)
            .filter(Property.proprietario_id == owner_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_available_properties(self, skip: int = 0, limit: int = 100) -> List[Property]:
        return (
            self.db.query(Property)
            .filter(
                and_(
                    Property.disponivel == True,
                    Property.publicado == True
                )
            )
            .order_by(desc(Property.destacado), desc(Property.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def search_properties(
        self,
        cidade: Optional[str] = None,
        bairro: Optional[str] = None,
        tipo_imovel: Optional[str] = None,
        quartos_min: Optional[int] = None,
        quartos_max: Optional[int] = None,
        valor_min: Optional[float] = None,
        valor_max: Optional[float] = None,
        mobiliado: Optional[bool] = None,
        permite_pets: Optional[bool] = None,
        vaga_garagem: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Property]:
        query = self.db.query(Property).filter(
            and_(
                Property.disponivel == True,
                Property.publicado == True
            )
        )

        if cidade:
            query = query.filter(Property.cidade.ilike(f"%{cidade}%"))
        
        if bairro:
            query = query.filter(Property.bairro.ilike(f"%{bairro}%"))
            
        if tipo_imovel:
            query = query.filter(Property.tipo_imovel.ilike(f"%{tipo_imovel}%"))
            
        if quartos_min is not None:
            query = query.filter(Property.quartos >= quartos_min)
            
        if quartos_max is not None:
            query = query.filter(Property.quartos <= quartos_max)
            
        if valor_min is not None:
            query = query.filter(Property.valor_aluguel >= valor_min)
            
        if valor_max is not None:
            query = query.filter(Property.valor_aluguel <= valor_max)
            
        if mobiliado is not None:
            query = query.filter(Property.mobiliado == mobiliado)
            
        if permite_pets is not None:
            query = query.filter(Property.permite_pets == permite_pets)
            
        if vaga_garagem is not None:
            query = query.filter(Property.vaga_garagem == vaga_garagem)

        return (
            query
            .order_by(desc(Property.destacado), desc(Property.created_at))
            .offset(skip)
            .limit(limit)
            .all()
        )

    def update_property(self, property_id: UUID, property_data: Dict[str, Any]) -> Optional[Property]:
        db_property = self.get_property_by_id(property_id)
        if not db_property:
            return None

        for field, value in property_data.items():
            if hasattr(db_property, field):
                setattr(db_property, field, value)

        self.db.commit()
        self.db.refresh(db_property)
        logger.info(f"Updated property {property_id}")
        return db_property

    def delete_property(self, property_id: UUID) -> bool:
        db_property = self.get_property_by_id(property_id)
        if not db_property:
            return False

        if db_property.tem_contrato_ativo():
            logger.warning(f"Cannot delete property {property_id} - has active contract")
            return False

        self.db.delete(db_property)
        self.db.commit()
        logger.info(f"Deleted property {property_id}")
        return True

    def set_property_availability(self, property_id: UUID, disponivel: bool) -> Optional[Property]:
        return self.update_property(property_id, {"disponivel": disponivel})

    def set_property_featured(self, property_id: UUID, destacado: bool) -> Optional[Property]:
        return self.update_property(property_id, {"destacado": destacado})

    def get_properties_count(self, owner_id: Optional[UUID] = None) -> int:
        query = self.db.query(Property)
        if owner_id:
            query = query.filter(Property.proprietario_id == owner_id)
        return query.count()

    def get_available_properties_count(self) -> int:
        return (
            self.db.query(Property)
            .filter(
                and_(
                    Property.disponivel == True,
                    Property.publicado == True
                )
            )
            .count()
        )

    def advanced_search(
        self,
        query_text: Optional[str] = None,
        cidade: Optional[str] = None,
        bairro: Optional[str] = None,
        estado: Optional[str] = None,
        cep: Optional[str] = None,
        tipo_imovel: Optional[str] = None,
        quartos_min: Optional[int] = None,
        quartos_max: Optional[int] = None,
        banheiros_min: Optional[int] = None,
        banheiros_max: Optional[int] = None,
        area_min: Optional[float] = None,
        area_max: Optional[float] = None,
        valor_min: Optional[float] = None,
        valor_max: Optional[float] = None,
        mobiliado: Optional[bool] = None,
        permite_pets: Optional[bool] = None,
        vaga_garagem: Optional[bool] = None,
        aceita_financiamento: Optional[bool] = None,
        tem_elevador: Optional[bool] = None,
        tem_portaria: Optional[bool] = None,
        tem_piscina: Optional[bool] = None,
        tem_academia: Optional[bool] = None,
        tem_area_churrasco: Optional[bool] = None,
        order_by: str = "created_at",
        order_direction: str = "desc",
        page: int = 1,
        page_size: int = 20
    ) -> dict:
        """
        Busca avançada de propriedades com paginação e metadados
        """
        # Query base
        query = self.db.query(Property).filter(
            and_(
                Property.disponivel == True,
                Property.publicado == True
            )
        )

        # Busca de texto completo
        if query_text:
            search_filter = or_(
                Property.titulo.ilike(f"%{query_text}%"),
                Property.descricao.ilike(f"%{query_text}%"),
                Property.endereco.ilike(f"%{query_text}%"),
                Property.bairro.ilike(f"%{query_text}%"),
                Property.cidade.ilike(f"%{query_text}%")
            )
            query = query.filter(search_filter)

        # Filtros geográficos
        if cidade:
            query = query.filter(Property.cidade.ilike(f"%{cidade}%"))
        if bairro:
            query = query.filter(Property.bairro.ilike(f"%{bairro}%"))
        if estado:
            query = query.filter(Property.estado.ilike(f"%{estado}%"))
        if cep:
            query = query.filter(Property.cep.like(f"{cep}%"))

        # Filtros de imóvel
        if tipo_imovel:
            query = query.filter(Property.tipo_imovel.ilike(f"%{tipo_imovel}%"))

        # Filtros numéricos
        if quartos_min is not None:
            query = query.filter(Property.quartos >= quartos_min)
        if quartos_max is not None:
            query = query.filter(Property.quartos <= quartos_max)
        if banheiros_min is not None:
            query = query.filter(Property.banheiros >= banheiros_min)
        if banheiros_max is not None:
            query = query.filter(Property.banheiros <= banheiros_max)
        if area_min is not None:
            query = query.filter(Property.area_mq >= area_min)
        if area_max is not None:
            query = query.filter(Property.area_mq <= area_max)
        if valor_min is not None:
            query = query.filter(Property.valor_aluguel >= valor_min)
        if valor_max is not None:
            query = query.filter(Property.valor_aluguel <= valor_max)

        # Filtros booleanos
        if mobiliado is not None:
            query = query.filter(Property.mobiliado == mobiliado)
        if permite_pets is not None:
            query = query.filter(Property.permite_pets == permite_pets)
        if vaga_garagem is not None:
            query = query.filter(Property.vaga_garagem == vaga_garagem)
        if aceita_financiamento is not None:
            query = query.filter(Property.aceita_financiamento == aceita_financiamento)

        # Filtros de comodidades
        if tem_elevador is not None:
            query = query.filter(Property.tem_elevador == tem_elevador)
        if tem_portaria is not None:
            query = query.filter(Property.tem_portaria == tem_portaria)
        if tem_piscina is not None:
            query = query.filter(Property.tem_piscina == tem_piscina)
        if tem_academia is not None:
            query = query.filter(Property.tem_academia == tem_academia)
        if tem_area_churrasco is not None:
            query = query.filter(Property.tem_area_churrasco == tem_area_churrasco)

        # Total de registros para paginação
        total_count = query.count()

        # Ordenação
        order_column = getattr(Property, order_by, Property.created_at)
        if order_direction.lower() == "desc":
            query = query.order_by(desc(Property.destacado), desc(order_column))
        else:
            query = query.order_by(desc(Property.destacado), asc(order_column))

        # Paginação
        offset = (page - 1) * page_size
        properties = query.offset(offset).limit(page_size).all()

        # Metadados da paginação
        total_pages = (total_count + page_size - 1) // page_size
        has_next = page < total_pages
        has_prev = page > 1

        return {
            "items": properties,
            "pagination": {
                "current_page": page,
                "page_size": page_size,
                "total_items": total_count,
                "total_pages": total_pages,
                "has_next": has_next,
                "has_prev": has_prev,
                "next_page": page + 1 if has_next else None,
                "prev_page": page - 1 if has_prev else None
            },
            "filters_applied": {
                "query_text": query_text,
                "cidade": cidade,
                "bairro": bairro,
                "estado": estado,
                "tipo_imovel": tipo_imovel,
                "valor_range": f"{valor_min or 0} - {valor_max or 'sem limite'}",
                "quartos_range": f"{quartos_min or 0} - {quartos_max or 'sem limite'}"
            }
        }

    def get_property_suggestions(self, query_text: str, limit: int = 5) -> dict:
        """
        Sugestões de busca baseadas em texto
        """
        search_filter = or_(
            Property.cidade.ilike(f"%{query_text}%"),
            Property.bairro.ilike(f"%{query_text}%"),
            Property.tipo_imovel.ilike(f"%{query_text}%")
        )
        
        properties = (
            self.db.query(Property)
            .filter(
                and_(
                    Property.disponivel == True,
                    Property.publicado == True,
                    search_filter
                )
            )
            .limit(limit)
            .all()
        )

        # Extrair sugestões únicas
        cidades = list(set([p.cidade for p in properties if p.cidade]))
        bairros = list(set([p.bairro for p in properties if p.bairro]))
        tipos = list(set([p.tipo_imovel for p in properties if p.tipo_imovel]))

        return {
            "cidades": cidades[:3],
            "bairros": bairros[:3], 
            "tipos_imovel": tipos[:3],
            "total_matches": len(properties)
        }

    def get_property_stats(self) -> dict:
        """
        Estatísticas gerais dos imóveis
        """
        all_properties = self.db.query(Property).filter(
            and_(
                Property.disponivel == True,
                Property.publicado == True
            )
        ).all()

        if not all_properties:
            return {
                "total_properties": 0,
                "average_price": 0,
                "price_range": {"min": 0, "max": 0},
                "cities_count": 0,
                "property_types": {}
            }

        valores = [p.valor_aluguel for p in all_properties if p.valor_aluguel]
        cidades = list(set([p.cidade for p in all_properties if p.cidade]))
        tipos = {}
        for p in all_properties:
            if p.tipo_imovel:
                tipos[p.tipo_imovel] = tipos.get(p.tipo_imovel, 0) + 1

        return {
            "total_properties": len(all_properties),
            "average_price": sum(valores) / len(valores) if valores else 0,
            "price_range": {
                "min": min(valores) if valores else 0,
                "max": max(valores) if valores else 0
            },
            "cities_count": len(cidades),
            "property_types": tipos,
            "top_cities": cidades[:5]
        }

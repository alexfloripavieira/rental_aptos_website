import React from 'react';
import { Card, CardHeader, CardContent, CardFooter } from '../ui/Card';
import { Button } from '../ui/Button';
import './PropertyCard.module.css';

export interface PropertyData {
  id: string;
  numeroUnidade: string;
  endereco: string;
  bairro: string;
  cidade: string;
  estado: string;
  tipoImovel: string;
  quartos: number;
  banheiros: number;
  areaMq: number;
  valorAluguel: number;
  valorCondominio?: number;
  mobiliado: boolean;
  permitePets: boolean;
  vagaGaragem: boolean;
  disponivel: boolean;
  destacado: boolean;
  fotos: Array<{
    url: string;
    alt: string;
  }>;
  caracteristicas: string[];
}

export interface PropertyCardProps {
  property: PropertyData;
  onViewDetails?: (propertyId: string) => void;
  onContact?: (propertyId: string) => void;
  variant?: 'default' | 'featured' | 'compact';
  showActions?: boolean;
}

export function PropertyCard({
  property,
  onViewDetails,
  onContact,
  variant = 'default',
  showActions = true
}: PropertyCardProps) {
  const {
    id,
    numeroUnidade,
    endereco,
    bairro,
    cidade,
    estado,
    tipoImovel,
    quartos,
    banheiros,
    areaMq,
    valorAluguel,
    valorCondominio,
    mobiliado,
    permitePets,
    vagaGaragem,
    disponivel,
    destacado,
    fotos,
    caracteristicas
  } = property;

  const formatCurrency = (value: number): string => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(value);
  };

  const getStatusTag = () => {
    if (!disponivel) {
      return <span className="card__tag card__tag--rented">Locado</span>;
    }
    if (destacado) {
      return <span className="card__tag card__tag--featured">Destaque</span>;
    }
    return <span className="card__tag card__tag--available">Disponível</span>;
  };

  const getMainImage = () => {
    return fotos && fotos.length > 0 
      ? fotos[0].url 
      : '/images/no-image-placeholder.jpg';
  };

  const getCharacteristicsText = () => {
    const items = [];
    
    if (quartos) items.push(`${quartos} quarto${quartos > 1 ? 's' : ''}`);
    if (banheiros) items.push(`${banheiros} banheiro${banheiros > 1 ? 's' : ''}`);
    if (areaMq) items.push(`${areaMq}m²`);
    
    return items.join(' • ');
  };

  const getLocationText = () => {
    const parts = [bairro, cidade, estado].filter(Boolean);
    return parts.join(', ');
  };

  const cardClasses = [
    'property-card',
    `property-card--${variant}`,
    !disponivel && 'property-card--unavailable'
  ].filter(Boolean).join(' ');

  return (
    <Card 
      className={cardClasses}
      variant={variant === 'featured' ? 'elevated' : 'default'}
      hover={disponivel}
      clickable={disponivel}
    >
      <div className="property-card__image">
        <img 
          src={getMainImage()} 
          alt={`${tipoImovel} em ${bairro}`}
          className="property-card__image-img"
        />
        <div className="property-card__status">
          {getStatusTag()}
        </div>
        {fotos && fotos.length > 1 && (
          <div className="property-card__photo-count">
            {fotos.length} fotos
          </div>
        )}
      </div>

      <CardHeader
        title={`${tipoImovel.charAt(0).toUpperCase() + tipoImovel.slice(1)} ${numeroUnidade}`}
        subtitle={getLocationText()}
      />

      <CardContent>
        <div className="property-card__details">
          <p className="property-card__characteristics">
            {getCharacteristicsText()}
          </p>
          
          <div className="property-card__features">
            {mobiliado && <span className="property-card__feature">Mobiliado</span>}
            {vagaGaragem && <span className="property-card__feature">Garagem</span>}
            {permitePets && <span className="property-card__feature">Aceita pets</span>}
          </div>

          {caracteristicas && caracteristicas.length > 0 && (
            <div className="property-card__amenities">
              {caracteristicas.slice(0, 3).map((item, index) => (
                <span key={index} className="property-card__amenity">
                  {item}
                </span>
              ))}
              {caracteristicas.length > 3 && (
                <span className="property-card__amenity property-card__amenity--more">
                  +{caracteristicas.length - 3} mais
                </span>
              )}
            </div>
          )}
        </div>

        <div className="property-card__pricing">
          <div className="card__price card__price--large">
            {formatCurrency(valorAluguel)}
          </div>
          <p className="property-card__pricing-label">por mês</p>
          
          {valorCondominio && (
            <p className="property-card__pricing-additional">
              + {formatCurrency(valorCondominio)} condomínio
            </p>
          )}
        </div>
      </CardContent>

      {showActions && disponivel && (
        <CardFooter align="between">
          <Button 
            variant="outline" 
            size="small"
            onClick={() => onViewDetails?.(id)}
          >
            Ver detalhes
          </Button>
          <Button 
            variant="primary" 
            size="small"
            onClick={() => onContact?.(id)}
          >
            Entrar em contato
          </Button>
        </CardFooter>
      )}
    </Card>
  );
}
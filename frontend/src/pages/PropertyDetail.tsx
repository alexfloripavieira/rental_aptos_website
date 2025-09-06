import React from 'react';
import { useParams } from 'react-router-dom';

export default function PropertyDetail() {
  const { id } = useParams<{ id: string }>();

  return (
    <div className="container">
      <h1 className="mb-lg">Detalhes do Imóvel</h1>
      <p>ID do imóvel: {id}</p>
      <div className="text-center">
        <p>Em breve: detalhes completos do imóvel</p>
      </div>
    </div>
  );
}
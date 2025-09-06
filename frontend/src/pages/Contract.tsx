import React from 'react';
import { useParams } from 'react-router-dom';

export default function Contract() {
  const { id } = useParams<{ id: string }>();

  return (
    <div className="container">
      <h1 className="mb-lg">Contrato de Locação</h1>
      <p>Imóvel ID: {id}</p>
      <div className="text-center">
        <p>Em breve: formulário de contrato de locação</p>
      </div>
    </div>
  );
}
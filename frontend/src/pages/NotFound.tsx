import React from 'react';
import { Link } from 'react-router-dom';

export default function NotFound() {
  return (
    <div className="container text-center">
      <h1 className="mb-md">404 - Página não encontrada</h1>
      <p className="mb-lg">A página que você está procurando não existe.</p>
      <Link to="/" style={{ color: 'var(--primary-color)', textDecoration: 'none' }}>
        Voltar para a página inicial
      </Link>
    </div>
  );
}
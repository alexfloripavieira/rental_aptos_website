import React from 'react';

export default function Home() {
  return (
    <div className="container">
      <section className="hero">
        <div className="text-center">
          <h1 className="mb-md">Encontre o apartamento perfeito para alugar</h1>
          <p className="mb-lg text-secondary">
            Imóveis selecionados em Florianópolis e região
          </p>
        </div>
      </section>

      <section className="featured-properties">
        <h2 className="mb-lg">Imóveis em Destaque</h2>
        <div className="text-center">
          <p>Em breve: lista de propriedades em destaque</p>
        </div>
      </section>
    </div>
  );
}
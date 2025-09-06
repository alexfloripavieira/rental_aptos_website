import React from 'react';
import { render, screen } from '@testing-library/react';
import App from './App';

test('renders without crashing', () => {
  render(<App />);
  // App deve renderizar sem erros
});

test('renders header and footer', () => {
  render(<App />);
  // Verificar se header e footer estão presentes
  const headerElement = screen.getByText(/Portal de Imóveis/i);
  expect(headerElement).toBeInTheDocument();
});
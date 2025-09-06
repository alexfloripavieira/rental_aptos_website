import React, { Suspense, lazy } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { LoadingSpinner } from './components/ui/LoadingSpinner';
import { ProtectedRoute } from './components/protected-route';

// Lazy loading para otimização
const Home = lazy(() => import('./pages/Home'));
const Properties = lazy(() => import('./pages/Properties'));
const PropertyDetail = lazy(() => import('./pages/PropertyDetail'));
const Contract = lazy(() => import('./pages/Contract'));
const Login = lazy(() => import('./pages/login'));
const Admin = lazy(() => import('./pages/admin'));
const NotFound = lazy(() => import('./pages/NotFound'));

export function AppRoutes() {
  return (
    <Suspense fallback={<LoadingSpinner message="Carregando..." />}>
      <Routes>
        {/* Rotas públicas */}
        <Route path="/" element={<Home />} />
        <Route path="/imoveis" element={<Properties />} />
        <Route path="/imovel/:id" element={<PropertyDetail />} />
        <Route path="/imovel/:id/contrato" element={<Contract />} />
        
        {/* Autenticação */}
        <Route path="/login" element={<Login />} />
        
        {/* Rotas protegidas - Admin */}
        <Route 
          path="/admin" 
          element={
            <ProtectedRoute adminOnly>
              <Admin />
            </ProtectedRoute>
          } 
        />
        
        {/* 404 */}
        <Route path="/404" element={<NotFound />} />
        <Route path="*" element={<Navigate to="/404" replace />} />
      </Routes>
    </Suspense>
  );
}
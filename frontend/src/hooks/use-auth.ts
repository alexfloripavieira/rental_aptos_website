import { useState, useEffect } from 'react';
import { authApi } from '../services/api';

interface User {
  id: string;
  nomeCompleto: string;
  email: string;
  telefone: string;
  admin: boolean;
  ativo: boolean;
  emailVerificado: boolean;
  primeiroAcesso: boolean;
  criadoEm: string;
  atualizadoEm: string;
}

interface AuthState {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  error: string | null;
}

export const useAuth = () => {
  const [authState, setAuthState] = useState<AuthState>({
    user: null,
    isLoading: true,
    isAuthenticated: false,
    error: null,
  });

  const login = async (email: string, password: string) => {
    setAuthState(prev => ({ ...prev, isLoading: true, error: null }));
    
    try {
      const response = await authApi.login(email, password);
      const { access_token, user } = response.data;
      
      localStorage.setItem('auth_token', access_token);
      
      setAuthState({
        user,
        isLoading: false,
        isAuthenticated: true,
        error: null,
      });
      
      return { success: true, user };
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Erro no login';
      setAuthState(prev => ({
        ...prev,
        isLoading: false,
        error: errorMessage,
      }));
      return { success: false, error: errorMessage };
    }
  };

  const logout = () => {
    localStorage.removeItem('auth_token');
    setAuthState({
      user: null,
      isLoading: false,
      isAuthenticated: false,
      error: null,
    });
  };

  const getCurrentUser = async () => {
    const token = localStorage.getItem('auth_token');
    if (!token) {
      setAuthState(prev => ({ ...prev, isLoading: false }));
      return;
    }

    try {
      const response = await authApi.getCurrentUser();
      setAuthState({
        user: response.data,
        isLoading: false,
        isAuthenticated: true,
        error: null,
      });
    } catch (error) {
      localStorage.removeItem('auth_token');
      setAuthState({
        user: null,
        isLoading: false,
        isAuthenticated: false,
        error: null,
      });
    }
  };

  useEffect(() => {
    getCurrentUser();
  }, []);

  return {
    ...authState,
    login,
    logout,
    getCurrentUser,
  };
};
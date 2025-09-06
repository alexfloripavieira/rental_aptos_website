import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use((config) => {
  // Add authentication token if exists
  const token = localStorage.getItem('auth_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor para tratamento de erros
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

// Authentication API endpoints
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  
  register: (userData: {
    nomeCompleto: string;
    email: string;
    telefone: string;
    password: string;
  }) => api.post('/auth/register', userData),

  getCurrentUser: () => api.get('/auth/me'),
  
  requestPasswordReset: (email: string) =>
    api.post('/auth/request-password-reset', { email }),
};

// User management API endpoints  
export const userApi = {
  getUsers: (page: number = 1, limit: number = 10) =>
    api.get(`/users?page=${page}&limit=${limit}`),
    
  getUserById: (userId: string) => 
    api.get(`/users/${userId}`),
    
  updateUser: (userId: string, userData: any) =>
    api.put(`/users/${userId}`, userData),
    
  deleteUser: (userId: string) =>
    api.delete(`/users/${userId}`),
};

// Property API endpoints
export const propertyApi = {
  getProperties: (page: number = 1, limit: number = 10) =>
    api.get(`/properties?page=${page}&limit=${limit}`),
    
  getPropertyById: (propertyId: string) =>
    api.get(`/properties/${propertyId}`),
    
  createProperty: (propertyData: any) =>
    api.post('/properties', propertyData),
    
  updateProperty: (propertyId: string, propertyData: any) =>
    api.put(`/properties/${propertyId}`, propertyData),
    
  deleteProperty: (propertyId: string) =>
    api.delete(`/properties/${propertyId}`),
};

// Contract API endpoints
export const contractApi = {
  getContracts: (page: number = 1, limit: number = 10) =>
    api.get(`/contracts?page=${page}&limit=${limit}`),
    
  getContractById: (contractId: string) =>
    api.get(`/contracts/${contractId}`),
    
  createContract: (contractData: any) =>
    api.post('/contracts', contractData),
    
  updateContract: (contractId: string, contractData: any) =>
    api.put(`/contracts/${contractId}`, contractData),
    
  renewContract: (contractId: string, newEndDate: string) =>
    api.post(`/contracts/${contractId}/renew`, { newEndDate }),
};
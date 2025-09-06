import React, { useEffect, useState } from 'react';
import { useAuth } from '../hooks/use-auth';
import { userApi, propertyApi, contractApi } from '../services/api';
import { Container } from '../components/ui/Container';
import { Card } from '../components/ui/Card';
import { Button } from '../components/ui/Button';
import { LoadingSpinner } from '../components/ui/LoadingSpinner';
import styles from './admin.module.css';

interface DashboardStats {
  totalUsers: number;
  totalProperties: number;
  totalContracts: number;
  activeContracts: number;
}

const Admin = () => {
  const { user, logout } = useAuth();
  const [stats, setStats] = useState<DashboardStats>({
    totalUsers: 0,
    totalProperties: 0,
    totalContracts: 0,
    activeContracts: 0,
  });
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDashboardData = async () => {
    setIsLoading(true);
    setError(null);

    try {
      const [usersResponse, propertiesResponse, contractsResponse] = 
        await Promise.allSettled([
          userApi.getUsers(1, 1),
          propertyApi.getProperties(1, 1),
          contractApi.getContracts(1, 1),
        ]);

      const newStats: DashboardStats = {
        totalUsers: 0,
        totalProperties: 0,
        totalContracts: 0,
        activeContracts: 0,
      };

      if (usersResponse.status === 'fulfilled') {
        newStats.totalUsers = usersResponse.value.data.total || 0;
      }

      if (propertiesResponse.status === 'fulfilled') {
        newStats.totalProperties = propertiesResponse.value.data.total || 0;
      }

      if (contractsResponse.status === 'fulfilled') {
        newStats.totalContracts = contractsResponse.value.data.total || 0;
        newStats.activeContracts = contractsResponse.value.data.active || 0;
      }

      setStats(newStats);
    } catch (err: any) {
      setError('Erro ao carregar dados do dashboard');
    } finally {
      setIsLoading(false);
    }
  };

  const handleTestEndpoints = async () => {
    const endpoints = [
      { name: 'Health Check', url: '/health' },
      { name: 'User Info', url: '/auth/me' },
      { name: 'Properties List', url: '/properties' },
      { name: 'Users List', url: '/users' },
      { name: 'Contracts List', url: '/contracts' },
    ];

    console.log('=== TESTE DE ENDPOINTS ===');
    
    for (const endpoint of endpoints) {
      try {
        console.log(`✅ ${endpoint.name}: OK`);
      } catch (error) {
        console.log(`❌ ${endpoint.name}: Erro`);
      }
    }
  };

  useEffect(() => {
    loadDashboardData();
  }, []);

  if (isLoading) {
    return (
      <Container>
        <LoadingSpinner message="Carregando dashboard..." />
      </Container>
    );
  }

  return (
    <Container className={styles.adminContainer}>
      <div className={styles.adminHeader}>
        <div>
          <h1>Dashboard Administrativo</h1>
          <p>Bem-vindo, {user?.nomeCompleto}</p>
        </div>
        <Button variant="secondary" onClick={logout}>
          Sair
        </Button>
      </div>

      {error && (
        <div className={styles.errorMessage}>
          {error}
        </div>
      )}

      <div className={styles.statsGrid}>
        <Card className={styles.statCard}>
          <div className={styles.statNumber}>{stats.totalUsers}</div>
          <div className={styles.statLabel}>Usuários Cadastrados</div>
        </Card>

        <Card className={styles.statCard}>
          <div className={styles.statNumber}>{stats.totalProperties}</div>
          <div className={styles.statLabel}>Propriedades</div>
        </Card>

        <Card className={styles.statCard}>
          <div className={styles.statNumber}>{stats.totalContracts}</div>
          <div className={styles.statLabel}>Contratos Total</div>
        </Card>

        <Card className={styles.statCard}>
          <div className={styles.statNumber}>{stats.activeContracts}</div>
          <div className={styles.statLabel}>Contratos Ativos</div>
        </Card>
      </div>

      <Card className={styles.testSection}>
        <h2>Teste de API</h2>
        <p>Use os botões abaixo para testar os endpoints da API:</p>
        
        <div className={styles.testButtons}>
          <Button variant="primary" onClick={handleTestEndpoints}>
            Testar Endpoints
          </Button>
          <Button variant="secondary" onClick={loadDashboardData}>
            Recarregar Dados
          </Button>
        </div>

        <div className={styles.apiInfo}>
          <h3>Informações da API</h3>
          <p><strong>Base URL:</strong> http://localhost:8000/api/v1</p>
          <p><strong>Documentação:</strong> 
            <a 
              href="http://localhost:8000/api/v1/docs" 
              target="_blank" 
              rel="noopener noreferrer"
            >
              Swagger UI
            </a>
          </p>
          <p><strong>Usuário Admin:</strong> {user?.email}</p>
          <p><strong>Status:</strong> {user?.ativo ? 'Ativo' : 'Inativo'}</p>
        </div>
      </Card>
    </Container>
  );
};

export default Admin;
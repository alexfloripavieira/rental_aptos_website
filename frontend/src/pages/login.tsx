import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/Button';
import { Input } from '../components/ui/Input';
import { Card } from '../components/ui/Card';
import { Container } from '../components/ui/Container';
import { useAuth } from '../hooks/use-auth';
import styles from './login.module.css';

const Login = () => {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const { login, error } = useAuth();
  const navigate = useNavigate();

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isSubmitting) return;

    setIsSubmitting(true);
    
    const result = await login(formData.email, formData.password);
    
    if (result.success) {
      navigate('/admin');
    }
    
    setIsSubmitting(false);
  };

  const handleDemoLogin = () => {
    setFormData({
      email: 'admin@sistema.com',
      password: 'admin123',
    });
  };

  return (
    <Container className={styles.loginContainer}>
      <div className={styles.loginWrapper}>
        <Card className={styles.loginCard}>
          <div className={styles.loginHeader}>
            <h1>Login Administrativo</h1>
            <p>Acesse o sistema de gerenciamento</p>
          </div>

          <form onSubmit={handleSubmit} className={styles.loginForm}>
            <div className={styles.formGroup}>
              <Input
                type="email"
                name="email"
                placeholder="Email"
                value={formData.email}
                onChange={handleInputChange}
                required
                disabled={isSubmitting}
              />
            </div>

            <div className={styles.formGroup}>
              <Input
                type="password"
                name="password"
                placeholder="Senha"
                value={formData.password}
                onChange={handleInputChange}
                required
                disabled={isSubmitting}
              />
            </div>

            {error && (
              <div className={styles.errorMessage}>
                {error}
              </div>
            )}

            <Button
              type="submit"
              variant="primary"
              fullWidth
              disabled={isSubmitting}
            >
              {isSubmitting ? 'Entrando...' : 'Entrar'}
            </Button>
          </form>

          <div className={styles.demoSection}>
            <hr className={styles.divider} />
            <p className={styles.demoText}>Para teste:</p>
            <Button
              type="button"
              variant="secondary"
              onClick={handleDemoLogin}
              disabled={isSubmitting}
            >
              Preencher dados do admin
            </Button>
            <p className={styles.demoInfo}>
              Email: admin@sistema.com<br />
              Senha: admin123
            </p>
          </div>
        </Card>
      </div>
    </Container>
  );
};

export default Login;
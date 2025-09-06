import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../../hooks/use-auth';
import { Button } from '../ui/Button';

export function Header() {
  const { isAuthenticated, user, logout } = useAuth();

  return (
    <header>
      <div>
        <div>
          <Link to="/">
            {process.env.REACT_APP_SITE_NAME || 'Portal de Imóveis'}
          </Link>

          <nav>
            <Link to="/">Início</Link>
            <Link to="/imoveis">Imóveis</Link>

            {isAuthenticated ? (
              <div>
                {user?.admin && (
                  <Link to="/admin">
                    Admin
                  </Link>
                )}
                <span>
                  Olá, {user?.nomeCompleto?.split(' ')[0]}
                </span>
                <Button
                  variant="secondary"
                  size="small"
                  onClick={logout}
                >
                  Sair
                </Button>
              </div>
            ) : (
              <Link to="/login">
                Login
              </Link>
            )}
          </nav>
        </div>
      </div>
    </header>
  );
}
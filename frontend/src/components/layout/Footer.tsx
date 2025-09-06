import React from 'react';
import './Footer.module.css';

export function Footer() {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-content">
          <div className="footer-section">
            <h3 className="footer-title">Contato</h3>
            <p>Email: {process.env.REACT_APP_CONTACT_EMAIL}</p>
            <p>Telefone: {process.env.REACT_APP_CONTACT_PHONE}</p>
          </div>
          
          <div className="footer-section">
            <h3 className="footer-title">Sobre</h3>
            <p>{process.env.REACT_APP_SITE_DESCRIPTION}</p>
          </div>
        </div>
        
        <div className="footer-bottom">
          <p>&copy; {currentYear} {process.env.REACT_APP_SITE_NAME}. Todos os direitos reservados.</p>
        </div>
      </div>
    </footer>
  );
}
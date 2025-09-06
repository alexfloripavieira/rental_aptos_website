import React, { HTMLAttributes } from 'react';
import './Card.module.css';

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'outlined' | 'elevated' | 'filled';
  padding?: 'none' | 'small' | 'medium' | 'large';
  hover?: boolean;
  clickable?: boolean;
}

export function Card({
  children,
  variant = 'default',
  padding = 'medium',
  hover = false,
  clickable = false,
  className = '',
  ...props
}: CardProps) {
  const cardClasses = [
    'card',
    `card--${variant}`,
    `card--padding-${padding}`,
    hover && 'card--hover',
    clickable && 'card--clickable',
    className
  ].filter(Boolean).join(' ');

  return (
    <div className={cardClasses} {...props}>
      {children}
    </div>
  );
}

export interface CardHeaderProps extends HTMLAttributes<HTMLDivElement> {
  title?: string;
  subtitle?: string;
  actions?: React.ReactNode;
}

export function CardHeader({
  title,
  subtitle,
  actions,
  children,
  className = '',
  ...props
}: CardHeaderProps) {
  return (
    <div className={`card-header ${className}`} {...props}>
      <div className="card-header__content">
        {title && <h3 className="card-header__title">{title}</h3>}
        {subtitle && <p className="card-header__subtitle">{subtitle}</p>}
        {children}
      </div>
      {actions && <div className="card-header__actions">{actions}</div>}
    </div>
  );
}

export interface CardContentProps extends HTMLAttributes<HTMLDivElement> {}

export function CardContent({
  children,
  className = '',
  ...props
}: CardContentProps) {
  return (
    <div className={`card-content ${className}`} {...props}>
      {children}
    </div>
  );
}

export interface CardFooterProps extends HTMLAttributes<HTMLDivElement> {
  actions?: React.ReactNode;
  align?: 'left' | 'center' | 'right' | 'between';
}

export function CardFooter({
  children,
  actions,
  align = 'right',
  className = '',
  ...props
}: CardFooterProps) {
  return (
    <div className={`card-footer card-footer--${align} ${className}`} {...props}>
      <div className="card-footer__content">{children}</div>
      {actions && <div className="card-footer__actions">{actions}</div>}
    </div>
  );
}
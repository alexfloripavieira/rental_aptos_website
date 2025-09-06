import React, { HTMLAttributes } from 'react';
import './Container.module.css';

export interface ContainerProps extends HTMLAttributes<HTMLDivElement> {
  size?: 'small' | 'medium' | 'large' | 'full';
  padding?: 'none' | 'small' | 'medium' | 'large';
  center?: boolean;
}

export function Container({
  children,
  size = 'large',
  padding = 'medium',
  center = false,
  className = '',
  ...props
}: ContainerProps) {
  const containerClasses = [
    'container',
    `container--${size}`,
    `container--padding-${padding}`,
    center && 'container--center',
    className
  ].filter(Boolean).join(' ');

  return (
    <div className={containerClasses} {...props}>
      {children}
    </div>
  );
}
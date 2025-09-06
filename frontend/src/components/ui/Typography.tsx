import React, { HTMLAttributes } from 'react';
import './Typography.module.css';

export type TypographyVariant = 
  | 'display'
  | 'h1'
  | 'h2' 
  | 'h3'
  | 'h4'
  | 'h5'
  | 'h6'
  | 'body'
  | 'caption'
  | 'label';

export type TypographySize = 
  | 'xs'
  | 'sm'
  | 'md'
  | 'lg'
  | 'xl'
  | '2xl'
  | '3xl';

export type TypographyWeight = 
  | 'light'
  | 'normal'
  | 'medium'
  | 'semibold'
  | 'bold';

export type TypographyColor = 
  | 'default'
  | 'muted'
  | 'subtle'
  | 'accent'
  | 'success'
  | 'warning'
  | 'danger';

export interface TypographyProps extends Omit<HTMLAttributes<HTMLElement>, 'color'> {
  variant?: TypographyVariant;
  size?: TypographySize;
  weight?: TypographyWeight;
  color?: TypographyColor;
  fontFamily?: 'default' | 'mono';
  truncate?: boolean;
  italic?: boolean;
  underline?: boolean;
  center?: boolean;
  as?: 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6' | 'p' | 'span' | 'div' | 'label';
}

export function Typography({
  children,
  variant = 'body',
  size,
  weight,
  color = 'default',
  fontFamily = 'default',
  truncate = false,
  italic = false,
  underline = false,
  center = false,
  as,
  className = '',
  ...props
}: TypographyProps) {
  const getElement = () => {
    if (as) return as;
    
    switch (variant) {
      case 'display':
      case 'h1':
        return 'h1';
      case 'h2':
        return 'h2';
      case 'h3':
        return 'h3';
      case 'h4':
        return 'h4';
      case 'h5':
        return 'h5';
      case 'h6':
        return 'h6';
      case 'label':
        return 'label';
      case 'caption':
        return 'span';
      default:
        return 'p';
    }
  };

  const Element = getElement();

  const typographyClasses = [
    'typography',
    `typography--${variant}`,
    size && `typography--size-${size}`,
    weight && `typography--weight-${weight}`,
    `typography--color-${color}`,
    fontFamily !== 'default' && `typography--${fontFamily}`,
    truncate && 'typography--truncate',
    italic && 'typography--italic',
    underline && 'typography--underline',
    center && 'typography--center',
    className
  ].filter(Boolean).join(' ');

  return (
    <Element className={typographyClasses} {...props}>
      {children}
    </Element>
  );
}
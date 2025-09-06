import React, { InputHTMLAttributes, forwardRef, useState } from 'react';
import './Input.module.css';

export interface InputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'size'> {
  label?: string;
  error?: string;
  helper?: string;
  size?: 'small' | 'medium' | 'large';
  variant?: 'default' | 'filled' | 'underlined';
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
  maskType?: 'cpf' | 'cnpj' | 'cep' | 'phone' | 'currency';
  required?: boolean;
  fullWidth?: boolean;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(({
  label,
  error,
  helper,
  size = 'medium',
  variant = 'default',
  leftIcon,
  rightIcon,
  maskType,
  required,
  fullWidth = true,
  className = '',
  id,
  value,
  onChange,
  onBlur,
  ...props
}, ref) => {
  const [isFocused, setIsFocused] = useState(false);
  const [internalValue, setInternalValue] = useState(value || '');

  const inputId = id || `input-${Math.random().toString(36).substr(2, 9)}`;

  const applyMask = (value: string, mask: string): string => {
    if (!maskType) return value;
    
    const cleanValue = value.replace(/\D/g, '');
    
    switch (maskType) {
      case 'cpf':
        return cleanValue.replace(/(\d{3})(\d{3})(\d{3})(\d{2})/, '$1.$2.$3-$4');
      case 'cnpj':
        return cleanValue.replace(/(\d{2})(\d{3})(\d{3})(\d{4})(\d{2})/, '$1.$2.$3/$4-$5');
      case 'cep':
        return cleanValue.replace(/(\d{5})(\d{3})/, '$1-$2');
      case 'phone':
        if (cleanValue.length <= 10) {
          return cleanValue.replace(/(\d{2})(\d{4})(\d{4})/, '($1) $2-$3');
        }
        return cleanValue.replace(/(\d{2})(\d{5})(\d{4})/, '($1) $2-$3');
      case 'currency':
        const numValue = parseInt(cleanValue) / 100;
        return numValue.toLocaleString('pt-BR', {
          style: 'currency',
          currency: 'BRL'
        });
      default:
        return value;
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    let newValue = e.target.value;
    
    if (maskType) {
      newValue = applyMask(newValue, maskType);
    }
    
    setInternalValue(newValue);
    
    if (onChange) {
      const syntheticEvent = {
        ...e,
        target: {
          ...e.target,
          value: newValue
        }
      };
      onChange(syntheticEvent);
    }
  };

  const handleFocus = (e: React.FocusEvent<HTMLInputElement>) => {
    setIsFocused(true);
    if (props.onFocus) {
      props.onFocus(e);
    }
  };

  const handleBlur = (e: React.FocusEvent<HTMLInputElement>) => {
    setIsFocused(false);
    if (onBlur) {
      onBlur(e);
    }
  };

  const containerClasses = [
    'input-container',
    `input-container--${size}`,
    `input-container--${variant}`,
    error && 'input-container--error',
    isFocused && 'input-container--focused',
    fullWidth && 'input-container--full-width',
    className
  ].filter(Boolean).join(' ');

  const inputClasses = [
    'input',
    leftIcon && 'input--with-left-icon',
    rightIcon && 'input--with-right-icon'
  ].filter(Boolean).join(' ');

  return (
    <div className={containerClasses}>
      {label && (
        <label htmlFor={inputId} className="input-label">
          {label}
          {required && <span className="input-required">*</span>}
        </label>
      )}
      
      <div className="input-wrapper">
        {leftIcon && <span className="input-icon input-icon--left">{leftIcon}</span>}
        
        <input
          ref={ref}
          id={inputId}
          className={inputClasses}
          value={maskType ? internalValue : value}
          onChange={handleChange}
          onFocus={handleFocus}
          onBlur={handleBlur}
          {...props}
        />
        
        {rightIcon && <span className="input-icon input-icon--right">{rightIcon}</span>}
      </div>
      
      {helper && !error && <span className="input-helper">{helper}</span>}
      {error && <span className="input-error">{error}</span>}
    </div>
  );
});

Input.displayName = 'Input';
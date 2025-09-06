import React from 'react';
import styles from './ProgressBar.module.css';

interface ProgressBarProps {
  progress: number; // 0-100
  label?: string;
  showPercentage?: boolean;
  size?: 'small' | 'medium' | 'large';
  color?: 'primary' | 'success' | 'warning' | 'error';
  animated?: boolean;
  className?: string;
}

export const ProgressBar: React.FC<ProgressBarProps> = ({
  progress,
  label,
  showPercentage = true,
  size = 'medium',
  color = 'primary',
  animated = true,
  className
}) => {
  // Ensure progress is within bounds
  const normalizedProgress = Math.min(Math.max(progress, 0), 100);
  
  return (
    <div className={`${styles.progressContainer} ${className || ''}`}>
      {/* Label and percentage */}
      {(label || showPercentage) && (
        <div className={styles.progressHeader}>
          {label && (
            <span className={styles.progressLabel}>
              {label}
            </span>
          )}
          {showPercentage && (
            <span className={styles.progressPercentage}>
              {Math.round(normalizedProgress)}%
            </span>
          )}
        </div>
      )}
      
      {/* Progress bar track */}
      <div 
        className={`
          ${styles.progressTrack} 
          ${styles[size]} 
          ${styles[color]}
        `}
        role="progressbar"
        aria-valuenow={normalizedProgress}
        aria-valuemin={0}
        aria-valuemax={100}
        aria-label={label || `Progress: ${Math.round(normalizedProgress)}%`}
      >
        {/* Progress bar fill */}
        <div 
          className={`
            ${styles.progressFill} 
            ${animated ? styles.animated : ''}
          `}
          style={{ width: `${normalizedProgress}%` }}
        />
        
        {/* Animated shine effect for active progress */}
        {animated && normalizedProgress > 0 && normalizedProgress < 100 && (
          <div className={styles.progressShine} />
        )}
      </div>
    </div>
  );
};

export default ProgressBar;
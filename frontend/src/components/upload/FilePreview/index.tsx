import React from 'react';
import { UploadFile } from '../../../types/upload';
import { ProgressBar } from '../ProgressBar';
import { uploadService } from '../../../services/uploadService';
import styles from './FilePreview.module.css';

interface FilePreviewProps {
  file: UploadFile;
  onRemove: (fileId: string) => void;
  disabled?: boolean;
}

export const FilePreview: React.FC<FilePreviewProps> = ({ 
  file, 
  onRemove,
  disabled = false 
}) => {
  const isImage = file.type.startsWith('image/');
  const isVideo = file.type.startsWith('video/');
  const isDocument = file.type.startsWith('application/') || file.type.startsWith('text/');

  const getStatusIcon = () => {
    switch (file.status) {
      case 'uploading':
        return (
          <svg 
            className={`${styles.statusIcon} ${styles.uploading}`} 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
            aria-label="Fazendo upload"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" />
          </svg>
        );
      case 'success':
        return (
          <svg 
            className={`${styles.statusIcon} ${styles.success}`} 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
            aria-label="Upload concluído"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        );
      case 'error':
        return (
          <svg 
            className={`${styles.statusIcon} ${styles.error}`} 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
            aria-label="Erro no upload"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        );
      case 'pending':
      default:
        return (
          <svg 
            className={`${styles.statusIcon} ${styles.pending}`} 
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
            aria-label="Aguardando upload"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
        );
    }
  };

  const getFileIcon = () => {
    if (isImage) {
      return (
        <svg fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clipRule="evenodd" />
        </svg>
      );
    }
    
    if (isVideo) {
      return (
        <svg fill="currentColor" viewBox="0 0 20 20">
          <path d="M2 6a2 2 0 012-2h6a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2V6zm12.553 1.106A1 1 0 0014 8v4a1 1 0 00.553.894l2 1A1 1 0 0018 13V7a1 1 0 00-1.447-.894l-2 1z" />
        </svg>
      );
    }
    
    // Document icon
    return (
      <svg fill="currentColor" viewBox="0 0 20 20">
        <path fillRule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clipRule="evenodd" />
      </svg>
    );
  };

  const handleRemove = () => {
    if (!disabled && file.status !== 'uploading') {
      onRemove(file.id);
    }
  };

  const handleKeyDown = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      handleRemove();
    }
  };

  return (
    <div className={`${styles.filePreview} ${styles[file.status]}`}>
      {/* Preview Image/Icon */}
      <div className={styles.previewImage}>
        {isImage && file.preview ? (
          <img 
            src={file.preview} 
            alt={file.name}
            className={styles.thumbnail}
            onError={(e) => {
              // Fallback to generic icon if image fails to load
              e.currentTarget.style.display = 'none';
            }}
          />
        ) : (
          <div className={`${styles.fileIcon} ${isVideo ? styles.videoIcon : isDocument ? styles.documentIcon : styles.imageIcon}`}>
            {getFileIcon()}
          </div>
        )}
        
        {/* Status Overlay */}
        <div className={styles.statusOverlay}>
          {getStatusIcon()}
        </div>
        
        {/* Loading spinner for uploading state */}
        {file.status === 'uploading' && (
          <div className={styles.loadingSpinner} />
        )}
      </div>

      {/* File Info */}
      <div className={styles.fileInfo}>
        <div className={styles.fileName} title={file.name}>
          {file.name}
        </div>
        
        <div className={styles.fileDetails}>
          <span className={styles.fileSize}>
            {uploadService.formatFileSize(file.size)}
          </span>
          
          {/* File type badge */}
          <span className={`${styles.fileType} ${isImage ? styles.typeImage : isVideo ? styles.typeVideo : styles.typeDocument}`}>
            {isImage ? 'IMG' : isVideo ? 'VID' : 'DOC'}
          </span>
        </div>

        {/* Progress Bar */}
        {file.status === 'uploading' && (
          <div className={styles.progress}>
            <ProgressBar 
              progress={file.progress} 
              showPercentage={false}
              size="small"
              color="primary"
              animated
            />
          </div>
        )}

        {/* Error Message */}
        {file.status === 'error' && file.error && (
          <div className={styles.errorText} role="alert">
            <svg className={styles.errorIcon} fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
            <span>{file.error}</span>
          </div>
        )}

        {/* Success Message */}
        {file.status === 'success' && (
          <div className={styles.successText}>
            <svg className={styles.successIcon} fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
            </svg>
            <span>Upload concluído</span>
          </div>
        )}
      </div>

      {/* Remove Button */}
      {file.status !== 'uploading' && (
        <button
          type="button"
          onClick={handleRemove}
          onKeyDown={handleKeyDown}
          className={styles.removeButton}
          disabled={disabled}
          aria-label={`Remover ${file.name}`}
          title="Remover arquivo"
        >
          <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      )}
    </div>
  );
};

export default FilePreview;
import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { FilePreview } from '../FilePreview';
import { ProgressBar } from '../ProgressBar';
import { useFileUpload } from '../../../hooks/useFileUpload';
import { uploadService } from '../../../services/uploadService';
import styles from './FileUpload.module.css';

interface FileUploadProps {
  propertyId: string;
  fileType: 'images' | 'videos' | 'documents';
  maxFiles?: number;
  maxSize?: number; // bytes
  disabled?: boolean;
  className?: string;
  onUploadComplete?: (files: any[]) => void;
  onError?: (error: string) => void;
}

export const FileUpload: React.FC<FileUploadProps> = ({
  propertyId,
  fileType,
  maxFiles = 10,
  maxSize = 50 * 1024 * 1024, // 50MB
  disabled = false,
  className,
  onUploadComplete,
  onError
}) => {
  const {
    uploadFiles,
    isUploading,
    error,
    addFiles,
    removeFile,
    uploadFiles: performUpload,
    clearFiles,
    retryUpload,
    getUploadSummary,
    validateFilesForUpload,
    hasFiles,
    canUpload
  } = useFileUpload(propertyId, fileType);

  // Get accepted file types for dropzone
  const getAcceptedTypes = useCallback(() => {
    const acceptMap = {
      images: {
        'image/jpeg': ['.jpg', '.jpeg'],
        'image/png': ['.png'],
        'image/gif': ['.gif'],
        'image/webp': ['.webp']
      },
      videos: {
        'video/mp4': ['.mp4'],
        'video/webm': ['.webm'],
        'video/quicktime': ['.mov'],
        'video/avi': ['.avi']
      },
      documents: {
        'application/pdf': ['.pdf'],
        'application/msword': ['.doc'],
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
        'text/plain': ['.txt']
      }
    };
    return acceptMap[fileType];
  }, [fileType]);

  // Handle file drop/selection
  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (disabled || isUploading) {
      return;
    }

    // Check file count limit
    const currentFileCount = uploadFiles.length;
    const newFileCount = acceptedFiles.length;
    const totalFiles = currentFileCount + newFileCount;

    if (totalFiles > maxFiles) {
      const remainingSlots = maxFiles - currentFileCount;
      if (remainingSlots > 0) {
        const limitedFiles = acceptedFiles.slice(0, remainingSlots);
        addFiles(limitedFiles);
        onError?.(
          `Máximo de ${maxFiles} arquivos permitido. Apenas ${remainingSlots} arquivos foram adicionados.`
        );
      } else {
        onError?.(
          `Máximo de ${maxFiles} arquivos atingido. Remova alguns arquivos antes de adicionar novos.`
        );
      }
      return;
    }

    addFiles(acceptedFiles);
  }, [uploadFiles.length, maxFiles, addFiles, disabled, isUploading, onError]);

  // Handle upload
  const handleUpload = useCallback(async () => {
    try {
      const validation = validateFilesForUpload();
      if (!validation.valid) {
        onError?.(validation.errors.join('; '));
        return;
      }

      const result = await performUpload();
      onUploadComplete?.(result);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro no upload';
      onError?.(errorMessage);
    }
  }, [performUpload, validateFilesForUpload, onUploadComplete, onError]);

  // Handle retry
  const handleRetry = useCallback(async () => {
    try {
      const result = await retryUpload();
      onUploadComplete?.(result);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro no upload';
      onError?.(errorMessage);
    }
  }, [retryUpload, onUploadComplete, onError]);

  // Setup dropzone
  const {
    getRootProps,
    getInputProps,
    isDragActive,
    isDragReject,
    fileRejections
  } = useDropzone({
    onDrop,
    accept: getAcceptedTypes(),
    maxSize,
    disabled: disabled || isUploading,
    multiple: maxFiles > 1
  });

  // Handle file rejections
  React.useEffect(() => {
    if (fileRejections.length > 0) {
      const errors = fileRejections.map(rejection => {
        const { file, errors } = rejection;
        const errorMessages = errors.map(error => {
          switch (error.code) {
            case 'file-too-large':
              return `muito grande (máximo: ${uploadService.formatFileSize(maxSize)})`;
            case 'file-invalid-type':
              return `tipo não suportado (aceitos: ${uploadService.getAcceptedExtensions(fileType)})`;
            case 'too-many-files':
              return `muitos arquivos (máximo: ${maxFiles})`;
            default:
              return error.message;
          }
        }).join(', ');
        return `${file.name}: ${errorMessages}`;
      });
      onError?.(errors.join('; '));
    }
  }, [fileRejections, maxSize, maxFiles, fileType, onError]);

  const summary = getUploadSummary();

  return (
    <div className={`${styles.fileUploadContainer} ${className || ''}`}>
      {/* Drop Zone */}
      <div
        {...getRootProps()}
        className={`
          ${styles.dropzone}
          ${isDragActive ? styles.dragActive : ''}
          ${isDragReject ? styles.dragReject : ''}
          ${disabled || isUploading ? styles.disabled : ''}
        `}
      >
        <input {...getInputProps()} />
        
        {/* Drop zone content */}
        <div className={styles.dropzoneContent}>
          <div className={styles.uploadIcon}>
            <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
              />
            </svg>
          </div>
          
          <div className={styles.dropzoneText}>
            {isDragActive ? (
              <p>Solte os arquivos aqui...</p>
            ) : isDragReject ? (
              <p>Alguns arquivos não são suportados</p>
            ) : (
              <>
                <p className={styles.primaryText}>
                  Clique para selecionar ou arraste {uploadService.getFileTypeDescription(fileType)}
                </p>
                <p className={styles.secondaryText}>
                  Aceitos: {uploadService.getAcceptedExtensions(fileType)} • 
                  Máximo: {uploadService.formatFileSize(maxSize)} por arquivo • 
                  Até {maxFiles} arquivo{maxFiles > 1 ? 's' : ''}
                </p>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Upload Summary */}
      {hasFiles && (
        <div className={styles.uploadSummary}>
          <div className={styles.summaryHeader}>
            <h3>Arquivos Selecionados ({summary.total})</h3>
            <div className={styles.summaryActions}>
              {summary.hasErrors && (
                <button
                  type="button"
                  onClick={handleRetry}
                  className={styles.retryButton}
                  disabled={isUploading}
                >
                  <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0V9a8 8 0 1115.356 2M15 15v5h-.582M4.644 15A8.001 8.001 0 0019.418 15m0 0V15a8 8 0 00-15.356-2" />
                  </svg>
                  Tentar Novamente
                </button>
              )}
              
              <button
                type="button"
                onClick={clearFiles}
                className={styles.clearButton}
                disabled={isUploading}
              >
                Limpar Todos
              </button>
              
              {!summary.isComplete && (
                <button
                  type="button"
                  onClick={handleUpload}
                  className={styles.uploadButton}
                  disabled={!canUpload}
                >
                  {isUploading ? 'Fazendo Upload...' : 'Fazer Upload'}
                </button>
              )}
            </div>
          </div>

          {/* Progress for batch upload */}
          {isUploading && summary.uploading > 0 && (
            <div className={styles.batchProgress}>
              <ProgressBar
                progress={uploadFiles[0]?.progress || 0}
                label="Progresso geral"
                size="medium"
                color="primary"
                animated
              />
            </div>
          )}

          {/* Status breakdown */}
          <div className={styles.statusBreakdown}>
            {summary.pending > 0 && (
              <span className={styles.statusItem}>
                ⏳ {summary.pending} aguardando
              </span>
            )}
            {summary.uploading > 0 && (
              <span className={styles.statusItem}>
                🔄 {summary.uploading} enviando
              </span>
            )}
            {summary.success > 0 && (
              <span className={styles.statusItem}>
                ✅ {summary.success} concluído{summary.success > 1 ? 's' : ''}
              </span>
            )}
            {summary.failed > 0 && (
              <span className={styles.statusItem}>
                ❌ {summary.failed} com erro
              </span>
            )}
          </div>
        </div>
      )}

      {/* File List */}
      {hasFiles && (
        <div className={styles.fileList}>
          {uploadFiles.map(file => (
            <FilePreview
              key={file.id}
              file={file}
              onRemove={removeFile}
              disabled={isUploading}
            />
          ))}
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className={styles.errorMessage} role="alert">
          <svg className={styles.errorIcon} fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
          </svg>
          <span>{error}</span>
        </div>
      )}
    </div>
  );
};

export default FileUpload;
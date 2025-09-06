import React, { useState, useEffect, useCallback } from 'react';
import { uploadService } from '../../../services/uploadService';
import { UploadedFileInfo, PropertyFilesResponse } from '../../../types/upload';
import styles from './FileList.module.css';

interface FileListProps {
  propertyId: string;
  fileType?: 'images' | 'videos' | 'documents' | 'all';
  editable?: boolean;
  showFileType?: boolean;
  className?: string;
  onFileDelete?: (fileHash: string, fileName: string) => void;
  onError?: (error: string) => void;
}

export const FileList: React.FC<FileListProps> = ({
  propertyId,
  fileType = 'all',
  editable = false,
  showFileType = true,
  className,
  onFileDelete,
  onError
}) => {
  const [files, setFiles] = useState<UploadedFileInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deletingFiles, setDeletingFiles] = useState<Set<string>>(new Set());

  // Load files from API
  const loadFiles = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      
      const response: PropertyFilesResponse = await uploadService.listPropertyFiles(propertyId);
      
      let allFiles: UploadedFileInfo[] = [];
      
      if (fileType === 'all') {
        allFiles = [
          ...response.images,
          ...response.videos, 
          ...response.documents
        ];
      } else {
        allFiles = response[fileType] || [];
      }
      
      // Sort by upload date (newest first)
      allFiles.sort((a, b) => new Date(b.uploaded_at).getTime() - new Date(a.uploaded_at).getTime());
      
      setFiles(allFiles);
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao carregar arquivos';
      setError(errorMessage);
      onError?.(errorMessage);
    } finally {
      setLoading(false);
    }
  }, [propertyId, fileType, onError]);

  // Load files on component mount and when dependencies change
  useEffect(() => {
    loadFiles();
  }, [loadFiles]);

  // Handle file deletion
  const handleDeleteFile = useCallback(async (file: UploadedFileInfo) => {
    if (!editable || deletingFiles.has(file.file_hash)) {
      return;
    }

    const confirmDelete = window.confirm(
      `Tem certeza que deseja excluir o arquivo "${file.original_filename}"?\n\nEsta ação não pode ser desfeita.`
    );

    if (!confirmDelete) {
      return;
    }

    setDeletingFiles(prev => new Set(prev).add(file.file_hash));

    try {
      await uploadService.deletePropertyFile(propertyId, file.file_hash);
      
      // Remove file from local state
      setFiles(prev => prev.filter(f => f.file_hash !== file.file_hash));
      
      // Notify parent component
      onFileDelete?.(file.file_hash, file.original_filename);
      
    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro ao excluir arquivo';
      setError(errorMessage);
      onError?.(errorMessage);
    } finally {
      setDeletingFiles(prev => {
        const newSet = new Set(prev);
        newSet.delete(file.file_hash);
        return newSet;
      });
    }
  }, [propertyId, editable, deletingFiles, onFileDelete, onError]);

  // Get file type icon
  const getFileIcon = (file: UploadedFileInfo) => {
    if (file.file_type.startsWith('image/')) {
      return (
        <svg className={styles.fileIcon} fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M4 3a2 2 0 00-2 2v10a2 2 0 002 2h12a2 2 0 002-2V5a2 2 0 00-2-2H4zm12 12H4l4-8 3 6 2-4 3 6z" clipRule="evenodd" />
        </svg>
      );
    }
    
    if (file.file_type.startsWith('video/')) {
      return (
        <svg className={styles.fileIcon} fill="currentColor" viewBox="0 0 20 20">
          <path d="M2 6a2 2 0 012-2h6a2 2 0 012 2v8a2 2 0 01-2 2H4a2 2 0 01-2-2V6zm12.553 1.106A1 1 0 0014 8v4a1 1 0 00.553.894l2 1A1 1 0 0018 13V7a1 1 0 00-1.447-.894l-2 1z" />
        </svg>
      );
    }
    
    // Document icon
    return (
      <svg className={styles.fileIcon} fill="currentColor" viewBox="0 0 20 20">
        <path fillRule="evenodd" d="M4 4a2 2 0 012-2h4.586A2 2 0 0112 2.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z" clipRule="evenodd" />
      </svg>
    );
  };

  // Get file type badge
  const getFileTypeBadge = (file: UploadedFileInfo) => {
    if (file.file_type.startsWith('image/')) {
      return { text: 'IMG', className: styles.typeImage };
    }
    if (file.file_type.startsWith('video/')) {
      return { text: 'VID', className: styles.typeVideo };
    }
    return { text: 'DOC', className: styles.typeDocument };
  };

  // Format date for display
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR', {
      day: '2-digit',
      month: '2-digit', 
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  if (loading) {
    return (
      <div className={`${styles.fileListContainer} ${className || ''}`}>
        <div className={styles.loadingState}>
          <div className={styles.spinner} />
          <p>Carregando arquivos...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className={`${styles.fileListContainer} ${className || ''}`}>
        <div className={styles.errorState}>
          <svg className={styles.errorIcon} fill="currentColor" viewBox="0 0 20 20">
            <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
          </svg>
          <div>
            <h3>Erro ao carregar arquivos</h3>
            <p>{error}</p>
            <button 
              type="button"
              onClick={loadFiles}
              className={styles.retryButton}
            >
              Tentar Novamente
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (files.length === 0) {
    return (
      <div className={`${styles.fileListContainer} ${className || ''}`}>
        <div className={styles.emptyState}>
          <svg className={styles.emptyIcon} fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <h3>Nenhum arquivo encontrado</h3>
          <p>
            {fileType === 'all' 
              ? 'Nenhum arquivo foi enviado para esta propriedade.'
              : `Nenhum arquivo do tipo "${uploadService.getFileTypeDescription(fileType)}" foi encontrado.`
            }
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className={`${styles.fileListContainer} ${className || ''}`}>
      <div className={styles.fileList}>
        {files.map(file => {
          const typeBadge = getFileTypeBadge(file);
          const isDeleting = deletingFiles.has(file.file_hash);
          
          return (
            <div 
              key={file.file_hash} 
              className={`${styles.fileItem} ${isDeleting ? styles.deleting : ''}`}
            >
              {/* File preview/icon */}
              <div className={styles.filePreview}>
                {file.file_type.startsWith('image/') && file.file_path ? (
                  <img 
                    src={file.file_path}
                    alt={file.original_filename}
                    className={styles.thumbnail}
                    onError={(e) => {
                      // Fallback to icon if image fails to load
                      e.currentTarget.style.display = 'none';
                    }}
                  />
                ) : (
                  <div className={`${styles.fileIconContainer} ${typeBadge.className}`}>
                    {getFileIcon(file)}
                  </div>
                )}
                
                {isDeleting && (
                  <div className={styles.deletingOverlay}>
                    <div className={styles.spinner} />
                  </div>
                )}
              </div>

              {/* File info */}
              <div className={styles.fileInfo}>
                <div className={styles.fileName} title={file.original_filename}>
                  {file.original_filename}
                </div>
                
                <div className={styles.fileDetails}>
                  <span className={styles.fileSize}>
                    {uploadService.formatFileSize(file.file_size)}
                  </span>
                  
                  {showFileType && (
                    <span className={`${styles.fileType} ${typeBadge.className}`}>
                      {typeBadge.text}
                    </span>
                  )}
                  
                  <span className={styles.uploadDate}>
                    {formatDate(file.uploaded_at)}
                  </span>
                </div>
                
                {file.file_path && (
                  <a 
                    href={file.file_path}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={styles.downloadLink}
                  >
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3M3 17V7a2 2 0 012-2h6l2 2h6a2 2 0 012 2v10a2 2 0 01-2 2H5a2 2 0 01-2-2z" />
                    </svg>
                    Baixar
                  </a>
                )}
              </div>

              {/* Actions */}
              {editable && (
                <div className={styles.fileActions}>
                  <button
                    type="button"
                    onClick={() => handleDeleteFile(file)}
                    className={styles.deleteButton}
                    disabled={isDeleting}
                    aria-label={`Excluir ${file.original_filename}`}
                    title="Excluir arquivo"
                  >
                    <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                  </button>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Summary */}
      {files.length > 0 && (
        <div className={styles.fileSummary}>
          {files.length} arquivo{files.length > 1 ? 's' : ''} • Total: {' '}
          {uploadService.formatFileSize(files.reduce((total, file) => total + file.file_size, 0))}
        </div>
      )}
    </div>
  );
};

export default FileList;
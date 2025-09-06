import { useState, useCallback, useEffect } from 'react';
import { uploadService } from '../services/uploadService';
import { UploadFile, UploadedFileInfo } from '../types/upload';

export const useFileUpload = (
  propertyId: string,
  fileType: 'images' | 'videos' | 'documents'
) => {
  const [uploadFiles, setUploadFiles] = useState<UploadFile[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Clean up preview URLs when component unmounts
  useEffect(() => {
    return () => {
      uploadFiles.forEach(file => {
        if (file.preview) {
          URL.revokeObjectURL(file.preview);
        }
      });
    };
  }, []);

  const addFiles = useCallback((newFiles: File[]) => {
    if (!newFiles || newFiles.length === 0) {
      return;
    }

    const processedFiles: UploadFile[] = newFiles.map(file => ({
      ...file,
      id: `${file.name}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      progress: 0,
      status: 'pending',
      preview: file.type.startsWith('image/') 
        ? URL.createObjectURL(file) 
        : undefined
    } as UploadFile));

    setUploadFiles(prev => [...prev, ...processedFiles]);
    setError(null); // Clear any previous errors
  }, []);

  const removeFile = useCallback((fileId: string) => {
    setUploadFiles(prev => {
      // Find the file to remove and clean up its preview URL
      const fileToRemove = prev.find(f => f.id === fileId);
      if (fileToRemove?.preview) {
        URL.revokeObjectURL(fileToRemove.preview);
      }
      
      // Return filtered array
      return prev.filter(f => f.id !== fileId);
    });
    
    // Clear error if no files left
    setUploadFiles(current => {
      if (current.filter(f => f.id !== fileId).length === 0) {
        setError(null);
      }
      return current.filter(f => f.id !== fileId);
    });
  }, []);

  const uploadFiles = useCallback(async (): Promise<UploadedFileInfo[]> => {
    if (uploadFiles.length === 0) {
      throw new Error('Nenhum arquivo selecionado para upload');
    }

    setIsUploading(true);
    setError(null);

    try {
      // Validate all files first
      const validationErrors: string[] = [];
      uploadFiles.forEach(file => {
        const validation = uploadService.validateFile(file, fileType);
        if (!validation.valid && validation.error) {
          validationErrors.push(`${file.name}: ${validation.error}`);
        }
      });

      if (validationErrors.length > 0) {
        throw new Error(validationErrors.join('; '));
      }

      // Update all files status to uploading
      setUploadFiles(prev => 
        prev.map(f => ({ 
          ...f, 
          status: 'uploading' as const,
          progress: 0,
          error: undefined
        }))
      );

      // Upload files with progress tracking
      const result = await uploadService.uploadPropertyFiles(
        propertyId,
        uploadFiles,
        fileType,
        (progressEvent) => {
          if (progressEvent.total) {
            const percentage = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            
            // Update progress for all files (since we upload as batch)
            setUploadFiles(prev =>
              prev.map(f => ({
                ...f,
                progress: percentage
              }))
            );
          }
        }
      );

      // Update all files status to success
      setUploadFiles(prev =>
        prev.map(f => ({ 
          ...f, 
          status: 'success' as const, 
          progress: 100,
          error: undefined
        }))
      );

      return result;

    } catch (err) {
      const errorMessage = err instanceof Error ? err.message : 'Erro desconhecido no upload';
      setError(errorMessage);
      
      // Update all files status to error
      setUploadFiles(prev =>
        prev.map(f => ({ 
          ...f, 
          status: 'error' as const, 
          error: errorMessage 
        }))
      );
      
      throw err;
    } finally {
      setIsUploading(false);
    }
  }, [uploadFiles, propertyId, fileType]);

  const clearFiles = useCallback(() => {
    // Clean up all preview URLs
    uploadFiles.forEach(file => {
      if (file.preview) {
        URL.revokeObjectURL(file.preview);
      }
    });
    
    setUploadFiles([]);
    setError(null);
  }, [uploadFiles]);

  const retryUpload = useCallback(async (): Promise<UploadedFileInfo[]> => {
    // Reset error states and retry upload
    setUploadFiles(prev => 
      prev.map(f => ({ 
        ...f, 
        status: 'pending' as const,
        progress: 0,
        error: undefined
      }))
    );
    setError(null);
    
    return uploadFiles();
  }, [uploadFiles]);

  const getUploadSummary = useCallback(() => {
    const total = uploadFiles.length;
    const pending = uploadFiles.filter(f => f.status === 'pending').length;
    const uploading = uploadFiles.filter(f => f.status === 'uploading').length;
    const success = uploadFiles.filter(f => f.status === 'success').length;
    const failed = uploadFiles.filter(f => f.status === 'error').length;
    
    return {
      total,
      pending,
      uploading, 
      success,
      failed,
      isComplete: success === total && total > 0,
      hasErrors: failed > 0
    };
  }, [uploadFiles]);

  const validateFilesForUpload = useCallback((): { valid: boolean; errors: string[] } => {
    if (uploadFiles.length === 0) {
      return { valid: false, errors: ['Nenhum arquivo selecionado'] };
    }

    const errors: string[] = [];
    
    uploadFiles.forEach(file => {
      const validation = uploadService.validateFile(file, fileType);
      if (!validation.valid && validation.error) {
        errors.push(`${file.name}: ${validation.error}`);
      }
    });

    return {
      valid: errors.length === 0,
      errors
    };
  }, [uploadFiles, fileType]);

  return {
    // State
    uploadFiles,
    isUploading,
    error,
    
    // Actions
    addFiles,
    removeFile,
    uploadFiles,
    clearFiles,
    retryUpload,
    
    // Computed values
    getUploadSummary,
    validateFilesForUpload,
    
    // Helper values
    hasFiles: uploadFiles.length > 0,
    canUpload: uploadFiles.length > 0 && !isUploading
  };
};
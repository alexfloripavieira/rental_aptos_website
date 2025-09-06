import axios, { AxiosProgressEvent } from 'axios';
import { UploadedFileInfo, FileValidationResult, UploadResponse, PropertyFilesResponse, ApiResponse } from '../types/upload';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export class UploadService {
  private api = axios.create({
    baseURL: `${API_BASE_URL}/api/v1/upload`,
    timeout: 300000, // 5 minutes for large files
  });

  async uploadPropertyFiles(
    propertyId: string,
    files: File[],
    fileType: 'images' | 'videos' | 'documents',
    onProgress?: (progress: AxiosProgressEvent) => void
  ): Promise<UploadedFileInfo[]> {
    
    if (!files || files.length === 0) {
      throw new Error('Nenhum arquivo selecionado');
    }

    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });

    try {
      const response = await this.api.post<ApiResponse<UploadResponse>>(
        `/properties/${propertyId}/${fileType}`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
          onUploadProgress: onProgress,
        }
      );

      if (response.data.success && response.data.data) {
        return response.data.data.uploaded_files;
      } else {
        throw new Error(response.data.message || 'Upload failed');
      }
    } catch (error) {
      console.error('Upload error:', error);
      
      if (axios.isAxiosError(error)) {
        const errorMessage = error.response?.data?.detail || 
                            error.response?.data?.message || 
                            error.message;
        throw new Error(`Erro no upload: ${errorMessage}`);
      }
      throw error;
    }
  }

  async deletePropertyFile(
    propertyId: string,
    fileHash: string
  ): Promise<void> {
    try {
      const response = await this.api.delete<ApiResponse>(
        `/properties/${propertyId}/files/${fileHash}`
      );
      
      if (!response.data.success) {
        throw new Error(response.data.message || 'Delete failed');
      }
    } catch (error) {
      console.error('Delete error:', error);
      
      if (axios.isAxiosError(error)) {
        const errorMessage = error.response?.data?.detail || 
                            error.response?.data?.message ||
                            'Erro ao deletar arquivo';
        throw new Error(errorMessage);
      }
      throw error;
    }
  }

  async listPropertyFiles(propertyId: string): Promise<PropertyFilesResponse> {
    try {
      const response = await this.api.get<ApiResponse<PropertyFilesResponse>>(
        `/properties/${propertyId}/files`
      );
      
      if (response.data.success && response.data.data) {
        return response.data.data;
      } else {
        throw new Error(response.data.message || 'List failed');
      }
    } catch (error) {
      console.error('List files error:', error);
      
      if (axios.isAxiosError(error)) {
        const errorMessage = error.response?.data?.detail || 
                            'Erro ao listar arquivos';
        throw new Error(errorMessage);
      }
      throw error;
    }
  }

  // Validate file on frontend before upload
  validateFile(
    file: File, 
    fileType: 'images' | 'videos' | 'documents',
    maxSize: number = 50 * 1024 * 1024 // 50MB default
  ): FileValidationResult {
    
    // Check if file exists
    if (!file) {
      return { valid: false, error: 'Arquivo inválido' };
    }

    // Check file size
    if (file.size > maxSize) {
      const maxSizeMB = Math.round(maxSize / 1024 / 1024);
      return {
        valid: false,
        error: `Arquivo muito grande. Máximo: ${maxSizeMB}MB`
      };
    }

    // Check for empty files
    if (file.size === 0) {
      return {
        valid: false,
        error: 'Arquivo vazio não é permitido'
      };
    }

    // Check file type
    const allowedTypes = {
      images: ['image/jpeg', 'image/png', 'image/gif', 'image/webp'],
      videos: ['video/mp4', 'video/webm', 'video/quicktime', 'video/avi'],
      documents: [
        'application/pdf', 
        'application/msword', 
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'text/plain'
      ]
    };

    const allowed = allowedTypes[fileType];
    if (!allowed.includes(file.type)) {
      const typeNames = {
        images: 'imagens (JPEG, PNG, GIF, WebP)',
        videos: 'vídeos (MP4, WebM, QuickTime, AVI)', 
        documents: 'documentos (PDF, DOC, DOCX, TXT)'
      };
      
      return {
        valid: false,
        error: `Tipo de arquivo não permitido. Permitidos: ${typeNames[fileType]}`
      };
    }

    // Check filename security
    if (!file.name || file.name.trim() === '') {
      return {
        valid: false,
        error: 'Nome de arquivo não pode estar vazio'
      };
    }

    if (file.name.includes('..') || file.name.includes('/') || file.name.includes('\\')) {
      return {
        valid: false,
        error: 'Nome de arquivo contém caracteres inválidos'
      };
    }

    // Check for executable extensions
    const dangerousExtensions = ['.exe', '.bat', '.sh', '.php', '.jsp', '.asp', '.js', '.vbs'];
    const fileExtension = file.name.toLowerCase().split('.').pop();
    if (fileExtension && dangerousExtensions.includes(`.${fileExtension}`)) {
      return {
        valid: false,
        error: 'Tipo de arquivo não permitido por segurança'
      };
    }

    // Check filename length
    if (file.name.length > 255) {
      return {
        valid: false,
        error: 'Nome do arquivo muito longo (máximo 255 caracteres)'
      };
    }

    return { valid: true };
  }

  // Helper method to format file size
  formatFileSize(bytes: number): string {
    if (bytes === 0) return '0 B';
    
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
  }

  // Get file type description for UI
  getFileTypeDescription(fileType: 'images' | 'videos' | 'documents'): string {
    const descriptions = {
      images: 'imagens',
      videos: 'vídeos',
      documents: 'documentos'
    };
    
    return descriptions[fileType];
  }

  // Get accepted file extensions for display
  getAcceptedExtensions(fileType: 'images' | 'videos' | 'documents'): string {
    const extensions = {
      images: 'JPEG, PNG, GIF, WebP',
      videos: 'MP4, WebM, MOV, AVI',
      documents: 'PDF, DOC, DOCX, TXT'
    };
    
    return extensions[fileType];
  }
}

// Singleton instance
export const uploadService = new UploadService();
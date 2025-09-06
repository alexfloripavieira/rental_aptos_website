export interface UploadFile extends File {
  id: string;
  preview?: string;
  progress: number;
  status: 'pending' | 'uploading' | 'success' | 'error';
  error?: string;
}

export interface UploadedFileInfo {
  filename: string;
  original_name: string;
  path: string;
  size: number;
  hash: string;
  type: 'image' | 'video' | 'document';
  mime_type: string;
  uploaded_at: string;
  thumbnails?: {
    thumb_150: string;
    thumb_300: string;
    thumb_600: string;
    thumb_800: string;
  };
}

export interface FileUploadProps {
  propertyId: string;
  fileType: 'images' | 'videos' | 'documents';
  maxFiles?: number;
  maxFileSize?: number; // in bytes
  acceptedTypes?: string[];
  onUploadComplete?: (files: UploadedFileInfo[]) => void;
  onUploadError?: (error: string) => void;
  existingFiles?: UploadedFileInfo[];
  disabled?: boolean;
  className?: string;
}

export interface UploadProgress {
  loaded: number;
  total: number;
  percentage: number;
}

export interface FileValidationResult {
  valid: boolean;
  error?: string;
}

export interface PropertyFilesResponse {
  images: UploadedFileInfo[];
  videos: UploadedFileInfo[];
  documents: UploadedFileInfo[];
  summary: {
    total_images: number;
    total_videos: number;
    total_documents: number;
    total_files: number;
  };
}

// API Response types
export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  message?: string;
  errors?: string[];
}

export interface UploadResponse {
  uploaded_files: UploadedFileInfo[];
  total_images?: number;
  total_videos?: number;
  total_documents?: number;
  thumbnails_generated?: number;
}
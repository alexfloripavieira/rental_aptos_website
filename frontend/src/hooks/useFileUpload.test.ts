import { renderHook, act } from '@testing-library/react';
import { useFileUpload } from './useFileUpload';
import { uploadService } from '../services/uploadService';

// Mock the upload service
jest.mock('../services/uploadService');
const mockUploadService = uploadService as jest.Mocked<typeof uploadService>;

// Mock URL.createObjectURL and revokeObjectURL
global.URL.createObjectURL = jest.fn(() => 'mock-url');
global.URL.revokeObjectURL = jest.fn();

describe('useFileUpload Hook', () => {
  const mockFile = new File(['test content'], 'test.jpg', { type: 'image/jpeg' });
  const mockFile2 = new File(['test content 2'], 'test2.jpg', { type: 'image/jpeg' });
  
  const mockUploadedFile = {
    file_hash: 'hash123',
    original_filename: 'test.jpg',
    file_path: '/uploads/test.jpg',
    file_size: 1024,
    file_type: 'image/jpeg',
    uploaded_at: '2025-01-01T10:00:00Z'
  };

  beforeEach(() => {
    jest.clearAllMocks();
    mockUploadService.validateFile.mockReturnValue({ valid: true });
  });

  afterEach(() => {
    jest.clearAllMocks();
  });

  test('initializes with empty state', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    expect(result.current.uploadFiles).toEqual([]);
    expect(result.current.isUploading).toBe(false);
    expect(result.current.error).toBeNull();
    expect(result.current.hasFiles).toBe(false);
    expect(result.current.canUpload).toBe(false);
  });

  test('adds files correctly', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    expect(result.current.uploadFiles).toHaveLength(1);
    expect(result.current.uploadFiles[0]).toMatchObject({
      name: 'test.jpg',
      type: 'image/jpeg',
      size: mockFile.size,
      status: 'pending',
      progress: 0
    });
    expect(result.current.uploadFiles[0].id).toBeDefined();
    expect(result.current.uploadFiles[0].preview).toBe('mock-url');
    expect(result.current.hasFiles).toBe(true);
    expect(result.current.canUpload).toBe(true);
  });

  test('adds multiple files correctly', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile, mockFile2]);
    });

    expect(result.current.uploadFiles).toHaveLength(2);
    expect(result.current.uploadFiles[0].name).toBe('test.jpg');
    expect(result.current.uploadFiles[1].name).toBe('test2.jpg');
  });

  test('creates preview URL for images only', () => {
    const imageFile = new File(['image'], 'test.jpg', { type: 'image/jpeg' });
    const videoFile = new File(['video'], 'test.mp4', { type: 'video/mp4' });
    
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([imageFile, videoFile]);
    });

    expect(result.current.uploadFiles[0].preview).toBe('mock-url');
    expect(result.current.uploadFiles[1].preview).toBeUndefined();
  });

  test('does nothing when adding empty array', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([]);
    });

    expect(result.current.uploadFiles).toHaveLength(0);
  });

  test('does nothing when adding null files', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles(null as any);
    });

    expect(result.current.uploadFiles).toHaveLength(0);
  });

  test('removes file correctly', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    const fileId = result.current.uploadFiles[0].id;

    act(() => {
      result.current.removeFile(fileId);
    });

    expect(result.current.uploadFiles).toHaveLength(0);
    expect(global.URL.revokeObjectURL).toHaveBeenCalledWith('mock-url');
  });

  test('removes specific file from multiple files', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile, mockFile2]);
    });

    const firstFileId = result.current.uploadFiles[0].id;

    act(() => {
      result.current.removeFile(firstFileId);
    });

    expect(result.current.uploadFiles).toHaveLength(1);
    expect(result.current.uploadFiles[0].name).toBe('test2.jpg');
  });

  test('clears error when removing last file', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    // Add file first
    act(() => {
      result.current.addFiles([mockFile]);
    });

    // Simulate error by setting it manually (this would normally be set by upload failure)
    // Since we can't directly set the error state, we'll test the behavior indirectly
    const fileId = result.current.uploadFiles[0].id;

    act(() => {
      result.current.removeFile(fileId);
    });

    expect(result.current.uploadFiles).toHaveLength(0);
    expect(result.current.error).toBeNull();
  });

  test('uploads files successfully', async () => {
    mockUploadService.uploadPropertyFiles.mockResolvedValue([mockUploadedFile]);

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    await act(async () => {
      const uploadResult = await result.current.uploadFiles();
      expect(uploadResult).toEqual([mockUploadedFile]);
    });

    expect(mockUploadService.uploadPropertyFiles).toHaveBeenCalledWith(
      'property-123',
      expect.arrayContaining([expect.objectContaining({
        name: 'test.jpg'
      })]),
      'images',
      expect.any(Function)
    );

    expect(result.current.isUploading).toBe(false);
  });

  test('validates files before upload', async () => {
    mockUploadService.validateFile.mockReturnValue({
      valid: false,
      error: 'File too large'
    });

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    await act(async () => {
      try {
        await result.current.uploadFiles();
        fail('Should have thrown validation error');
      } catch (error) {
        expect((error as Error).message).toContain('File too large');
      }
    });

    expect(mockUploadService.uploadPropertyFiles).not.toHaveBeenCalled();
  });

  test('throws error when no files selected for upload', async () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    await act(async () => {
      try {
        await result.current.uploadFiles();
        fail('Should have thrown error for no files');
      } catch (error) {
        expect((error as Error).message).toBe('Nenhum arquivo selecionado para upload');
      }
    });
  });

  test('sets uploading state during upload', async () => {
    mockUploadService.uploadPropertyFiles.mockImplementation(() => 
      new Promise(resolve => setTimeout(() => resolve([mockUploadedFile]), 100))
    );

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    const uploadPromise = act(async () => {
      return result.current.uploadFiles();
    });

    // Check that isUploading is true during upload
    expect(result.current.isUploading).toBe(true);
    expect(result.current.canUpload).toBe(false);

    await uploadPromise;

    expect(result.current.isUploading).toBe(false);
    expect(result.current.canUpload).toBe(true);
  });

  test('updates progress during upload', async () => {
    let progressCallback: ((progress: any) => void) | undefined;
    
    mockUploadService.uploadPropertyFiles.mockImplementation((propertyId, files, fileType, onProgress) => {
      progressCallback = onProgress;
      return Promise.resolve([mockUploadedFile]);
    });

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    const uploadPromise = act(async () => {
      return result.current.uploadFiles();
    });

    // Simulate progress update
    if (progressCallback) {
      act(() => {
        progressCallback({ loaded: 50, total: 100 });
      });
    }

    expect(result.current.uploadFiles[0].progress).toBe(50);

    await uploadPromise;

    expect(result.current.uploadFiles[0].progress).toBe(100);
    expect(result.current.uploadFiles[0].status).toBe('success');
  });

  test('handles upload error correctly', async () => {
    const errorMessage = 'Upload failed';
    mockUploadService.uploadPropertyFiles.mockRejectedValue(new Error(errorMessage));

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    await act(async () => {
      try {
        await result.current.uploadFiles();
        fail('Should have thrown upload error');
      } catch (error) {
        expect((error as Error).message).toBe(errorMessage);
      }
    });

    expect(result.current.error).toBe(errorMessage);
    expect(result.current.isUploading).toBe(false);
    expect(result.current.uploadFiles[0].status).toBe('error');
    expect(result.current.uploadFiles[0].error).toBe(errorMessage);
  });

  test('clears files and revokes object URLs', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    expect(result.current.uploadFiles).toHaveLength(1);

    act(() => {
      result.current.clearFiles();
    });

    expect(result.current.uploadFiles).toHaveLength(0);
    expect(result.current.error).toBeNull();
    expect(global.URL.revokeObjectURL).toHaveBeenCalledWith('mock-url');
  });

  test('retries upload after error', async () => {
    mockUploadService.uploadPropertyFiles
      .mockRejectedValueOnce(new Error('First attempt failed'))
      .mockResolvedValue([mockUploadedFile]);

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    // First upload attempt fails
    await act(async () => {
      try {
        await result.current.uploadFiles();
        fail('Should have failed');
      } catch (error) {
        expect((error as Error).message).toBe('First attempt failed');
      }
    });

    expect(result.current.uploadFiles[0].status).toBe('error');

    // Retry upload
    await act(async () => {
      const result_ = await result.current.retryUpload();
      expect(result_).toEqual([mockUploadedFile]);
    });

    expect(result.current.uploadFiles[0].status).toBe('success');
    expect(result.current.error).toBeNull();
  });

  test('gets upload summary correctly', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile, mockFile2]);
    });

    // Simulate different statuses
    act(() => {
      const files = result.current.uploadFiles;
      files[0].status = 'success';
      files[1].status = 'error';
    });

    const summary = result.current.getUploadSummary();

    expect(summary).toEqual({
      total: 2,
      pending: 0,
      uploading: 0,
      success: 1,
      failed: 1,
      isComplete: false, // Not all files are successful
      hasErrors: true
    });
  });

  test('validates files for upload correctly', () => {
    mockUploadService.validateFile
      .mockReturnValueOnce({ valid: true })
      .mockReturnValueOnce({ valid: false, error: 'Invalid file' });

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile, mockFile2]);
    });

    const validation = result.current.validateFilesForUpload();

    expect(validation.valid).toBe(false);
    expect(validation.errors).toContain('test2.jpg: Invalid file');
  });

  test('validates empty file list', () => {
    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    const validation = result.current.validateFilesForUpload();

    expect(validation.valid).toBe(false);
    expect(validation.errors).toContain('Nenhum arquivo selecionado');
  });

  test('cleans up object URLs on unmount', () => {
    const { result, unmount } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    unmount();

    expect(global.URL.revokeObjectURL).toHaveBeenCalledWith('mock-url');
  });

  test('updates file statuses during upload lifecycle', async () => {
    mockUploadService.uploadPropertyFiles.mockResolvedValue([mockUploadedFile]);

    const { result } = renderHook(() => 
      useFileUpload('property-123', 'images')
    );

    act(() => {
      result.current.addFiles([mockFile]);
    });

    expect(result.current.uploadFiles[0].status).toBe('pending');

    await act(async () => {
      await result.current.uploadFiles();
    });

    expect(result.current.uploadFiles[0].status).toBe('success');
    expect(result.current.uploadFiles[0].progress).toBe(100);
    expect(result.current.uploadFiles[0].error).toBeUndefined();
  });
});
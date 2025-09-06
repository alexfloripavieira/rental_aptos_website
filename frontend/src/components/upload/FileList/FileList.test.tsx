import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { FileList } from './index';
import { uploadService } from '../../../services/uploadService';

// Mock the upload service
jest.mock('../../../services/uploadService');
const mockUploadService = uploadService as jest.Mocked<typeof uploadService>;

// Mock window.confirm
Object.defineProperty(window, 'confirm', {
  writable: true,
  value: jest.fn()
});

describe('FileList Component', () => {
  const mockFiles = [
    {
      file_hash: 'hash1',
      original_filename: 'test-image.jpg',
      file_path: '/uploads/test-image.jpg',
      file_size: 1024 * 1024, // 1MB
      file_type: 'image/jpeg',
      uploaded_at: '2025-01-01T10:00:00Z'
    },
    {
      file_hash: 'hash2',
      original_filename: 'test-video.mp4',
      file_path: '/uploads/test-video.mp4',
      file_size: 10 * 1024 * 1024, // 10MB
      file_type: 'video/mp4',
      uploaded_at: '2025-01-01T11:00:00Z'
    },
    {
      file_hash: 'hash3',
      original_filename: 'test-document.pdf',
      file_path: '/uploads/test-document.pdf',
      file_size: 2 * 1024 * 1024, // 2MB
      file_type: 'application/pdf',
      uploaded_at: '2025-01-01T12:00:00Z'
    }
  ];

  const defaultProps = {
    propertyId: 'test-property-123',
    onFileDelete: jest.fn(),
    onError: jest.fn()
  };

  beforeEach(() => {
    jest.clearAllMocks();
    mockUploadService.formatFileSize.mockImplementation((bytes: number) => {
      if (bytes === 0) return '0 B';
      const k = 1024;
      const sizes = ['B', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
    });
    mockUploadService.getFileTypeDescription.mockImplementation((type) => {
      const descriptions = {
        images: 'imagens',
        videos: 'vídeos',
        documents: 'documentos'
      };
      return descriptions[type] || type;
    });
  });

  test('shows loading state initially', () => {
    mockUploadService.listPropertyFiles.mockImplementation(() => new Promise(() => {}));
    
    render(<FileList {...defaultProps} />);
    
    expect(screen.getByText('Carregando arquivos...')).toBeInTheDocument();
  });

  test('displays files after loading', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [mockFiles[1]],
      documents: [mockFiles[2]]
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('test-image.jpg')).toBeInTheDocument();
      expect(screen.getByText('test-video.mp4')).toBeInTheDocument();
      expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
    });
  });

  test('filters files by type when fileType prop is specified', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [mockFiles[1]],
      documents: [mockFiles[2]]
    });

    render(<FileList {...defaultProps} fileType="images" />);

    await waitFor(() => {
      expect(screen.getByText('test-image.jpg')).toBeInTheDocument();
      expect(screen.queryByText('test-video.mp4')).not.toBeInTheDocument();
      expect(screen.queryByText('test-document.pdf')).not.toBeInTheDocument();
    });
  });

  test('shows empty state when no files found', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('Nenhum arquivo encontrado')).toBeInTheDocument();
      expect(screen.getByText('Nenhum arquivo foi enviado para esta propriedade.')).toBeInTheDocument();
    });
  });

  test('shows type-specific empty message', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} fileType="images" />);

    await waitFor(() => {
      expect(screen.getByText('Nenhum arquivo do tipo "imagens" foi encontrado.')).toBeInTheDocument();
    });
  });

  test('shows error state when loading fails', async () => {
    const errorMessage = 'Failed to load files';
    mockUploadService.listPropertyFiles.mockRejectedValue(new Error(errorMessage));

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('Erro ao carregar arquivos')).toBeInTheDocument();
      expect(screen.getByText(errorMessage)).toBeInTheDocument();
    });

    expect(defaultProps.onError).toHaveBeenCalledWith(errorMessage);
  });

  test('retry button reloads files after error', async () => {
    mockUploadService.listPropertyFiles
      .mockRejectedValueOnce(new Error('Network error'))
      .mockResolvedValue({
        images: [mockFiles[0]],
        videos: [],
        documents: []
      });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('Tentar Novamente')).toBeInTheDocument();
    });

    const retryButton = screen.getByText('Tentar Novamente');
    fireEvent.click(retryButton);

    await waitFor(() => {
      expect(screen.getByText('test-image.jpg')).toBeInTheDocument();
    });

    expect(mockUploadService.listPropertyFiles).toHaveBeenCalledTimes(2);
  });

  test('displays correct file type badges', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [mockFiles[1]],
      documents: [mockFiles[2]]
    });

    render(<FileList {...defaultProps} showFileType />);

    await waitFor(() => {
      expect(screen.getByText('IMG')).toBeInTheDocument();
      expect(screen.getByText('VID')).toBeInTheDocument();
      expect(screen.getByText('DOC')).toBeInTheDocument();
    });
  });

  test('hides file type badges when showFileType is false', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} showFileType={false} />);

    await waitFor(() => {
      expect(screen.queryByText('IMG')).not.toBeInTheDocument();
    });
  });

  test('formats file sizes correctly', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [mockFiles[1]],
      documents: [mockFiles[2]]
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('1 MB')).toBeInTheDocument(); // image
      expect(screen.getByText('10 MB')).toBeInTheDocument(); // video
      expect(screen.getByText('2 MB')).toBeInTheDocument(); // document
    });
  });

  test('formats dates correctly', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      // Should show formatted Brazilian date
      expect(screen.getByText('01/01/2025, 10:00')).toBeInTheDocument();
    });
  });

  test('shows download links for files with paths', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      const downloadLink = screen.getByText('Baixar');
      expect(downloadLink).toBeInTheDocument();
      expect(downloadLink.closest('a')).toHaveAttribute('href', '/uploads/test-image.jpg');
      expect(downloadLink.closest('a')).toHaveAttribute('target', '_blank');
      expect(downloadLink.closest('a')).toHaveAttribute('rel', 'noopener noreferrer');
    });
  });

  test('shows delete button when editable is true', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} editable />);

    await waitFor(() => {
      const deleteButton = screen.getByLabelText('Excluir test-image.jpg');
      expect(deleteButton).toBeInTheDocument();
    });
  });

  test('hides delete button when editable is false', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} editable={false} />);

    await waitFor(() => {
      expect(screen.queryByLabelText('Excluir test-image.jpg')).not.toBeInTheDocument();
    });
  });

  test('handles file deletion with confirmation', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });
    mockUploadService.deletePropertyFile.mockResolvedValue();
    (window.confirm as jest.Mock).mockReturnValue(true);

    render(<FileList {...defaultProps} editable />);

    await waitFor(() => {
      const deleteButton = screen.getByLabelText('Excluir test-image.jpg');
      fireEvent.click(deleteButton);
    });

    expect(window.confirm).toHaveBeenCalledWith(
      expect.stringContaining('Tem certeza que deseja excluir o arquivo "test-image.jpg"?')
    );

    await waitFor(() => {
      expect(mockUploadService.deletePropertyFile).toHaveBeenCalledWith('test-property-123', 'hash1');
    });

    expect(defaultProps.onFileDelete).toHaveBeenCalledWith('hash1', 'test-image.jpg');
  });

  test('does not delete file when confirmation is cancelled', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });
    (window.confirm as jest.Mock).mockReturnValue(false);

    render(<FileList {...defaultProps} editable />);

    await waitFor(() => {
      const deleteButton = screen.getByLabelText('Excluir test-image.jpg');
      fireEvent.click(deleteButton);
    });

    expect(window.confirm).toHaveBeenCalled();
    expect(mockUploadService.deletePropertyFile).not.toHaveBeenCalled();
    expect(defaultProps.onFileDelete).not.toHaveBeenCalled();
  });

  test('handles delete error gracefully', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });
    mockUploadService.deletePropertyFile.mockRejectedValue(new Error('Delete failed'));
    (window.confirm as jest.Mock).mockReturnValue(true);

    render(<FileList {...defaultProps} editable />);

    await waitFor(() => {
      const deleteButton = screen.getByLabelText('Excluir test-image.jpg');
      fireEvent.click(deleteButton);
    });

    await waitFor(() => {
      expect(defaultProps.onError).toHaveBeenCalledWith('Delete failed');
    });

    // File should still be visible since deletion failed
    expect(screen.getByText('test-image.jpg')).toBeInTheDocument();
  });

  test('disables delete button while deleting', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0], mockFiles[1]],
      videos: [],
      documents: []
    });
    mockUploadService.deletePropertyFile.mockImplementation(() => new Promise(resolve => {
      setTimeout(resolve, 100);
    }));
    (window.confirm as jest.Mock).mockReturnValue(true);

    render(<FileList {...defaultProps} editable />);

    await waitFor(() => {
      const deleteButton = screen.getByLabelText('Excluir test-image.jpg');
      fireEvent.click(deleteButton);
    });

    // Button should be disabled while deleting
    await waitFor(() => {
      const deleteButton = screen.getByLabelText('Excluir test-image.jpg');
      expect(deleteButton).toBeDisabled();
    });
  });

  test('shows file summary with count and total size', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [mockFiles[1]],
      documents: [mockFiles[2]]
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('3 arquivos • Total: 13 MB')).toBeInTheDocument();
    });
  });

  test('shows singular form for single file', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [mockFiles[0]],
      videos: [],
      documents: []
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      expect(screen.getByText('1 arquivo • Total: 1 MB')).toBeInTheDocument();
    });
  });

  test('applies custom className', async () => {
    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [],
      videos: [],
      documents: []
    });

    const { container } = render(<FileList {...defaultProps} className="custom-class" />);

    await waitFor(() => {
      expect(container.firstChild).toHaveClass('custom-class');
    });
  });

  test('sorts files by upload date (newest first)', async () => {
    const unsortedFiles = [
      { ...mockFiles[0], uploaded_at: '2025-01-01T10:00:00Z' },
      { ...mockFiles[1], uploaded_at: '2025-01-01T12:00:00Z' }, // newest
      { ...mockFiles[2], uploaded_at: '2025-01-01T11:00:00Z' }
    ];

    mockUploadService.listPropertyFiles.mockResolvedValue({
      images: [unsortedFiles[0]],
      videos: [unsortedFiles[1]],
      documents: [unsortedFiles[2]]
    });

    render(<FileList {...defaultProps} />);

    await waitFor(() => {
      const fileItems = screen.getAllByText(/test-/);
      // Should be sorted by date, newest first
      expect(fileItems[0]).toHaveTextContent('test-video.mp4'); // 12:00
      expect(fileItems[1]).toHaveTextContent('test-document.pdf'); // 11:00
      expect(fileItems[2]).toHaveTextContent('test-image.jpg'); // 10:00
    });
  });
});
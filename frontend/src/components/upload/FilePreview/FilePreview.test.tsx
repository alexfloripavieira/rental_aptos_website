import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { FilePreview } from './index';
import { UploadFile } from '../../../types/upload';

// Mock URL.createObjectURL and revokeObjectURL
global.URL.createObjectURL = jest.fn(() => 'mock-url');
global.URL.revokeObjectURL = jest.fn();

// Mock the upload service for formatFileSize
jest.mock('../../../services/uploadService', () => ({
  uploadService: {
    formatFileSize: jest.fn((bytes: number) => {
      if (bytes === 0) return '0 B';
      const k = 1024;
      const sizes = ['B', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return `${parseFloat((bytes / Math.pow(k, i)).toFixed(1))} ${sizes[i]}`;
    })
  }
}));

describe('FilePreview Component', () => {
  const mockOnRemove = jest.fn();

  const createMockFile = (overrides: Partial<UploadFile> = {}): UploadFile => ({
    id: 'test-file-id',
    name: 'test-image.jpg',
    type: 'image/jpeg',
    size: 1024 * 1024, // 1MB
    progress: 0,
    status: 'pending',
    preview: 'mock-preview-url',
    lastModified: Date.now(),
    webkitRelativePath: '',
    stream: jest.fn(),
    text: jest.fn(),
    arrayBuffer: jest.fn(),
    slice: jest.fn(),
    ...overrides
  });

  beforeEach(() => {
    jest.clearAllMocks();
  });

  test('renders image file preview with thumbnail', () => {
    const file = createMockFile({
      type: 'image/jpeg',
      name: 'test-image.jpg'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    expect(screen.getByText('test-image.jpg')).toBeInTheDocument();
    expect(screen.getByAltText('test-image.jpg')).toBeInTheDocument();
    expect(screen.getByText('1 MB')).toBeInTheDocument();
    expect(screen.getByText('IMG')).toBeInTheDocument();
  });

  test('renders video file preview with video icon', () => {
    const file = createMockFile({
      type: 'video/mp4',
      name: 'test-video.mp4',
      preview: undefined
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    expect(screen.getByText('test-video.mp4')).toBeInTheDocument();
    expect(screen.getByText('VID')).toBeInTheDocument();
    expect(screen.queryByAltText('test-video.mp4')).not.toBeInTheDocument();
  });

  test('renders document file preview with document icon', () => {
    const file = createMockFile({
      type: 'application/pdf',
      name: 'test-document.pdf',
      preview: undefined
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    expect(screen.getByText('test-document.pdf')).toBeInTheDocument();
    expect(screen.getByText('DOC')).toBeInTheDocument();
    expect(screen.queryByAltText('test-document.pdf')).not.toBeInTheDocument();
  });

  test('shows pending status icon', () => {
    const file = createMockFile({
      status: 'pending'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    // Check for pending status (clock icon)
    const statusIcon = screen.getByLabelText('Aguardando upload');
    expect(statusIcon).toBeInTheDocument();
  });

  test('shows uploading status with progress bar and loading spinner', () => {
    const file = createMockFile({
      status: 'uploading',
      progress: 45
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    // Check for uploading status icon
    const statusIcon = screen.getByLabelText('Fazendo upload');
    expect(statusIcon).toBeInTheDocument();

    // Progress bar should be visible
    expect(screen.getByRole('progressbar')).toBeInTheDocument();

    // Loading spinner should be present
    const spinner = document.querySelector('.loadingSpinner');
    expect(spinner).toBeInTheDocument();
  });

  test('shows success status with success message', () => {
    const file = createMockFile({
      status: 'success',
      progress: 100
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    // Check for success status icon
    const statusIcon = screen.getByLabelText('Upload concluído');
    expect(statusIcon).toBeInTheDocument();

    // Success message should be visible
    expect(screen.getByText('Upload concluído')).toBeInTheDocument();
  });

  test('shows error status with error message', () => {
    const file = createMockFile({
      status: 'error',
      error: 'Upload failed due to network error'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    // Check for error status icon
    const statusIcon = screen.getByLabelText('Erro no upload');
    expect(statusIcon).toBeInTheDocument();

    // Error message should be visible
    expect(screen.getByText('Upload failed due to network error')).toBeInTheDocument();
    expect(screen.getByRole('alert')).toBeInTheDocument();
  });

  test('calls onRemove when remove button is clicked', async () => {
    const user = userEvent.setup();
    const file = createMockFile({
      status: 'pending'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    const removeButton = screen.getByLabelText('Remover test-image.jpg');
    await user.click(removeButton);

    expect(mockOnRemove).toHaveBeenCalledWith('test-file-id');
    expect(mockOnRemove).toHaveBeenCalledTimes(1);
  });

  test('handles remove button keyboard interaction', async () => {
    const user = userEvent.setup();
    const file = createMockFile({
      status: 'pending'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    const removeButton = screen.getByLabelText('Remover test-image.jpg');
    
    // Test Enter key
    removeButton.focus();
    await user.keyboard('{Enter}');
    expect(mockOnRemove).toHaveBeenCalledWith('test-file-id');

    // Reset mock
    mockOnRemove.mockClear();

    // Test Space key
    await user.keyboard(' ');
    expect(mockOnRemove).toHaveBeenCalledWith('test-file-id');
  });

  test('disables remove button when disabled prop is true', () => {
    const file = createMockFile({
      status: 'pending'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} disabled />);

    const removeButton = screen.getByLabelText('Remover test-image.jpg');
    expect(removeButton).toBeDisabled();
  });

  test('does not call onRemove when disabled', async () => {
    const user = userEvent.setup();
    const file = createMockFile({
      status: 'pending'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} disabled />);

    const removeButton = screen.getByLabelText('Remover test-image.jpg');
    await user.click(removeButton);

    expect(mockOnRemove).not.toHaveBeenCalled();
  });

  test('hides remove button during upload', () => {
    const file = createMockFile({
      status: 'uploading'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    expect(screen.queryByLabelText('Remover test-image.jpg')).not.toBeInTheDocument();
  });

  test('handles image load error gracefully', () => {
    const file = createMockFile({
      type: 'image/jpeg',
      preview: 'invalid-url'
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    const image = screen.getByAltText('test-image.jpg');
    
    // Simulate image load error
    fireEvent.error(image);

    // Image should be hidden after error
    expect(image).toHaveStyle('display: none');
  });

  test('applies correct CSS classes based on file status', () => {
    const { rerender } = render(
      <FilePreview file={createMockFile({ status: 'pending' })} onRemove={mockOnRemove} />
    );

    let container = document.querySelector('.filePreview');
    expect(container).toHaveClass('pending');

    rerender(
      <FilePreview file={createMockFile({ status: 'uploading' })} onRemove={mockOnRemove} />
    );
    container = document.querySelector('.filePreview');
    expect(container).toHaveClass('uploading');

    rerender(
      <FilePreview file={createMockFile({ status: 'success' })} onRemove={mockOnRemove} />
    );
    container = document.querySelector('.filePreview');
    expect(container).toHaveClass('success');

    rerender(
      <FilePreview file={createMockFile({ status: 'error' })} onRemove={mockOnRemove} />
    );
    container = document.querySelector('.filePreview');
    expect(container).toHaveClass('error');
  });

  test('displays correct file type badges', () => {
    const { rerender } = render(
      <FilePreview file={createMockFile({ type: 'image/jpeg' })} onRemove={mockOnRemove} />
    );
    expect(screen.getByText('IMG')).toHaveClass('typeImage');

    rerender(
      <FilePreview file={createMockFile({ type: 'video/mp4' })} onRemove={mockOnRemove} />
    );
    expect(screen.getByText('VID')).toHaveClass('typeVideo');

    rerender(
      <FilePreview file={createMockFile({ type: 'application/pdf' })} onRemove={mockOnRemove} />
    );
    expect(screen.getByText('DOC')).toHaveClass('typeDocument');
  });

  test('formats file size correctly', () => {
    const { rerender } = render(
      <FilePreview file={createMockFile({ size: 1024 })} onRemove={mockOnRemove} />
    );
    expect(screen.getByText('1 KB')).toBeInTheDocument();

    rerender(
      <FilePreview file={createMockFile({ size: 1024 * 1024 })} onRemove={mockOnRemove} />
    );
    expect(screen.getByText('1 MB')).toBeInTheDocument();

    rerender(
      <FilePreview file={createMockFile({ size: 1024 * 1024 * 1024 })} onRemove={mockOnRemove} />
    );
    expect(screen.getByText('1 GB')).toBeInTheDocument();
  });

  test('truncates long file names with title attribute', () => {
    const longFileName = 'very-long-file-name-that-should-be-truncated-with-ellipsis.jpg';
    const file = createMockFile({
      name: longFileName
    });

    render(<FilePreview file={file} onRemove={mockOnRemove} />);

    const fileNameElement = screen.getByText(longFileName);
    expect(fileNameElement).toHaveAttribute('title', longFileName);
  });
});
import React from 'react';
import { render, screen } from '@testing-library/react';
import { ProgressBar } from './index';

describe('ProgressBar Component', () => {
  test('renders with default props', () => {
    render(<ProgressBar progress={50} />);
    
    const progressbar = screen.getByRole('progressbar');
    expect(progressbar).toBeInTheDocument();
    expect(progressbar).toHaveAttribute('aria-valuenow', '50');
    expect(progressbar).toHaveAttribute('aria-valuemin', '0');
    expect(progressbar).toHaveAttribute('aria-valuemax', '100');
  });

  test('displays progress percentage when showPercentage is true', () => {
    render(<ProgressBar progress={75} showPercentage />);
    
    expect(screen.getByText('75%')).toBeInTheDocument();
  });

  test('hides progress percentage when showPercentage is false', () => {
    render(<ProgressBar progress={75} showPercentage={false} />);
    
    expect(screen.queryByText('75%')).not.toBeInTheDocument();
  });

  test('displays custom label when provided', () => {
    render(<ProgressBar progress={30} label="Uploading files..." />);
    
    expect(screen.getByText('Uploading files...')).toBeInTheDocument();
  });

  test('shows both label and percentage when both are enabled', () => {
    render(<ProgressBar progress={60} label="Processing" showPercentage />);
    
    expect(screen.getByText('Processing')).toBeInTheDocument();
    expect(screen.getByText('60%')).toBeInTheDocument();
  });

  test('applies correct size classes', () => {
    const { rerender } = render(<ProgressBar progress={50} size="small" />);
    let progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('small');

    rerender(<ProgressBar progress={50} size="medium" />);
    progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('medium');

    rerender(<ProgressBar progress={50} size="large" />);
    progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('large');
  });

  test('applies correct color classes', () => {
    const { rerender } = render(<ProgressBar progress={50} color="primary" />);
    let progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('primary');

    rerender(<ProgressBar progress={50} color="success" />);
    progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('success');

    rerender(<ProgressBar progress={50} color="warning" />);
    progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('warning');

    rerender(<ProgressBar progress={50} color="error" />);
    progressTrack = screen.getByRole('progressbar');
    expect(progressTrack).toHaveClass('error');
  });

  test('sets progress fill width correctly', () => {
    render(<ProgressBar progress={75} />);
    
    const progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 75%');
  });

  test('normalizes progress value to 0-100 range', () => {
    // Test negative value
    const { rerender } = render(<ProgressBar progress={-10} />);
    let progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '0');
    let progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 0%');

    // Test value over 100
    rerender(<ProgressBar progress={150} />);
    progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '100');
    progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 100%');

    // Test normal value
    rerender(<ProgressBar progress={50} />);
    progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '50');
    progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 50%');
  });

  test('shows animated class when animated is true', () => {
    render(<ProgressBar progress={50} animated />);
    
    const progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveClass('animated');
  });

  test('does not show animated class when animated is false', () => {
    render(<ProgressBar progress={50} animated={false} />);
    
    const progressFill = document.querySelector('.progressFill');
    expect(progressFill).not.toHaveClass('animated');
  });

  test('shows shine effect when animated and progress is between 0 and 100', () => {
    render(<ProgressBar progress={50} animated />);
    
    const progressShine = document.querySelector('.progressShine');
    expect(progressShine).toBeInTheDocument();
  });

  test('does not show shine effect when progress is 0', () => {
    render(<ProgressBar progress={0} animated />);
    
    const progressShine = document.querySelector('.progressShine');
    expect(progressShine).not.toBeInTheDocument();
  });

  test('does not show shine effect when progress is 100', () => {
    render(<ProgressBar progress={100} animated />);
    
    const progressShine = document.querySelector('.progressShine');
    expect(progressShine).not.toBeInTheDocument();
  });

  test('does not show shine effect when not animated', () => {
    render(<ProgressBar progress={50} animated={false} />);
    
    const progressShine = document.querySelector('.progressShine');
    expect(progressShine).not.toBeInTheDocument();
  });

  test('applies custom className', () => {
    const { container } = render(<ProgressBar progress={50} className="custom-class" />);
    
    expect(container.firstChild).toHaveClass('custom-class');
  });

  test('handles decimal progress values correctly', () => {
    render(<ProgressBar progress={33.7} showPercentage />);
    
    const progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '33.7');
    
    // Percentage should be rounded
    expect(screen.getByText('34%')).toBeInTheDocument();
    
    // Fill width should use exact value
    const progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 33.7%');
  });

  test('has correct accessibility attributes', () => {
    render(<ProgressBar progress={45} label="Upload progress" />);
    
    const progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '45');
    expect(progressbar).toHaveAttribute('aria-valuemin', '0');
    expect(progressbar).toHaveAttribute('aria-valuemax', '100');
    expect(progressbar).toHaveAttribute('aria-label', 'Upload progress');
  });

  test('uses default aria-label when no label provided', () => {
    render(<ProgressBar progress={67} />);
    
    const progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-label', 'Progress: 67%');
  });

  test('header is shown when label or percentage is enabled', () => {
    // With label only
    const { rerender } = render(<ProgressBar progress={50} label="Test" showPercentage={false} />);
    expect(document.querySelector('.progressHeader')).toBeInTheDocument();

    // With percentage only
    rerender(<ProgressBar progress={50} showPercentage />);
    expect(document.querySelector('.progressHeader')).toBeInTheDocument();

    // With both
    rerender(<ProgressBar progress={50} label="Test" showPercentage />);
    expect(document.querySelector('.progressHeader')).toBeInTheDocument();
  });

  test('header is hidden when neither label nor percentage is shown', () => {
    render(<ProgressBar progress={50} showPercentage={false} />);
    
    expect(document.querySelector('.progressHeader')).not.toBeInTheDocument();
  });

  test('rounds percentage display correctly', () => {
    const { rerender } = render(<ProgressBar progress={33.4} showPercentage />);
    expect(screen.getByText('33%')).toBeInTheDocument();

    rerender(<ProgressBar progress={33.5} showPercentage />);
    expect(screen.getByText('34%')).toBeInTheDocument();

    rerender(<ProgressBar progress={33.9} showPercentage />);
    expect(screen.getByText('34%')).toBeInTheDocument();
  });

  test('handles zero progress correctly', () => {
    render(<ProgressBar progress={0} showPercentage />);
    
    const progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '0');
    expect(screen.getByText('0%')).toBeInTheDocument();
    
    const progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 0%');
  });

  test('handles complete progress correctly', () => {
    render(<ProgressBar progress={100} showPercentage />);
    
    const progressbar = screen.getByRole('progressbar');
    expect(progressbar).toHaveAttribute('aria-valuenow', '100');
    expect(screen.getByText('100%')).toBeInTheDocument();
    
    const progressFill = document.querySelector('.progressFill');
    expect(progressFill).toHaveStyle('width: 100%');
  });
});
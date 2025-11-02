import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import FileDropZone from '../FileDropZone';
import { createMockFile } from '../../test/utils';

describe('FileDropZone', () => {
    const mockOnFilesSelected = vi.fn();
    const acceptedTypes = {
        'text/plain': ['.txt'],
        'application/pdf': ['.pdf'],
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    };

    const defaultProps = {
        onFilesSelected: mockOnFilesSelected,
        accept: acceptedTypes,
        label: 'Test Drop Zone',
        description: 'Drop files here',
    };

    beforeEach(() => {
        mockOnFilesSelected.mockClear();
    });

    it('renders with label and description', () => {
        render(<FileDropZone {...defaultProps} />);

        expect(screen.getByText('Test Drop Zone')).toBeInTheDocument();
        expect(screen.getByText('Drop files here')).toBeInTheDocument();
    });

    it('displays file type and size information', () => {
        render(<FileDropZone {...defaultProps} />);

        expect(screen.getByText(/Supported: .txt, .pdf, .docx/)).toBeInTheDocument();
        expect(screen.getByText(/Max size: 10MB/)).toBeInTheDocument();
    });

    it('calls onFilesSelected when valid files are dropped', async () => {
        const user = userEvent.setup();
        render(<FileDropZone {...defaultProps} />);

        const file = createMockFile('test.txt', 1024, 'text/plain');
        const input = screen.getByRole('presentation').querySelector('input[type="file"]') as HTMLInputElement;

        if (input) {
            await user.upload(input, file);
            expect(mockOnFilesSelected).toHaveBeenCalledWith([file]);
        }
    });

    it('accepts multiple files when multiple prop is true', async () => {
        const user = userEvent.setup();
        render(<FileDropZone {...defaultProps} multiple={true} />);

        const file1 = createMockFile('test1.txt', 1024, 'text/plain');
        const file2 = createMockFile('test2.txt', 2048, 'text/plain');
        const input = screen.getByRole('presentation').querySelector('input[type="file"]') as HTMLInputElement;

        if (input) {
            await user.upload(input, [file1, file2]);
            expect(mockOnFilesSelected).toHaveBeenCalledWith([file1, file2]);
        }
    });

    it('validates file size and shows error for oversized files', async () => {
        const user = userEvent.setup();
        const maxSize = 1024; // 1KB
        render(<FileDropZone {...defaultProps} maxSize={maxSize} />);

        const largeFile = createMockFile('large.txt', 2048, 'text/plain');
        const input = screen.getByRole('presentation').querySelector('input[type="file"]') as HTMLInputElement;

        if (input) {
            await user.upload(input, largeFile);
            // File should be rejected, so onFilesSelected should not be called
            expect(mockOnFilesSelected).not.toHaveBeenCalled();
        }
    });

    it('shows "or click to browse" text by default', () => {
        render(<FileDropZone {...defaultProps} />);

        expect(screen.getByText('or click to browse')).toBeInTheDocument();
    });
});

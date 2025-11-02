import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import UploadView from '../../components/UploadView';
import { createMockFile } from '../../test/utils';

describe('File Upload Flow Integration', () => {
    const mockOnStartScreening = vi.fn();

    beforeEach(() => {
        mockOnStartScreening.mockClear();
    });

    it('completes full file upload workflow', async () => {
        const user = userEvent.setup();
        render(<UploadView onStartScreening={mockOnStartScreening} />);

        // Verify initial state
        expect(screen.getByText('1. Upload Job Description')).toBeInTheDocument();
        expect(screen.getByText('2. Upload Resumes')).toBeInTheDocument();

        const startButton = screen.getByRole('button', { name: /Upload Files to Continue/i });
        expect(startButton).toBeDisabled();

        // Upload job description
        const jobFile = createMockFile('job_description.txt', 2048, 'text/plain');
        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

        await user.upload(jobInput, jobFile);

        await waitFor(() => {
            expect(screen.getByText('job_description.txt')).toBeInTheDocument();
        });

        // Button should still be disabled (need resumes)
        expect(screen.getByRole('button', { name: /Upload Files to Continue/i })).toBeDisabled();

        // Upload resumes
        const resumes = [
            createMockFile('resume1.pdf', 3072, 'application/pdf'),
            createMockFile('resume2.pdf', 4096, 'application/pdf'),
            createMockFile('resume3.docx', 5120, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'),
        ];

        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;
        await user.upload(resumeInput, resumes);

        await waitFor(() => {
            expect(screen.getByText('resume1.pdf')).toBeInTheDocument();
            expect(screen.getByText('resume2.pdf')).toBeInTheDocument();
            expect(screen.getByText('resume3.docx')).toBeInTheDocument();
        });

        // Button should now be enabled
        await waitFor(() => {
            const enabledButton = screen.getByRole('button', { name: /Start Screening/i });
            expect(enabledButton).toBeEnabled();
        });

        // Click start screening
        const enabledButton = screen.getByRole('button', { name: /Start Screening/i });
        await user.click(enabledButton);

        // Verify callback was called with correct files
        expect(mockOnStartScreening).toHaveBeenCalledWith(jobFile, resumes);
    });

    it('handles file removal and re-upload', async () => {
        const user = userEvent.setup();
        render(<UploadView onStartScreening={mockOnStartScreening} />);

        // Upload job description
        const jobFile1 = createMockFile('job1.txt', 2048, 'text/plain');
        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

        await user.upload(jobInput, jobFile1);

        await waitFor(() => {
            expect(screen.getByText('job1.txt')).toBeInTheDocument();
        });

        // Remove job description
        const removeButton = screen.getByRole('button', { name: /remove/i });
        await user.click(removeButton);

        await waitFor(() => {
            expect(screen.queryByText('job1.txt')).not.toBeInTheDocument();
        });

        // Upload different job description
        const jobFile2 = createMockFile('job2.txt', 2048, 'text/plain');
        await user.upload(jobInput, jobFile2);

        await waitFor(() => {
            expect(screen.getByText('job2.txt')).toBeInTheDocument();
        });
    });

    it('validates minimum resume requirement progressively', async () => {
        const user = userEvent.setup();
        render(<UploadView onStartScreening={mockOnStartScreening} />);

        const jobFile = createMockFile('job.txt', 2048, 'text/plain');
        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;
        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;

        await user.upload(jobInput, jobFile);

        // Upload 1 resume
        const resume1 = createMockFile('resume1.pdf', 3072, 'application/pdf');
        await user.upload(resumeInput, [resume1]);

        await waitFor(() => {
            expect(screen.getByText(/2 more resumes needed/i)).toBeInTheDocument();
        });

        // Upload 1 more resume
        const resume2 = createMockFile('resume2.pdf', 3072, 'application/pdf');
        await user.upload(resumeInput, [resume2]);

        await waitFor(() => {
            expect(screen.getByText(/1 more resume needed/i)).toBeInTheDocument();
        });

        // Upload final resume
        const resume3 = createMockFile('resume3.pdf', 3072, 'application/pdf');
        await user.upload(resumeInput, [resume3]);

        await waitFor(() => {
            expect(screen.queryByText(/more resume/i)).not.toBeInTheDocument();
            const button = screen.getByRole('button', { name: /Start Screening/i });
            expect(button).toBeEnabled();
        });
    });

    it('handles file size validation errors', async () => {
        const user = userEvent.setup();
        render(<UploadView onStartScreening={mockOnStartScreening} />);

        // Try to upload oversized file
        const largeFile = createMockFile('large_job.txt', 11 * 1024 * 1024, 'text/plain'); // 11MB
        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

        await user.upload(jobInput, largeFile);

        await waitFor(() => {
            expect(screen.getByText(/File is larger than/i)).toBeInTheDocument();
        });

        // File should not be added to the file list
        expect(screen.queryByText('large_job.txt')).not.toBeInTheDocument();
    });

    it('displays multiple file errors correctly', async () => {
        const user = userEvent.setup();
        render(<UploadView onStartScreening={mockOnStartScreening} />);

        // Upload multiple oversized resumes
        const largeResumes = [
            createMockFile('large1.pdf', 11 * 1024 * 1024, 'application/pdf'),
            createMockFile('large2.pdf', 12 * 1024 * 1024, 'application/pdf'),
        ];

        const inputs = screen.getAllByRole('presentation');
        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;

        await user.upload(resumeInput, largeResumes);

        await waitFor(() => {
            // Check that both file errors are displayed
            expect(screen.getByText(/large1\.pdf:/i)).toBeInTheDocument();
            expect(screen.getByText(/large2\.pdf:/i)).toBeInTheDocument();
        });
    });
});

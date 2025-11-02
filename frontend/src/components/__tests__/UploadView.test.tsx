import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import UploadView from '../UploadView';
import { createMockFile } from '../../test/utils';

describe('UploadView', () => {
    const mockOnStartScreening = vi.fn();

    const defaultProps = {
        onStartScreening: mockOnStartScreening,
    };

    beforeEach(() => {
        mockOnStartScreening.mockClear();
    });

    it('renders upload sections for job description and resumes', () => {
        render(<UploadView {...defaultProps} />);

        expect(screen.getByText('1. Upload Job Description')).toBeInTheDocument();
        expect(screen.getByText('2. Upload Resumes')).toBeInTheDocument();
    });

    it('disables start button when no files are uploaded', () => {
        render(<UploadView {...defaultProps} />);

        const button = screen.getByRole('button', { name: /Upload Files to Continue/i });
        expect(button).toBeDisabled();
    });

    it('disables start button when only job description is uploaded', async () => {
        const user = userEvent.setup();
        render(<UploadView {...defaultProps} />);

        const file = createMockFile('job.txt', 1024, 'text/plain');
        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

        if (jobInput) {
            await user.upload(jobInput, file);

            await waitFor(() => {
                const button = screen.getByRole('button', { name: /Upload Files to Continue/i });
                expect(button).toBeDisabled();
            });
        }
    });

    it('disables start button when less than 3 resumes are uploaded', async () => {
        const user = userEvent.setup();
        render(<UploadView {...defaultProps} />);

        const jobFile = createMockFile('job.txt', 1024, 'text/plain');
        const resume1 = createMockFile('resume1.txt', 1024, 'text/plain');
        const resume2 = createMockFile('resume2.txt', 1024, 'text/plain');

        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;
        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;

        if (jobInput && resumeInput) {
            await user.upload(jobInput, jobFile);
            await user.upload(resumeInput, [resume1, resume2]);

            await waitFor(() => {
                const button = screen.getByRole('button', { name: /Upload Files to Continue/i });
                expect(button).toBeDisabled();
            });
        }
    });

    it('enables start button when job description and 3+ resumes are uploaded', async () => {
        const user = userEvent.setup();
        render(<UploadView {...defaultProps} />);

        const jobFile = createMockFile('job.txt', 1024, 'text/plain');
        const resumes = [
            createMockFile('resume1.txt', 1024, 'text/plain'),
            createMockFile('resume2.txt', 1024, 'text/plain'),
            createMockFile('resume3.txt', 1024, 'text/plain'),
        ];

        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;
        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;

        if (jobInput && resumeInput) {
            await user.upload(jobInput, jobFile);
            await user.upload(resumeInput, resumes);

            await waitFor(() => {
                const button = screen.getByRole('button', { name: /Start Screening/i });
                expect(button).toBeEnabled();
            });
        }
    });

    it('calls onStartScreening with correct files when button is clicked', async () => {
        const user = userEvent.setup();
        render(<UploadView {...defaultProps} />);

        const jobFile = createMockFile('job.txt', 1024, 'text/plain');
        const resumes = [
            createMockFile('resume1.txt', 1024, 'text/plain'),
            createMockFile('resume2.txt', 1024, 'text/plain'),
            createMockFile('resume3.txt', 1024, 'text/plain'),
        ];

        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;
        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;

        if (jobInput && resumeInput) {
            await user.upload(jobInput, jobFile);
            await user.upload(resumeInput, resumes);

            await waitFor(async () => {
                const button = screen.getByRole('button', { name: /Start Screening/i });
                await user.click(button);
                expect(mockOnStartScreening).toHaveBeenCalledWith(jobFile, resumes);
            });
        }
    });

    it('shows validation message when fewer than 3 resumes are uploaded', async () => {
        const user = userEvent.setup();
        render(<UploadView {...defaultProps} />);

        const resume1 = createMockFile('resume1.txt', 1024, 'text/plain');
        const resume2 = createMockFile('resume2.txt', 1024, 'text/plain');

        const inputs = screen.getAllByRole('presentation');
        const resumeInput = inputs[1].querySelector('input[type="file"]') as HTMLInputElement;

        if (resumeInput) {
            await user.upload(resumeInput, [resume1, resume2]);

            await waitFor(() => {
                expect(screen.getByText(/1 more resume needed/i)).toBeInTheDocument();
            });
        }
    });

    it('displays upload error when provided', () => {
        render(<UploadView {...defaultProps} uploadError="Upload failed" />);

        expect(screen.getByText('Upload failed')).toBeInTheDocument();
    });

    it('allows removing uploaded files', async () => {
        const user = userEvent.setup();
        render(<UploadView {...defaultProps} />);

        const jobFile = createMockFile('job.txt', 1024, 'text/plain');
        const inputs = screen.getAllByRole('presentation');
        const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

        if (jobInput) {
            await user.upload(jobInput, jobFile);

            await waitFor(() => {
                expect(screen.getByText('job.txt')).toBeInTheDocument();
            });

            const removeButton = screen.getByRole('button', { name: /remove/i });
            await user.click(removeButton);

            await waitFor(() => {
                expect(screen.queryByText('job.txt')).not.toBeInTheDocument();
            });
        }
    });
});

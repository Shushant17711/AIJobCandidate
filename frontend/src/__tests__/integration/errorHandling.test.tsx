import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import UploadView from '../../components/UploadView';
import { ResultsView } from '../../components/ResultsView';
import ProcessingView from '../../components/ProcessingView';
import { apiClient } from '../../services/api';
import { createMockFile } from '../../test/utils';
import type { StatusResponse } from '../../types';

vi.mock('../../services/api');

describe('Error Handling Integration', () => {
    beforeEach(() => {
        vi.clearAllMocks();
    });

    describe('Upload Errors', () => {
        it('displays upload error from parent component', () => {
            const errorMessage = 'Failed to upload files to server';
            render(
                <UploadView
                    onStartScreening={vi.fn()}
                    uploadError={errorMessage}
                />
            );

            expect(screen.getByText(errorMessage)).toBeInTheDocument();
        });

        it('shows validation errors for invalid files', async () => {
            const user = userEvent.setup();
            render(<UploadView onStartScreening={vi.fn()} />);

            // Try to start without files
            const inputs = screen.getAllByRole('presentation');
            const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

            const jobFile = createMockFile('job.txt', 1024, 'text/plain');
            await user.upload(jobInput, jobFile);

            await waitFor(() => {
                expect(screen.getByText('job.txt')).toBeInTheDocument();
            });

            // Try to start with only job description (no resumes)
            const startButton = screen.getByRole('button', { name: /Upload Files to Continue/i });
            expect(startButton).toBeDisabled();
        });

        it('handles oversized file errors', async () => {
            const user = userEvent.setup();
            render(<UploadView onStartScreening={vi.fn()} />);

            const largeFile = createMockFile('huge.txt', 11 * 1024 * 1024, 'text/plain');
            const inputs = screen.getAllByRole('presentation');
            const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

            await user.upload(jobInput, largeFile);

            await waitFor(() => {
                expect(screen.getByText(/File is larger than/i)).toBeInTheDocument();
            });
        });

        it('shows file rejection errors from dropzone', async () => {
            const user = userEvent.setup();
            render(<UploadView onStartScreening={vi.fn()} />);

            const largeFile = createMockFile('huge.txt', 11 * 1024 * 1024, 'text/plain');
            const inputs = screen.getAllByRole('presentation');
            const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

            await user.upload(jobInput, largeFile);

            await waitFor(() => {
                expect(screen.getByText(/File is larger than/i)).toBeInTheDocument();
            });

            // Error is displayed in the dropzone error section
            expect(screen.getByText(/huge\.txt:/i)).toBeInTheDocument();
        });
    });

    describe('Processing Errors', () => {
        const mockSessionId = 'test-session-123';

        it('displays processing error with details', async () => {
            const errorStatus: StatusResponse = {
                sessionId: mockSessionId,
                status: 'error',
                progress: 30,
                currentStep: 'Failed',
                currentResume: 'problematic_resume.pdf',
                processedCount: 1,
                totalCount: 3,
                error: 'Unable to parse resume: Invalid PDF format',
            };

            vi.mocked(apiClient.getStatus).mockResolvedValue(errorStatus);

            const mockOnComplete = vi.fn();
            const mockOnError = vi.fn();

            render(
                <ProcessingView
                    sessionId={mockSessionId}
                    onComplete={mockOnComplete}
                    onError={mockOnError}
                />
            );

            await waitFor(() => {
                expect(screen.getByText('Processing Failed')).toBeInTheDocument();
            });

            expect(screen.getByText(/Unable to parse resume: Invalid PDF format/i)).toBeInTheDocument();
            expect(mockOnError).toHaveBeenCalledWith('Unable to parse resume: Invalid PDF format');
        });

        it('handles connection errors with retry', async () => {
            vi.mocked(apiClient.getStatus).mockRejectedValue(new Error('Network connection lost'));

            const mockOnComplete = vi.fn();
            const mockOnError = vi.fn();
            const user = userEvent.setup();

            render(
                <ProcessingView
                    sessionId={mockSessionId}
                    onComplete={mockOnComplete}
                    onError={mockOnError}
                />
            );

            await waitFor(() => {
                expect(screen.getByText('Connection Error')).toBeInTheDocument();
            });

            expect(screen.getByText(/Network connection lost/i)).toBeInTheDocument();

            // Mock successful retry
            const successStatus: StatusResponse = {
                sessionId: mockSessionId,
                status: 'processing',
                progress: 50,
                currentStep: 'Processing resumes',
                currentResume: 'resume.pdf',
                processedCount: 2,
                totalCount: 4,
                error: null,
            };

            vi.mocked(apiClient.getStatus).mockResolvedValue(successStatus);

            const retryButton = screen.getByRole('button', { name: /Retry Connection/i });
            await user.click(retryButton);

            await waitFor(() => {
                expect(screen.getByText('Processing Resumes')).toBeInTheDocument();
            });
        });
    });

    describe('Results Errors', () => {
        const mockSessionId = 'test-session-123';

        it('displays error when results fail to load', async () => {
            vi.mocked(apiClient.getResults).mockRejectedValue(
                new Error('Session not found or expired')
            );

            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            await waitFor(() => {
                expect(screen.getByText('Error Loading Results')).toBeInTheDocument();
            });

            expect(screen.getByText('Session not found or expired')).toBeInTheDocument();
        });

        it('provides option to start new screening after error', async () => {
            vi.mocked(apiClient.getResults).mockRejectedValue(new Error('Results not available'));

            const mockOnNewScreening = vi.fn();
            const user = userEvent.setup();

            render(<ResultsView sessionId={mockSessionId} onNewScreening={mockOnNewScreening} />);

            await waitFor(() => {
                expect(screen.getByText('Error Loading Results')).toBeInTheDocument();
            });

            const newScreeningButton = screen.getByRole('button', { name: /Start New Screening/i });
            await user.click(newScreeningButton);

            expect(mockOnNewScreening).toHaveBeenCalled();
        });

        it('handles CSV export errors', async () => {
            const mockResults = {
                sessionId: mockSessionId,
                candidates: [
                    {
                        rank: 1,
                        candidateName: 'John Doe',
                        totalScore: 85.0,
                        confidence: 'high' as const,
                        keywordScore: 80.0,
                        skillScore: 90.0,
                        tfidfScore: 85.0,
                        matchedKeywords: ['python'],
                        matchedSkills: ['python'],
                        missingSkills: [],
                        experienceYears: 5,
                        explanation: 'Top candidate',
                    },
                ],
                timestamp: '2025-10-31T10:30:00Z',
            };

            vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);
            vi.mocked(apiClient.exportCSV).mockRejectedValue(new Error('Export failed'));

            const user = userEvent.setup();
            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            await waitFor(() => {
                expect(screen.getByText('Screening Results')).toBeInTheDocument();
            });

            const exportButton = screen.getByRole('button', { name: /Export to CSV/i });
            await user.click(exportButton);

            await waitFor(() => {
                expect(screen.getByText(/Export failed/i)).toBeInTheDocument();
            });
        });
    });

    describe('Error Recovery', () => {
        it('clears errors when user takes corrective action', async () => {
            const user = userEvent.setup();
            render(<UploadView onStartScreening={vi.fn()} />);

            // Trigger error
            const largeFile = createMockFile('huge.txt', 11 * 1024 * 1024, 'text/plain');
            const inputs = screen.getAllByRole('presentation');
            const jobInput = inputs[0].querySelector('input[type="file"]') as HTMLInputElement;

            await user.upload(jobInput, largeFile);

            await waitFor(() => {
                expect(screen.getByText(/File is larger than/i)).toBeInTheDocument();
            });

            // Upload valid file
            const validFile = createMockFile('valid.txt', 1024, 'text/plain');
            await user.upload(jobInput, validFile);

            await waitFor(() => {
                expect(screen.queryByText(/huge\.txt:/i)).not.toBeInTheDocument();
            });

            expect(screen.getByText('valid.txt')).toBeInTheDocument();
        });
    });
});

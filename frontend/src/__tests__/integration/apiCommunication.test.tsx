import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import { ResultsView } from '../../components/ResultsView';
import ProcessingView from '../../components/ProcessingView';
import { apiClient } from '../../services/api';
import type { RankedCandidate, ScreeningResults, StatusResponse } from '../../types';

vi.mock('../../services/api');

describe('API Communication Integration', () => {
    const mockSessionId = 'test-session-123';

    const mockCandidates: RankedCandidate[] = [
        {
            rank: 1,
            candidateName: 'John Doe',
            totalScore: 87.5,
            confidence: 'high',
            keywordScore: 85.0,
            skillScore: 90.0,
            tfidfScore: 88.0,
            matchedKeywords: ['python', 'react'],
            matchedSkills: ['python', 'javascript'],
            missingSkills: ['kubernetes'],
            experienceYears: 5,
            explanation: 'Top candidate',
        },
    ];

    beforeEach(() => {
        vi.clearAllMocks();
    });

    describe('ResultsView API Integration', () => {
        it('fetches results on mount and displays them', async () => {
            const mockResults: ScreeningResults = {
                sessionId: mockSessionId,
                candidates: mockCandidates,
                timestamp: '2025-10-31T10:30:00Z',
            };

            vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            // Should show loading initially
            expect(screen.getByText(/Loading results/i)).toBeInTheDocument();

            // Should display results after fetch
            await waitFor(() => {
                expect(screen.getByText('Screening Results')).toBeInTheDocument();
            });

            expect(screen.getByText('John Doe')).toBeInTheDocument();
            expect(apiClient.getResults).toHaveBeenCalledWith(mockSessionId);
        });

        it('handles API errors gracefully', async () => {
            vi.mocked(apiClient.getResults).mockRejectedValue(new Error('Network error'));

            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            await waitFor(() => {
                expect(screen.getByText('Error Loading Results')).toBeInTheDocument();
            });

            expect(screen.getByText('Network error')).toBeInTheDocument();
        });

        it('exports CSV through API', async () => {
            const mockResults: ScreeningResults = {
                sessionId: mockSessionId,
                candidates: mockCandidates,
                timestamp: '2025-10-31T10:30:00Z',
            };

            const mockBlob = new Blob(['csv content'], { type: 'text/csv' });
            vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);
            vi.mocked(apiClient.exportCSV).mockResolvedValue(mockBlob);

            // Mock URL methods
            global.URL.createObjectURL = vi.fn(() => 'blob:mock-url');
            global.URL.revokeObjectURL = vi.fn();

            const user = userEvent.setup();
            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            await waitFor(() => {
                expect(screen.getByText('Screening Results')).toBeInTheDocument();
            });

            const exportButton = screen.getByRole('button', { name: /Export to CSV/i });
            await user.click(exportButton);

            await waitFor(() => {
                expect(apiClient.exportCSV).toHaveBeenCalledWith(mockSessionId);
            });
        });
    });

    describe('ProcessingView API Integration', () => {
        it('polls status API and handles completion', async () => {
            const mockOnComplete = vi.fn();
            const mockOnError = vi.fn();

            const completedStatus: StatusResponse = {
                sessionId: mockSessionId,
                status: 'completed',
                progress: 100,
                currentStep: 'Complete',
                currentResume: '',
                processedCount: 4,
                totalCount: 4,
                error: null,
            };

            vi.mocked(apiClient.getStatus).mockResolvedValue(completedStatus);

            render(
                <ProcessingView
                    sessionId={mockSessionId}
                    onComplete={mockOnComplete}
                    onError={mockOnError}
                />
            );

            await waitFor(() => {
                expect(mockOnComplete).toHaveBeenCalled();
            });

            expect(apiClient.getStatus).toHaveBeenCalledWith(mockSessionId);
        });

        it('handles API errors during status polling', async () => {
            const mockOnComplete = vi.fn();
            const mockOnError = vi.fn();

            vi.mocked(apiClient.getStatus).mockRejectedValue(new Error('Connection failed'));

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

            expect(screen.getByText(/Connection failed/i)).toBeInTheDocument();
        });

        it('handles processing errors from API', async () => {
            const mockOnComplete = vi.fn();
            const mockOnError = vi.fn();

            const errorStatus: StatusResponse = {
                sessionId: mockSessionId,
                status: 'error',
                progress: 50,
                currentStep: 'Failed',
                currentResume: 'resume.pdf',
                processedCount: 2,
                totalCount: 4,
                error: 'Processing failed: Invalid file format',
            };

            vi.mocked(apiClient.getStatus).mockResolvedValue(errorStatus);

            render(
                <ProcessingView
                    sessionId={mockSessionId}
                    onComplete={mockOnComplete}
                    onError={mockOnError}
                />
            );

            await waitFor(() => {
                expect(mockOnError).toHaveBeenCalledWith('Processing failed: Invalid file format');
            });

            expect(screen.getByText('Processing Failed')).toBeInTheDocument();
        });
    });

    describe('API Error Handling', () => {
        it('handles timeout errors', async () => {
            vi.mocked(apiClient.getResults).mockImplementation(() => {
                return new Promise((_, reject) => {
                    setTimeout(() => reject(new Error('Request timeout')), 100);
                });
            });

            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            await waitFor(() => {
                expect(screen.getByText('Error Loading Results')).toBeInTheDocument();
            }, { timeout: 3000 });
        });

        it('handles malformed API responses', async () => {
            vi.mocked(apiClient.getResults).mockResolvedValue({
                sessionId: mockSessionId,
                candidates: [],
                timestamp: '2025-10-31T10:30:00Z',
            });

            render(<ResultsView sessionId={mockSessionId} onNewScreening={vi.fn()} />);

            await waitFor(() => {
                expect(screen.getByText('No candidates found')).toBeInTheDocument();
            });
        });

        it('retries failed API calls', async () => {
            const mockOnComplete = vi.fn();
            const mockOnError = vi.fn();

            const processingStatus: StatusResponse = {
                sessionId: mockSessionId,
                status: 'processing',
                progress: 50,
                currentStep: 'Processing',
                currentResume: 'resume.pdf',
                processedCount: 2,
                totalCount: 4,
                error: null,
            };

            vi.mocked(apiClient.getStatus)
                .mockRejectedValueOnce(new Error('Network error'))
                .mockResolvedValue(processingStatus);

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

            const retryButton = screen.getByRole('button', { name: /Retry Connection/i });
            await user.click(retryButton);

            await waitFor(() => {
                expect(screen.getByText('Processing Resumes')).toBeInTheDocument();
            });
        });
    });
});

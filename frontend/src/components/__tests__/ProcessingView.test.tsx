import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import ProcessingView from '../ProcessingView';
import apiClient from '../../services/api';
import type { StatusResponse } from '../../types';

vi.mock('../../services/api');

describe('ProcessingView', () => {
    const mockOnComplete = vi.fn();
    const mockOnError = vi.fn();
    const mockSessionId = 'test-session-123';

    const defaultProps = {
        sessionId: mockSessionId,
        onComplete: mockOnComplete,
        onError: mockOnError,
    };

    const mockProcessingStatus: StatusResponse = {
        sessionId: mockSessionId,
        status: 'processing',
        progress: 50,
        currentStep: 'Processing resumes with NLP',
        currentResume: 'john_doe.pdf',
        processedCount: 2,
        totalCount: 4,
        error: null,
    };

    const mockCompletedStatus: StatusResponse = {
        ...mockProcessingStatus,
        status: 'completed',
        progress: 100,
        processedCount: 4,
    };

    const mockErrorStatus: StatusResponse = {
        ...mockProcessingStatus,
        status: 'error',
        error: 'Processing failed',
    };

    beforeEach(() => {
        vi.clearAllMocks();
    });

    it('renders loading state initially', () => {
        vi.mocked(apiClient.getStatus).mockImplementation(() => new Promise(() => { }));

        render(<ProcessingView {...defaultProps} />);

        expect(screen.getByText(/Initializing screening process/i)).toBeInTheDocument();
    });

    it('displays processing information when status is received', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockProcessingStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Processing Resumes')).toBeInTheDocument();
        });

        expect(screen.getByText('Processing resumes with NLP')).toBeInTheDocument();
        expect(screen.getByText('john_doe.pdf')).toBeInTheDocument();
        expect(screen.getByText('2 / 4')).toBeInTheDocument();
    });

    it('calls onComplete when status is completed', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockCompletedStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(mockOnComplete).toHaveBeenCalled();
        });
    });

    it('calls onError when status is error', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockErrorStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(mockOnError).toHaveBeenCalledWith('Processing failed');
        });
    });

    it('displays error message when processing fails', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockErrorStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Processing Failed')).toBeInTheDocument();
        });

        expect(screen.getByText('Processing failed')).toBeInTheDocument();
    });

    it('handles connection errors with retry option', async () => {
        vi.mocked(apiClient.getStatus).mockRejectedValue(new Error('Network error'));

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Connection Error')).toBeInTheDocument();
        });

        expect(screen.getByRole('button', { name: /Retry Connection/i })).toBeInTheDocument();
    });

    it('retries connection when retry button is clicked', async () => {
        const user = userEvent.setup();
        vi.mocked(apiClient.getStatus)
            .mockRejectedValueOnce(new Error('Network error'))
            .mockResolvedValue(mockProcessingStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Connection Error')).toBeInTheDocument();
        });

        const retryButton = screen.getByRole('button', { name: /Retry Connection/i });
        await user.click(retryButton);

        await waitFor(() => {
            expect(screen.getByText('Processing Resumes')).toBeInTheDocument();
        });
    });

    it('displays estimated time remaining', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockProcessingStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText(/Estimated Time Remaining/i)).toBeInTheDocument();
        });
    });

    it('displays current step and resume information', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockProcessingStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Current Step')).toBeInTheDocument();
        });

        expect(screen.getByText('Processing resumes with NLP')).toBeInTheDocument();
        expect(screen.getByText('john_doe.pdf')).toBeInTheDocument();
    });

    it('displays progress count', async () => {
        vi.mocked(apiClient.getStatus).mockResolvedValue(mockProcessingStatus);

        render(<ProcessingView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Resumes Processed')).toBeInTheDocument();
        });

        expect(screen.getByText('2 / 4')).toBeInTheDocument();
    });
});

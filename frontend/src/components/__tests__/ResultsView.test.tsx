import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';
import { ResultsView } from '../ResultsView';
import { apiClient } from '../../services/api';
import type { RankedCandidate, ScreeningResults } from '../../types';

vi.mock('../../services/api');

describe('ResultsView', () => {
    const mockOnNewScreening = vi.fn();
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
        {
            rank: 2,
            candidateName: 'Jane Smith',
            totalScore: 75.0,
            confidence: 'medium',
            keywordScore: 70.0,
            skillScore: 80.0,
            tfidfScore: 75.0,
            matchedKeywords: ['javascript'],
            matchedSkills: ['javascript'],
            missingSkills: ['python', 'kubernetes'],
            experienceYears: 3,
            explanation: 'Good candidate',
        },
    ];

    const mockResults: ScreeningResults = {
        sessionId: mockSessionId,
        candidates: mockCandidates,
        timestamp: '2025-10-31T10:30:00Z',
    };

    const defaultProps = {
        sessionId: mockSessionId,
        onNewScreening: mockOnNewScreening,
    };

    beforeEach(() => {
        vi.clearAllMocks();
    });

    it('displays loading state initially', () => {
        vi.mocked(apiClient.getResults).mockImplementation(() => new Promise(() => { }));

        render(<ResultsView {...defaultProps} />);

        expect(screen.getByText(/Loading results/i)).toBeInTheDocument();
    });

    it('fetches and displays results on mount', async () => {
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Screening Results')).toBeInTheDocument();
            expect(screen.getByText('2 candidates ranked')).toBeInTheDocument();
        });
    });

    it('displays candidate cards with correct information', async () => {
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('John Doe')).toBeInTheDocument();
            expect(screen.getByText('Jane Smith')).toBeInTheDocument();
        });
    });

    it('shows export to CSV button', async () => {
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByRole('button', { name: /Export to CSV/i })).toBeInTheDocument();
        });
    });

    it('shows new screening button', async () => {
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByRole('button', { name: /New Screening/i })).toBeInTheDocument();
        });
    });

    it('calls onNewScreening when new screening button is clicked', async () => {
        const user = userEvent.setup();
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByRole('button', { name: /New Screening/i })).toBeInTheDocument();
        });

        const newScreeningButton = screen.getByRole('button', { name: /New Screening/i });
        await user.click(newScreeningButton);

        expect(mockOnNewScreening).toHaveBeenCalled();
    });

    it('exports CSV when export button is clicked', async () => {
        const user = userEvent.setup();
        const mockBlob = new Blob(['csv content'], { type: 'text/csv' });
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);
        vi.mocked(apiClient.exportCSV).mockResolvedValue(mockBlob);

        // Mock URL.createObjectURL
        global.URL.createObjectURL = vi.fn(() => 'blob:mock-url');
        global.URL.revokeObjectURL = vi.fn();

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByRole('button', { name: /Export to CSV/i })).toBeInTheDocument();
        });

        const exportButton = screen.getByRole('button', { name: /Export to CSV/i });
        await user.click(exportButton);

        await waitFor(() => {
            expect(apiClient.exportCSV).toHaveBeenCalledWith(mockSessionId);
        });
    });

    it('displays error message when results fail to load', async () => {
        vi.mocked(apiClient.getResults).mockRejectedValue(new Error('Failed to load'));

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('Error Loading Results')).toBeInTheDocument();
            expect(screen.getByText('Failed to load')).toBeInTheDocument();
        });
    });

    it('shows "no candidates found" message when results are empty', async () => {
        vi.mocked(apiClient.getResults).mockResolvedValue({
            ...mockResults,
            candidates: [],
        });

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('No candidates found')).toBeInTheDocument();
        });
    });

    it('displays top 10 candidates initially with view all option', async () => {
        const manyCandidates = Array.from({ length: 15 }, (_, i) => ({
            ...mockCandidates[0],
            rank: i + 1,
            candidateName: `Candidate ${i + 1}`,
        }));

        vi.mocked(apiClient.getResults).mockResolvedValue({
            ...mockResults,
            candidates: manyCandidates,
        });

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('15 candidates ranked')).toBeInTheDocument();
            expect(screen.getByRole('button', { name: /View All 15 Candidates/i })).toBeInTheDocument();
        });
    });

    it('shows all candidates when view all button is clicked', async () => {
        const user = userEvent.setup();
        const manyCandidates = Array.from({ length: 15 }, (_, i) => ({
            ...mockCandidates[0],
            rank: i + 1,
            candidateName: `Candidate ${i + 1}`,
        }));

        vi.mocked(apiClient.getResults).mockResolvedValue({
            ...mockResults,
            candidates: manyCandidates,
        });

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByRole('button', { name: /View All 15 Candidates/i })).toBeInTheDocument();
        });

        const viewAllButton = screen.getByRole('button', { name: /View All 15 Candidates/i });
        await user.click(viewAllButton);

        await waitFor(() => {
            expect(screen.getByText('Candidate 15')).toBeInTheDocument();
        });
    });

    it('opens candidate detail when card is clicked', async () => {
        const user = userEvent.setup();
        vi.mocked(apiClient.getResults).mockResolvedValue(mockResults);

        render(<ResultsView {...defaultProps} />);

        await waitFor(() => {
            expect(screen.getByText('John Doe')).toBeInTheDocument();
        });

        const candidateCard = screen.getByText('John Doe').closest('div[class*="cursor-pointer"]');
        if (candidateCard) {
            await user.click(candidateCard);

            await waitFor(() => {
                // Detail view should show more information
                expect(screen.getAllByText('John Doe').length).toBeGreaterThan(1);
            });
        }
    });
});

import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { candidateCardContainerVariants, candidateCardVariants } from '../utils/animations';
import { CandidateCard } from './CandidateCard';
import { CandidateDetail } from './CandidateDetail';
import { apiClient } from '../services/api';
import type { RankedCandidate } from '../types';

interface ResultsViewProps {
    sessionId: string;
    onNewScreening: () => void;
}

export const ResultsView: React.FC<ResultsViewProps> = ({ sessionId, onNewScreening }) => {
    const [candidates, setCandidates] = useState<RankedCandidate[]>([]);
    const [selectedCandidate, setSelectedCandidate] = useState<RankedCandidate | null>(null);
    const [showAllCandidates, setShowAllCandidates] = useState(false);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [isExporting, setIsExporting] = useState(false);

    useEffect(() => {
        const fetchResults = async () => {
            try {
                setLoading(true);
                setError(null);
                const results = await apiClient.getResults(sessionId);
                console.log('Fetched results:', results);
                console.log('First candidate:', results.candidates[0]);
                setCandidates(results.candidates);
            } catch (err) {
                setError(err instanceof Error ? err.message : 'Failed to load results');
            } finally {
                setLoading(false);
            }
        };

        fetchResults();
    }, [sessionId]);

    const handleExportCSV = async () => {
        try {
            setIsExporting(true);
            const blob = await apiClient.exportCSV(sessionId);

            // Create download link
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;

            // Generate filename with timestamp
            const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
            link.download = `resume_screening_results_${timestamp}.csv`;

            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(url);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to export CSV');
        } finally {
            setIsExporting(false);
        }
    };

    const displayedCandidates = showAllCandidates ? candidates : candidates.slice(0, 10);

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-[400px]">
                <div className="text-center">
                    <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-primary mb-lg"></div>
                    <p className="text-neutral-text-secondary">Loading results...</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="bg-red-50 border border-red-200 rounded-xl p-6 text-center">
                <div className="text-red-600 mb-4">
                    <svg
                        className="w-12 h-12 mx-auto mb-2"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                    >
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                        />
                    </svg>
                    <p className="text-lg font-semibold">Error Loading Results</p>
                </div>
                <p className="text-red-700 mb-4">{error}</p>
                <button
                    onClick={onNewScreening}
                    className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                    Start New Screening
                </button>
            </div>
        );
    }

    if (candidates.length === 0) {
        return (
            <div className="bg-gray-50 border border-gray-200 rounded-xl p-6 text-center">
                <p className="text-gray-600 mb-4">No candidates found</p>
                <button
                    onClick={onNewScreening}
                    className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                    Start New Screening
                </button>
            </div>
        );
    }

    return (
        <div className="space-y-4 sm:space-y-6">
            {/* Header with actions */}
            <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-md sm:gap-lg bg-neutral-surface rounded-large shadow-medium p-md sm:p-xl">
                <div>
                    <h2 className="text-h3 sm:text-h2 font-bold text-neutral-text-primary">
                        Screening Results
                    </h2>
                    <p className="text-small sm:text-body text-neutral-text-secondary mt-1">
                        {candidates.length} candidate{candidates.length !== 1 ? 's' : ''} ranked
                    </p>
                </div>
                <div className="flex flex-col sm:flex-row gap-sm sm:gap-md w-full sm:w-auto">
                    <button
                        onClick={handleExportCSV}
                        disabled={isExporting}
                        className="min-h-touch px-md sm:px-xl py-2.5 bg-gradient-success text-neutral-surface rounded-medium hover:shadow-large transition-all duration-fast disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-sm shadow-small text-small sm:text-body"
                    >
                        {isExporting ? (
                            <>
                                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                                Exporting...
                            </>
                        ) : (
                            <>
                                <svg
                                    className="w-5 h-5"
                                    fill="none"
                                    stroke="currentColor"
                                    viewBox="0 0 24 24"
                                >
                                    <path
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                        strokeWidth={2}
                                        d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                                    />
                                </svg>
                                Export to CSV
                            </>
                        )}
                    </button>
                    <button
                        onClick={onNewScreening}
                        className="min-h-touch px-md sm:px-xl py-2.5 bg-gradient-primary text-neutral-surface rounded-medium hover:shadow-large transition-all duration-fast flex items-center justify-center gap-sm shadow-small text-small sm:text-body"
                    >
                        <svg
                            className="w-5 h-5"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M12 4v16m8-8H4"
                            />
                        </svg>
                        New Screening
                    </button>
                </div>
            </div>

            {/* Candidates grid */}
            <motion.div
                className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
                initial="hidden"
                animate="visible"
                variants={candidateCardContainerVariants}
            >
                {displayedCandidates.map((candidate) => (
                    <motion.div
                        key={candidate.rank}
                        variants={candidateCardVariants}
                    >
                        <CandidateCard
                            candidate={candidate}
                            onClick={() => setSelectedCandidate(candidate)}
                        />
                    </motion.div>
                ))}
            </motion.div>

            {/* View All button */}
            {candidates.length > 10 && !showAllCandidates && (
                <div className="text-center">
                    <button
                        onClick={() => setShowAllCandidates(true)}
                        className="min-h-touch w-full sm:w-auto px-xl sm:px-2xl py-md bg-neutral-surface text-primary border-2 border-primary rounded-medium hover:bg-primary-light transition-all duration-fast font-medium shadow-small text-small sm:text-body"
                    >
                        View All {candidates.length} Candidates
                    </button>
                </div>
            )}

            {/* Best Candidate Button */}
            {candidates.length > 0 && (
                <div className="text-center pt-md">
                    <button
                        onClick={() => setSelectedCandidate(candidates[0])}
                        className="min-h-touch w-full sm:w-auto px-xl sm:px-2xl py-md bg-gradient-primary text-neutral-surface rounded-medium hover:shadow-large transition-all duration-fast font-semibold shadow-medium text-small sm:text-body flex items-center justify-center gap-sm mx-auto"
                    >
                        <svg
                            className="w-5 h-5"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                            />
                        </svg>
                        Details About Best Candidate
                    </button>
                </div>
            )}

            {/* Candidate detail modal */}
            <CandidateDetail
                candidate={selectedCandidate}
                onClose={() => setSelectedCandidate(null)}
            />
        </div>
    );
};

import { motion } from 'framer-motion';
import { candidateCardHover, candidateCardTap } from '../utils/animations';
import type { RankedCandidate } from '../types';

interface CandidateCardProps {
    candidate: RankedCandidate;
    onClick: () => void;
}

const getConfidenceColor = (confidence: 'low' | 'medium' | 'high'): string => {
    switch (confidence) {
        case 'high':
            return 'text-confidence-high bg-success/10 border-confidence-high/30';
        case 'medium':
            return 'text-confidence-medium bg-warning/10 border-confidence-medium/30';
        case 'low':
            return 'text-confidence-low bg-error/10 border-confidence-low/30';
    }
};

export const CandidateCard: React.FC<CandidateCardProps> = ({ candidate, onClick }) => {
    return (
        <motion.div
            className="bg-neutral-surface rounded-large shadow-medium hover:shadow-xl transition-all duration-normal cursor-pointer overflow-hidden border border-neutral-border min-h-touch"
            whileHover={candidateCardHover}
            whileTap={candidateCardTap}
            onClick={onClick}
        >
            <div className="p-md sm:p-lg lg:p-xl">
                {/* Header with rank and confidence */}
                <div className="flex items-start justify-between mb-md sm:mb-lg">
                    <div className="flex items-center gap-sm sm:gap-md">
                        <div className="flex items-center justify-center w-10 h-10 sm:w-12 sm:h-12 rounded-full bg-gradient-primary text-neutral-surface font-bold text-base sm:text-lg shadow-medium shrink-0">
                            #{candidate.rank}
                        </div>
                        <div className="min-w-0">
                            <h3 className="text-base sm:text-lg lg:text-h3 font-semibold text-neutral-text-primary truncate">
                                {candidate.candidateName}
                            </h3>
                            <span
                                className={`inline-block px-sm sm:px-md py-0.5 sm:py-1 rounded-full text-tiny font-medium border mt-1 ${getConfidenceColor(
                                    candidate.confidence
                                )}`}
                            >
                                {candidate.confidence.toUpperCase()}
                            </span>
                        </div>
                    </div>
                </div>

                {/* Total Score */}
                <div className="mb-md sm:mb-lg">
                    <div className="flex items-baseline gap-sm">
                        <span className="text-3xl sm:text-4xl font-bold text-primary">
                            {(candidate.totalScore ?? 0).toFixed(1)}
                        </span>
                        <span className="text-neutral-text-secondary text-base sm:text-lg">/100</span>
                    </div>
                    <p className="text-tiny sm:text-small text-neutral-text-secondary mt-1">Overall Score</p>
                </div>

                {/* Score Breakdown Preview */}
                <div className="space-y-sm">
                    <div className="flex items-center justify-between text-small">
                        <span className="text-neutral-text-secondary">Skills Match</span>
                        <span className="font-semibold text-neutral-text-primary">
                            {candidate.skillScore.toFixed(1)}%
                        </span>
                    </div>
                    <div className="flex items-center justify-between text-small">
                        <span className="text-neutral-text-secondary">Keywords</span>
                        <span className="font-semibold text-neutral-text-primary">
                            {candidate.keywordScore.toFixed(1)}%
                        </span>
                    </div>
                    <div className="flex items-center justify-between text-small">
                        <span className="text-neutral-text-secondary">Relevance</span>
                        <span className="font-semibold text-neutral-text-primary">
                            {candidate.tfidfScore.toFixed(1)}%
                        </span>
                    </div>
                </div>

                {/* Click to expand hint */}
                <div className="mt-md sm:mt-lg pt-md sm:pt-lg border-t border-neutral-border/50">
                    <p className="text-tiny text-neutral-text-secondary text-center">
                        Tap to view details →
                    </p>
                </div>
            </div>
        </motion.div>
    );
};

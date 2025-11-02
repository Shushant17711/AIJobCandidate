import { motion, AnimatePresence } from 'framer-motion';
import { modalBackdropVariants, modalContentVariants, scoreBarVariants } from '../utils/animations';
import type { RankedCandidate } from '../types';

interface CandidateDetailProps {
    candidate: RankedCandidate | null;
    onClose: () => void;
}

export const CandidateDetail: React.FC<CandidateDetailProps> = ({ candidate, onClose }) => {
    if (!candidate) return null;

    return (
        <AnimatePresence>
            <motion.div
                className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-2 sm:p-4"
                variants={modalBackdropVariants}
                initial="hidden"
                animate="visible"
                exit="exit"
                onClick={onClose}
            >
                <motion.div
                    className="bg-white rounded-xl sm:rounded-2xl shadow-2xl max-w-4xl w-full max-h-[95vh] sm:max-h-[90vh] overflow-y-auto"
                    variants={modalContentVariants}
                    initial="hidden"
                    animate="visible"
                    exit="exit"
                    onClick={(e) => e.stopPropagation()}
                >
                    {/* Header */}
                    <div className="sticky top-0 bg-gradient-primary text-neutral-surface p-md sm:p-xl rounded-t-large sm:rounded-t-xl">
                        <div className="flex items-start justify-between gap-2 sm:gap-4">
                            <div className="flex items-center gap-2 sm:gap-4 min-w-0 flex-1">
                                <div className="flex items-center justify-center w-12 h-12 sm:w-14 sm:h-14 lg:w-16 lg:h-16 rounded-full bg-white bg-opacity-20 backdrop-blur-sm text-white font-bold text-lg sm:text-xl lg:text-2xl shrink-0">
                                    #{candidate.rank}
                                </div>
                                <div className="min-w-0">
                                    <h2 className="text-xl sm:text-2xl lg:text-3xl font-bold truncate">{candidate.candidateName}</h2>
                                    <p className="text-blue-100 mt-1 text-sm sm:text-base">
                                        Overall Score: {candidate.totalScore.toFixed(1)}/100
                                    </p>
                                </div>
                            </div>
                            <button
                                onClick={onClose}
                                className="text-white hover:bg-white hover:bg-opacity-20 rounded-full p-2 transition-colors min-w-touch min-h-touch flex items-center justify-center shrink-0"
                                aria-label="Close"
                            >
                                <svg
                                    className="w-5 h-5 sm:w-6 sm:h-6"
                                    fill="none"
                                    stroke="currentColor"
                                    viewBox="0 0 24 24"
                                >
                                    <path
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                        strokeWidth={2}
                                        d="M6 18L18 6M6 6l12 12"
                                    />
                                </svg>
                            </button>
                        </div>
                    </div>

                    {/* Content */}
                    <div className="p-md sm:p-xl space-y-lg sm:space-y-xl">
                        {/* Score Components */}
                        <section>
                            <h3 className="text-lg sm:text-h3 font-semibold text-neutral-text-primary mb-md sm:mb-lg">
                                Score Breakdown
                            </h3>
                            <div className="grid grid-cols-1 sm:grid-cols-3 gap-md sm:gap-lg">
                                <ScoreCard
                                    label="Skills Match"
                                    score={candidate.skillScore}
                                    color="blue"
                                />
                                <ScoreCard
                                    label="Keywords"
                                    score={candidate.keywordScore}
                                    color="purple"
                                />
                                <ScoreCard
                                    label="Relevance (TF-IDF)"
                                    score={candidate.tfidfScore}
                                    color="indigo"
                                />
                            </div>
                        </section>

                        {/* Experience */}
                        {candidate.experienceYears !== null && (
                            <section>
                                <h3 className="text-lg sm:text-h3 font-semibold text-neutral-text-primary mb-sm sm:mb-md">
                                    Experience
                                </h3>
                                <div className="bg-neutral-background rounded-medium p-md sm:p-lg">
                                    <p className="text-h3 sm:text-h2 font-bold text-neutral-text-primary">
                                        {candidate.experienceYears} years
                                    </p>
                                    <p className="text-tiny sm:text-small text-neutral-text-secondary mt-1">
                                        Professional experience
                                    </p>
                                </div>
                            </section>
                        )}

                        {/* Matched Skills */}
                        {candidate.matchedSkills.length > 0 && (
                            <section>
                                <h3 className="text-lg sm:text-h3 font-semibold text-neutral-text-primary mb-sm sm:mb-md">
                                    Matched Skills
                                </h3>
                                <div className="flex flex-wrap gap-sm">
                                    {candidate.matchedSkills.map((skill, index) => (
                                        <span
                                            key={index}
                                            className="px-md py-1.5 bg-success/10 text-confidence-high rounded-full text-small font-medium border border-confidence-high/30"
                                        >
                                            ✓ {skill}
                                        </span>
                                    ))}
                                </div>
                            </section>
                        )}

                        {/* Missing Skills */}
                        {candidate.missingSkills.length > 0 && (
                            <section>
                                <h3 className="text-lg sm:text-h3 font-semibold text-neutral-text-primary mb-sm sm:mb-md">
                                    Missing Skills
                                </h3>
                                <div className="flex flex-wrap gap-sm">
                                    {candidate.missingSkills.map((skill, index) => (
                                        <span
                                            key={index}
                                            className="px-md py-1.5 bg-error/10 text-confidence-low rounded-full text-small font-medium border border-confidence-low/30"
                                        >
                                            ✗ {skill}
                                        </span>
                                    ))}
                                </div>
                            </section>
                        )}

                        {/* Matched Keywords */}
                        {candidate.matchedKeywords.length > 0 && (
                            <section>
                                <h3 className="text-lg sm:text-xl font-semibold text-gray-900 mb-2 sm:mb-3">
                                    Matched Keywords
                                </h3>
                                <div className="flex flex-wrap gap-2">
                                    {candidate.matchedKeywords.map((keyword, index) => (
                                        <span
                                            key={index}
                                            className="px-3 py-1.5 bg-blue-100 text-blue-800 rounded-full text-sm font-medium border border-blue-200"
                                        >
                                            {keyword}
                                        </span>
                                    ))}
                                </div>
                            </section>
                        )}

                        {/* Explanation */}
                        {candidate.explanation && (
                            <section>
                                <h3 className="text-lg sm:text-xl font-semibold text-gray-900 mb-2 sm:mb-3">
                                    Detailed Analysis
                                </h3>
                                <div className="bg-gray-50 rounded-lg p-3 sm:p-4">
                                    <pre className="whitespace-pre-wrap text-xs sm:text-sm text-gray-700 font-sans">
                                        {candidate.explanation}
                                    </pre>
                                </div>
                            </section>
                        )}
                    </div>
                </motion.div>
            </motion.div>
        </AnimatePresence>
    );
};

interface ScoreCardProps {
    label: string;
    score: number;
    color: 'blue' | 'purple' | 'indigo';
}

const ScoreCard: React.FC<ScoreCardProps> = ({ label, score, color }) => {
    const colorClasses = {
        blue: 'from-blue-500 to-blue-700',
        purple: 'from-purple-500 to-purple-700',
        indigo: 'from-indigo-500 to-indigo-700',
    };

    return (
        <div className="bg-neutral-surface border border-neutral-border rounded-medium p-md sm:p-lg shadow-small">
            <p className="text-tiny sm:text-small text-neutral-text-secondary mb-sm">{label}</p>
            <div className="flex items-baseline gap-sm">
                <span
                    className={`text-2xl sm:text-3xl font-bold bg-linear-to-r ${colorClasses[color]} bg-clip-text text-transparent`}
                >
                    {score.toFixed(1)}
                </span>
                <span className="text-neutral-text-secondary text-small sm:text-body">%</span>
            </div>
            {/* Progress bar */}
            <div className="mt-sm sm:mt-md h-2 bg-neutral-border rounded-full overflow-hidden">
                <motion.div
                    className={`h-full bg-linear-to-r ${colorClasses[color]} rounded-full`}
                    variants={scoreBarVariants}
                    initial="hidden"
                    animate="visible"
                    custom={score}
                />
            </div>
        </div>
    );
};

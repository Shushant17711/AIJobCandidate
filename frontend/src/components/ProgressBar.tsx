import { motion } from 'framer-motion';
import { progressBarTransition, progressBarPulse, progressBarShimmer } from '../utils/animations';

interface ProgressBarProps {
    progress: number; // 0-100
    isActive?: boolean;
}

const ProgressBar = ({ progress, isActive = true }: ProgressBarProps) => {
    // Ensure progress is between 0 and 100
    const clampedProgress = Math.min(Math.max(progress, 0), 100);

    return (
        <div className="w-full">
            {/* Progress Bar Container */}
            <div className="relative w-full h-4 bg-neutral-border rounded-full overflow-hidden shadow-small">
                {/* Animated Progress Fill */}
                <motion.div
                    className="h-full bg-gradient-primary rounded-full"
                    initial={{ width: 0 }}
                    animate={{
                        width: `${clampedProgress}%`,
                        scale: isActive ? progressBarPulse.scale : 1,
                    }}
                    transition={progressBarTransition}
                />

                {/* Shimmer Effect for Active Processing */}
                {isActive && clampedProgress < 100 && (
                    <motion.div
                        className="absolute top-0 left-0 h-full w-1/3 bg-linear-to-r from-transparent via-white/30 to-transparent"
                        animate={progressBarShimmer}
                    />
                )}
            </div>

            {/* Percentage Text */}
            <div className="mt-sm text-center">
                <motion.span
                    className="text-lg font-semibold text-neutral-text-primary"
                    key={clampedProgress}
                    initial={{ opacity: 0, y: -5 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.2 }}
                >
                    {clampedProgress}%
                </motion.span>
            </div>
        </div>
    );
};

export default ProgressBar;

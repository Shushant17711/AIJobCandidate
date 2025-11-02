/**
 * Centralized animation configuration for Framer Motion
 * Ensures consistent animations across the application
 */

import type { Variants, Transition } from 'framer-motion';

// ============================================================================
// EASING FUNCTIONS
// ============================================================================

export const easings = {
    easeOut: [0.0, 0.0, 0.2, 1] as const, // For entrances
    easeIn: [0.4, 0.0, 1, 1] as const, // For exits
    easeInOut: [0.4, 0.0, 0.2, 1] as const, // For transitions
} as const;

// ============================================================================
// DURATION STANDARDS
// ============================================================================

export const durations = {
    fast: 0.15, // 150ms - Hover effects, small changes
    normal: 0.3, // 300ms - Component transitions
    slow: 0.5, // 500ms - Page transitions, complex animations
    verySlow: 0.8, // 800ms - Progress bars, score animations
} as const;

// ============================================================================
// FILE UPLOAD ANIMATIONS
// ============================================================================

/**
 * Fade-in and slide-up animation for uploaded files
 * Used in FileList component
 */
export const fileUploadVariants: Variants = {
    hidden: {
        opacity: 0,
        y: 20,
    },
    visible: (index: number = 0) => ({
        opacity: 1,
        y: 0,
        transition: {
            duration: durations.normal,
            ease: easings.easeOut,
            delay: index * 0.05, // 50ms stagger
        },
    }),
    exit: {
        opacity: 0,
        x: -20,
        height: 0,
        transition: {
            duration: durations.normal,
            ease: easings.easeIn,
        },
    },
};

// ============================================================================
// CANDIDATE CARD ANIMATIONS
// ============================================================================

/**
 * Staggered entrance animation for candidate cards
 * Used in ResultsView component
 */
export const candidateCardContainerVariants: Variants = {
    hidden: {},
    visible: {
        transition: {
            staggerChildren: 0.1, // 100ms delay between cards
        },
    },
};

export const candidateCardVariants: Variants = {
    hidden: {
        opacity: 0,
        y: 30,
    },
    visible: {
        opacity: 1,
        y: 0,
        transition: {
            duration: 0.4,
            ease: easings.easeOut,
        },
    },
};

/**
 * Hover effect for candidate cards
 * Applied via whileHover prop
 */
export const candidateCardHover = {
    scale: 1.02,
    y: -4,
    transition: {
        duration: durations.fast,
        ease: easings.easeOut,
    },
};

/**
 * Tap effect for candidate cards
 * Applied via whileTap prop
 */
export const candidateCardTap = {
    scale: 0.98,
};

// ============================================================================
// BUTTON ANIMATIONS
// ============================================================================

/**
 * Standard button hover effect with scale and shadow
 */
export const buttonHover = {
    scale: 1.05,
    transition: {
        duration: durations.fast,
        ease: easings.easeOut,
    },
};

/**
 * Button tap/press effect
 */
export const buttonTap = {
    scale: 0.98,
};

/**
 * Small button hover (for icon buttons, remove buttons)
 */
export const smallButtonHover = {
    scale: 1.1,
    transition: {
        duration: durations.fast,
        ease: easings.easeOut,
    },
};

/**
 * Small button tap
 */
export const smallButtonTap = {
    scale: 0.9,
};

// ============================================================================
// PROGRESS BAR ANIMATIONS
// ============================================================================

/**
 * Progress bar fill animation with easing
 */
export const progressBarTransition: Transition = {
    width: {
        duration: durations.normal,
        ease: easings.easeOut,
    },
    scale: {
        duration: 1,
        repeat: Infinity,
        ease: 'easeInOut',
    },
};

/**
 * Progress bar pulse animation for active processing
 */
export const progressBarPulse = {
    scale: [1, 1.05, 1],
};

/**
 * Shimmer effect for progress bar
 */
export const progressBarShimmer = {
    x: ['-100%', '400%'],
    transition: {
        duration: 1.5,
        repeat: Infinity,
        ease: 'linear' as const,
    },
};

// ============================================================================
// ERROR ANIMATIONS
// ============================================================================

/**
 * Shake animation for error messages
 * Duration: 500ms
 */
export const errorShakeVariants: Variants = {
    initial: {
        opacity: 0,
        x: -10,
    },
    animate: {
        opacity: 1,
        x: [0, -10, 10, -10, 10, 0],
        transition: {
            opacity: { duration: durations.normal },
            x: {
                duration: durations.slow,
                times: [0, 0.2, 0.4, 0.6, 0.8, 1],
            },
        },
    },
    exit: {
        opacity: 0,
        x: -10,
        transition: {
            duration: durations.normal,
        },
    },
};

// ============================================================================
// VIEW TRANSITION ANIMATIONS
// ============================================================================

/**
 * Page/view transition animations
 * Used in App component for switching between upload, processing, and results
 */
export const viewTransitionVariants: Variants = {
    initial: {
        opacity: 0,
        y: 20,
    },
    animate: {
        opacity: 1,
        y: 0,
        transition: {
            duration: durations.normal,
            ease: easings.easeOut,
        },
    },
    exit: {
        opacity: 0,
        y: -20,
        transition: {
            duration: durations.normal,
            ease: easings.easeIn,
        },
    },
};

// ============================================================================
// MODAL/DETAIL VIEW ANIMATIONS
// ============================================================================

/**
 * Modal backdrop fade animation
 */
export const modalBackdropVariants: Variants = {
    hidden: {
        opacity: 0,
    },
    visible: {
        opacity: 1,
        transition: {
            duration: durations.normal,
        },
    },
    exit: {
        opacity: 0,
        transition: {
            duration: durations.normal,
        },
    },
};

/**
 * Modal content animation with scale and slide
 */
export const modalContentVariants: Variants = {
    hidden: {
        scale: 0.9,
        opacity: 0,
        y: 20,
    },
    visible: {
        scale: 1,
        opacity: 1,
        y: 0,
        transition: {
            duration: 0.4,
            ease: easings.easeOut,
        },
    },
    exit: {
        scale: 0.9,
        opacity: 0,
        y: 20,
        transition: {
            duration: 0.4,
            ease: easings.easeIn,
        },
    },
};

// ============================================================================
// LOADING/SPINNER ANIMATIONS
// ============================================================================

/**
 * Rotating spinner animation
 */
export const spinnerAnimation = {
    rotate: [0, 360],
    transition: {
        duration: 2,
        repeat: Infinity,
        ease: 'linear' as const,
    },
};

/**
 * Pulsing animation for loading states
 */
export const pulseAnimation = {
    scale: [1, 1.05, 1],
    transition: {
        duration: 1,
        repeat: Infinity,
        ease: 'easeInOut',
    },
};

// ============================================================================
// DRAG AND DROP ANIMATIONS
// ============================================================================

/**
 * File drop zone hover animation
 */
export const dropZoneHoverAnimation = {
    scale: [1, 1.1, 1],
    transition: {
        duration: durations.slow,
        repeat: Infinity,
    },
};

// ============================================================================
// SCORE ANIMATIONS
// ============================================================================

/**
 * Score bar fill animation
 */
export const scoreBarVariants: Variants = {
    hidden: {
        width: 0,
    },
    visible: (score: number) => ({
        width: `${score}%`,
        transition: {
            duration: durations.verySlow,
            ease: easings.easeOut,
        },
    }),
};

// ============================================================================
// FADE ANIMATIONS
// ============================================================================

/**
 * Simple fade in animation
 */
export const fadeInVariants: Variants = {
    hidden: {
        opacity: 0,
    },
    visible: {
        opacity: 1,
        transition: {
            duration: durations.normal,
        },
    },
};

/**
 * Fade in with slide up
 */
export const fadeInUpVariants: Variants = {
    hidden: {
        opacity: 0,
        y: 10,
    },
    visible: {
        opacity: 1,
        y: 0,
        transition: {
            duration: durations.normal,
            ease: easings.easeOut,
        },
    },
};

// ============================================================================
// STAGGER ANIMATIONS
// ============================================================================

/**
 * Container for staggered children animations
 */
export const staggerContainerVariants: Variants = {
    hidden: {},
    visible: {
        transition: {
            staggerChildren: 0.1,
        },
    },
};

/**
 * Item animation for staggered lists
 */
export const staggerItemVariants: Variants = {
    hidden: {
        opacity: 0,
        x: -20,
    },
    visible: {
        opacity: 1,
        x: 0,
        transition: {
            duration: durations.normal,
            ease: easings.easeOut,
        },
    },
};

// ============================================================================
// PERFORMANCE OPTIMIZATIONS
// ============================================================================

/**
 * Layout animation configuration for optimal performance
 * Use with layoutId prop for shared element transitions
 */
export const layoutTransition: Transition = {
    type: 'spring',
    stiffness: 500,
    damping: 30,
};

/**
 * Reduced motion configuration for accessibility
 * Detects user's motion preferences
 */
export const getReducedMotion = () => {
    if (typeof window === 'undefined') return false;
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
};

/**
 * Get animation variants with reduced motion support
 */
export const getAnimationVariants = (variants: Variants): Variants => {
    if (getReducedMotion()) {
        // Return simplified variants with no motion
        return Object.keys(variants).reduce((acc, key) => {
            acc[key] = { opacity: 1 };
            return acc;
        }, {} as Variants);
    }
    return variants;
};

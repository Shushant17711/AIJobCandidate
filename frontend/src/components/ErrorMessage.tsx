import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { errorShakeVariants } from '../utils/animations';

interface ErrorMessageProps {
    message: string;
    type?: 'error' | 'warning' | 'info';
    autoDismiss?: boolean;
    dismissDelay?: number;
    onDismiss?: () => void;
    showDismissButton?: boolean;
}

const ErrorMessage = ({
    message,
    type = 'error',
    autoDismiss = true,
    dismissDelay = 5000,
    onDismiss,
    showDismissButton = true,
}: ErrorMessageProps) => {
    const [isVisible, setIsVisible] = useState(true);

    useEffect(() => {
        if (autoDismiss && type !== 'error') {
            const timer = setTimeout(() => {
                handleDismiss();
            }, dismissDelay);

            return () => clearTimeout(timer);
        }
    }, [autoDismiss, dismissDelay, type]);

    const handleDismiss = () => {
        setIsVisible(false);
        if (onDismiss) {
            setTimeout(onDismiss, 300); // Wait for animation to complete
        }
    };

    const getStyles = () => {
        switch (type) {
            case 'error':
                return {
                    bg: 'bg-error/10',
                    border: 'border-error/30',
                    icon: 'text-error',
                    text: 'text-error',
                    title: 'text-error',
                };
            case 'warning':
                return {
                    bg: 'bg-warning/10',
                    border: 'border-warning/30',
                    icon: 'text-warning',
                    text: 'text-warning',
                    title: 'text-warning',
                };
            case 'info':
                return {
                    bg: 'bg-info/10',
                    border: 'border-info/30',
                    icon: 'text-info',
                    text: 'text-info',
                    title: 'text-info',
                };
        }
    };

    const getIcon = () => {
        switch (type) {
            case 'error':
                return (
                    <path
                        fillRule="evenodd"
                        d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                        clipRule="evenodd"
                    />
                );
            case 'warning':
                return (
                    <path
                        fillRule="evenodd"
                        d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                        clipRule="evenodd"
                    />
                );
            case 'info':
                return (
                    <path
                        fillRule="evenodd"
                        d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z"
                        clipRule="evenodd"
                    />
                );
        }
    };

    const styles = getStyles();

    return (
        <AnimatePresence>
            {isVisible && (
                <motion.div
                    variants={errorShakeVariants}
                    initial="initial"
                    animate="animate"
                    exit="exit"
                    className={`p-md ${styles.bg} border ${styles.border} rounded-medium shadow-medium`}
                    role="alert"
                >
                    <div className="flex items-start space-x-md">
                        <svg
                            className={`w-5 h-5 ${styles.icon} shrink-0 mt-0.5`}
                            fill="currentColor"
                            viewBox="0 0 20 20"
                            aria-hidden="true"
                        >
                            {getIcon()}
                        </svg>
                        <div className="flex-1 min-w-0">
                            <p className={`text-small ${styles.text} wrap-break-word`}>
                                {message}
                            </p>
                        </div>
                        {showDismissButton && (
                            <button
                                onClick={handleDismiss}
                                className={`shrink-0 ${styles.icon} hover:opacity-70 transition-opacity duration-fast min-w-touch min-h-touch flex items-center justify-center -mr-1 -mt-1`}
                                aria-label="Dismiss"
                            >
                                <svg
                                    className="w-5 h-5"
                                    fill="currentColor"
                                    viewBox="0 0 20 20"
                                >
                                    <path
                                        fillRule="evenodd"
                                        d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                                        clipRule="evenodd"
                                    />
                                </svg>
                            </button>
                        )}
                    </div>
                </motion.div>
            )}
        </AnimatePresence>
    );
};

export default ErrorMessage;

import { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { spinnerAnimation } from '../utils/animations';
import ProgressBar from './ProgressBar';
import ErrorMessage from './ErrorMessage';
import apiClient from '../services/api';
import type { StatusResponse } from '../types';

interface ProcessingViewProps {
    sessionId: string;
    onComplete: () => void;
    onError: (error: string) => void;
}

const ProcessingView = ({ sessionId, onComplete, onError }: ProcessingViewProps) => {
    const [status, setStatus] = useState<StatusResponse | null>(null);
    // Interpolated progress for smooth UI updates (monotonic, eased)
    const [displayProgress, setDisplayProgress] = useState<number>(0);
    const [error, setError] = useState<string | null>(null);
    const [connectionError, setConnectionError] = useState<string | null>(null);
    const [retryCount, setRetryCount] = useState<number>(0);
    const [startTime] = useState<number>(Date.now());
    const [estimatedTimeRemaining, setEstimatedTimeRemaining] = useState<string>('Calculating...');
    const [lastSuccessfulPoll, setLastSuccessfulPoll] = useState<number>(Date.now());

    const TIMEOUT_THRESHOLD = 30000;

    const calculateEstimatedTime = useCallback((statusData: StatusResponse) => {
        if (statusData.processedCount === 0 || statusData.progress === 0) {
            return 'Calculating...';
        }

        const elapsed = (Date.now() - startTime) / 1000;
        const avgTimePerResume = elapsed / statusData.processedCount;
        const remaining = statusData.totalCount - statusData.processedCount;
        const estimatedSeconds = Math.ceil(avgTimePerResume * remaining);

        if (estimatedSeconds < 60) {
            return `~${estimatedSeconds} seconds`;
        } else {
            const minutes = Math.ceil(estimatedSeconds / 60);
            return `~${minutes} minute${minutes !== 1 ? 's' : ''}`;
        }
    }, [startTime]);

    const pollStatus = useCallback(async () => {
        try {
            const statusData = await apiClient.getStatus(sessionId);
            setStatus(statusData);
            setError(null);
            setConnectionError(null);
            setLastSuccessfulPoll(Date.now());
            setRetryCount(0);

            if (statusData.status === 'processing') {
                const estimate = calculateEstimatedTime(statusData);
                setEstimatedTimeRemaining(estimate);
            }

            if (statusData.status === 'completed') {
                onComplete();
            }

            if (statusData.status === 'error') {
                const errorMsg = statusData.error || 'Processing failed';
                setError(errorMsg);
                onError(errorMsg);
            }
        } catch (err) {
            const errorMsg = err instanceof Error ? err.message : 'Failed to fetch status';
            setConnectionError(errorMsg);
            setRetryCount(prev => prev + 1);

            const timeSinceLastSuccess = Date.now() - lastSuccessfulPoll;
            if (timeSinceLastSuccess > TIMEOUT_THRESHOLD) {
                setError('Connection timeout: Unable to reach server for extended period');
            }
        }
    }, [sessionId, onComplete, onError, calculateEstimatedTime, lastSuccessfulPoll, TIMEOUT_THRESHOLD]);

    useEffect(() => {
        pollStatus();

        const intervalId = setInterval(() => {
            if (status?.status === 'processing' || !status) {
                pollStatus();
            }
        }, 1000);

        return () => {
            clearInterval(intervalId);
        };
    }, [pollStatus, status?.status]);

    // Smoothly animate displayed progress toward the latest backend value.
    useEffect(() => {
        if (!status) return;

        const rawTarget = typeof status.progress === 'number' ? status.progress : 0;
        // Ensure progress never decreases in UI and never shows 0% during processing
        const nextTarget = Math.max(displayProgress, status.status === 'processing' && rawTarget < 5 ? 5 : rawTarget);

        let animationFrame: number | null = null;
        const animateStep = () => {
            // Ease toward target using a simple lerp
            const delta = nextTarget - displayProgress;
            if (Math.abs(delta) < 0.1) {
                setDisplayProgress(nextTarget);
                return;
            }
            const step = Math.max(0.6, Math.min(3, Math.abs(delta) * 0.12)); // adaptive speed within bounds
            const newValue = displayProgress + Math.sign(delta) * step;
            setDisplayProgress(prev => (Math.abs(nextTarget - prev) < 0.1 ? nextTarget : newValue));
            animationFrame = requestAnimationFrame(animateStep);
        };

        animationFrame = requestAnimationFrame(animateStep);
        return () => {
            if (animationFrame) cancelAnimationFrame(animationFrame);
        };
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [status?.progress, status?.status]);

    const handleRetry = () => {
        setError(null);
        setConnectionError(null);
        setRetryCount(0);
        setLastSuccessfulPoll(Date.now());
        pollStatus();
    };

    if (!status && !error && !connectionError) {
        return (
            <div className="max-w-2xl mx-auto">
                <div className="bg-white rounded-xl shadow-lg p-12">
                    <div className="text-center">
                        <div className="inline-block animate-spin rounded-full h-16 w-16 border-4 border-blue-200 border-t-blue-600 mb-6"></div>
                        <p className="text-gray-600 text-lg">Initializing screening process...</p>
                    </div>
                </div>
            </div>
        );
    }

    if ((error || connectionError) && !status) {
        return (
            <div className="max-w-2xl mx-auto">
                <motion.div
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="bg-white rounded-xl shadow-lg p-12"
                >
                    <div className="text-center">
                        <div className="inline-flex items-center justify-center w-20 h-20 bg-red-100 rounded-full mb-6">
                            <svg className="w-10 h-10 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                            </svg>
                        </div>
                        <h3 className="text-2xl font-bold text-gray-900 mb-3">Connection Error</h3>
                        <p className="text-gray-600 mb-8">{error || connectionError}</p>
                        <button
                            onClick={handleRetry}
                            className="px-8 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-colors w-full"
                        >
                            Retry Connection
                        </button>
                    </div>
                </motion.div>
            </div>
        );
    }

    if (status?.status === 'error') {
        return (
            <div className="max-w-2xl mx-auto">
                <motion.div
                    initial={{ opacity: 0, scale: 0.95 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="bg-white rounded-xl shadow-lg p-12"
                >
                    <div className="text-center">
                        <div className="inline-flex items-center justify-center w-20 h-20 bg-red-100 rounded-full mb-6">
                            <svg className="w-10 h-10 text-red-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                            </svg>
                        </div>
                        <h3 className="text-2xl font-bold text-gray-900 mb-3">Processing Failed</h3>
                        <p className="text-gray-600 mb-4">An error occurred while processing your resumes</p>
                        {status.error && (
                            <div className="mt-6 p-4 bg-red-50 border border-red-200 rounded-lg">
                                <p className="text-sm text-red-800 font-mono wrap-break-word">{status.error}</p>
                            </div>
                        )}
                    </div>
                </motion.div>
            </div>
        );
    }

    return (
        <div className="max-w-3xl mx-auto px-4">
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="bg-white rounded-2xl shadow-xl p-6 md:p-10"
            >
                {connectionError && status && retryCount > 0 && retryCount < 5 && (
                    <div className="mb-6">
                        <ErrorMessage
                            message={`Connection issue detected (attempt ${retryCount}): ${connectionError}. Retrying automatically...`}
                            type="warning"
                            autoDismiss={true}
                            dismissDelay={3000}
                            onDismiss={() => setConnectionError(null)}
                        />
                    </div>
                )}

                {connectionError && retryCount >= 5 && (
                    <div className="mb-6">
                        <ErrorMessage
                            message={`Cannot connect to server: ${connectionError}. Click retry to attempt reconnection.`}
                            type="error"
                            autoDismiss={false}
                            showDismissButton={false}
                        />
                        <div className="mt-4 text-center">
                            <button
                                onClick={handleRetry}
                                className="px-6 py-3 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors"
                            >
                                Retry Connection
                            </button>
                        </div>
                    </div>
                )}

                <div className="text-center mb-8">
                    <motion.div
                        animate={spinnerAnimation}
                        className="inline-flex items-center justify-center w-20 h-20 bg-blue-100 rounded-full mb-4"
                    >
                        <svg className="w-10 h-10 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                        </svg>
                    </motion.div>
                    <h2 className="text-3xl font-bold text-gray-900 mb-2">Processing Resumes</h2>
                    <p className="text-gray-600">Analyzing candidates against job requirements</p>
                </div>

                <div className="mb-8">
                    <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-gray-700">Progress</span>
                    </div>
                    <ProgressBar progress={Math.round(displayProgress)} isActive={status?.status === 'processing'} />
                </div>

                <div className="space-y-4">
                    <div className="bg-blue-50 rounded-lg p-5 border border-blue-200">
                        <div className="flex items-start gap-3">
                            <div className="shrink-0 w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center mt-0.5">
                                <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                                    <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                                </svg>
                            </div>
                            <div className="flex-1 min-w-0">
                                <p className="text-xs font-semibold text-blue-900 uppercase tracking-wide mb-1">Current Step</p>
                                <p className="text-sm font-medium text-blue-800 leading-snug">{status?.currentStep || 'Initializing pipeline components'}</p>
                            </div>
                        </div>
                    </div>

                    <div className="bg-gray-50 rounded-lg p-5 border border-gray-200">
                        <div className="flex items-center justify-between gap-4">
                            <div className="flex items-start gap-3 flex-1 min-w-0">
                                <div className="shrink-0 w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center mt-0.5">
                                    <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                                        <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" />
                                        <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm3 4a1 1 0 000 2h.01a1 1 0 100-2H7zm3 0a1 1 0 000 2h3a1 1 0 100-2h-3zm-3 4a1 1 0 100 2h.01a1 1 0 100-2H7zm3 0a1 1 0 100 2h3a1 1 0 100-2h-3z" clipRule="evenodd" />
                                    </svg>
                                </div>
                                <div className="flex-1 min-w-0">
                                    <p className="text-xs font-semibold text-gray-700 uppercase tracking-wide mb-1">Processing</p>
                                    {status?.currentResume && (
                                        <p className="text-xs text-gray-600 font-mono truncate">{status.currentResume}</p>
                                    )}
                                </div>
                            </div>
                            <div className="text-right shrink-0">
                                <div className="text-2xl font-bold text-gray-900">{status?.processedCount || 0} / {status?.totalCount || 0}</div>
                            </div>
                        </div>
                    </div>

                    {status?.status === 'processing' && status.processedCount > 0 && (
                        <motion.div
                            initial={{ opacity: 0, height: 0 }}
                            animate={{ opacity: 1, height: 'auto' }}
                            className="bg-gray-50 rounded-lg p-5 border border-gray-200"
                        >
                            <div className="flex items-start gap-3">
                                <div className="shrink-0 w-10 h-10 bg-gray-700 rounded-lg flex items-center justify-center mt-0.5">
                                    <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 20 20">
                                        <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-12a1 1 0 10-2 0v4a1 1 0 00.293.707l2.828 2.829a1 1 0 101.415-1.415L11 9.586V6z" clipRule="evenodd" />
                                    </svg>
                                </div>
                                <div className="flex-1">
                                    <p className="text-xs font-semibold text-gray-700 uppercase tracking-wide mb-1">Time Remaining</p>
                                    <p className="text-lg font-bold text-gray-900">{estimatedTimeRemaining}</p>
                                </div>
                            </div>
                        </motion.div>
                    )}
                </div>

                <div className="mt-8 pt-6 border-t border-gray-200 text-center">
                    <p className="text-sm text-gray-500">Please wait while we analyze your resumes. This may take a few moments.</p>
                </div>
            </motion.div>
        </div>
    );
};

export default ProcessingView;

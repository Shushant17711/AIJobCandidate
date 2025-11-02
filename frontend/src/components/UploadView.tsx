import { useState, useCallback, useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { buttonHover, buttonTap } from '../utils/animations';
import FileDropZone from './FileDropZone';
import FileList from './FileList';
import ErrorMessage from './ErrorMessage';
import { apiClient } from '../services/api';
import type { StatusResponse } from '../types';

interface UploadViewProps {
    onScreeningComplete: (sessionId: string) => void;
}

const UploadView = ({ onScreeningComplete }: UploadViewProps) => {
    const [jobDescriptionFile, setJobDescriptionFile] = useState<File | null>(null);
    const [resumeFiles, setResumeFiles] = useState<File[]>([]);
    const [validationErrors, setValidationErrors] = useState<string[]>([]);
    const [fileErrors, setFileErrors] = useState<string[]>([]);
    const [isScreening, setIsScreening] = useState<boolean>(false);
    const [uploadError, setUploadError] = useState<string | null>(null);
    const [sessionId, setSessionId] = useState<string | null>(null);
    const [progress, setProgress] = useState<number>(0);
    const [currentStep, setCurrentStep] = useState<string>('');
    const pollingIntervalRef = useRef<NodeJS.Timeout | null>(null);

    const ACCEPTED_FILE_TYPES = {
        'text/plain': ['.txt'],
        'application/pdf': ['.pdf'],
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    };

    const MIN_RESUMES = 3;
    const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB

    const validateFiles = (): boolean => {
        const errors: string[] = [];

        if (!jobDescriptionFile) {
            errors.push('Please upload a job description file');
        }

        if (resumeFiles.length < MIN_RESUMES) {
            errors.push(`Please upload at least ${MIN_RESUMES} resume files`);
        }

        setValidationErrors(errors);
        return errors.length === 0;
    };

    const handleJobDescriptionUpload = (files: File[]) => {
        if (files.length > 0) {
            const file = files[0];

            // Validate file size
            if (file.size > MAX_FILE_SIZE) {
                setFileErrors([`Job description file must be under 10MB`]);
                return;
            }

            setJobDescriptionFile(file);
            setFileErrors([]);
            setValidationErrors([]);
        }
    };

    const handleResumeUpload = (files: File[]) => {
        setResumeFiles(prev => [...prev, ...files]);
        setFileErrors([]);
        setValidationErrors([]);
    };

    const removeJobDescription = () => {
        setJobDescriptionFile(null);
        setValidationErrors([]);
        setFileErrors([]);
    };

    const removeResumeFile = (index: number) => {
        setResumeFiles(prev => prev.filter((_, i) => i !== index));
        setValidationErrors([]);
        setFileErrors([]);
    };

    const pollStatus = useCallback(async (sid: string) => {
        try {
            const statusData: StatusResponse = await apiClient.getStatus(sid);

            // Update progress and current step
            setProgress(statusData.progress);
            setCurrentStep(statusData.currentStep);

            if (statusData.status === 'completed') {
                // Stop polling
                if (pollingIntervalRef.current) {
                    clearInterval(pollingIntervalRef.current);
                    pollingIntervalRef.current = null;
                }
                setProgress(100);
                setIsScreening(false);
                onScreeningComplete(sid);
            } else if (statusData.status === 'error') {
                // Stop polling
                if (pollingIntervalRef.current) {
                    clearInterval(pollingIntervalRef.current);
                    pollingIntervalRef.current = null;
                }
                setIsScreening(false);
                setProgress(0);
                const errorMsg = statusData.error || 'Processing failed';
                setUploadError(errorMsg);
            }
            // If status is 'processing', continue polling
        } catch (error) {
            console.error('Status polling error:', error);
            // Continue polling even on error - might be temporary network issue
        }
    }, [onScreeningComplete]);

    const handleStartScreening = async () => {
        if (!validateFiles() || !jobDescriptionFile) {
            return;
        }

        setIsScreening(true);
        setUploadError(null);
        setProgress(0);
        setCurrentStep('Uploading files...');

        try {
            // Upload files to API and get session ID
            const uploadResponse = await apiClient.uploadFiles(jobDescriptionFile, resumeFiles);
            const sid = uploadResponse.sessionId;
            setSessionId(sid);

            // Start the screening process
            await apiClient.startScreening(sid);

            // Start polling for status
            pollingIntervalRef.current = setInterval(() => {
                pollStatus(sid);
            }, 1000);

            // Do initial poll immediately
            pollStatus(sid);
        } catch (error) {
            // Handle upload failure
            const errorMessage = error instanceof Error
                ? error.message
                : 'Failed to upload files. Please try again.';
            setUploadError(errorMessage);
            setIsScreening(false);
            console.error('Upload error:', error);
        }
    };

    // Cleanup polling on unmount
    useEffect(() => {
        return () => {
            if (pollingIntervalRef.current) {
                clearInterval(pollingIntervalRef.current);
            }
        };
    }, []);

    const isValid = jobDescriptionFile !== null && resumeFiles.length >= MIN_RESUMES;

    return (
        <div className="max-w-5xl mx-auto">
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.5 }}
                className="space-y-xl sm:space-y-2xl"
            >
                {/* Job Description Upload Section */}
                <section>
                    <h2 className="text-h3 sm:text-h2 font-semibold text-neutral-text-primary mb-md sm:mb-lg">
                        1. Upload Job Description
                    </h2>

                    <FileDropZone
                        onFilesSelected={handleJobDescriptionUpload}
                        accept={ACCEPTED_FILE_TYPES}
                        multiple={false}
                        maxSize={MAX_FILE_SIZE}
                        label="Drop job description here"
                        description="Upload the job description file to screen candidates against"
                    />

                    {jobDescriptionFile && (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="mt-4"
                        >
                            <FileList
                                files={[jobDescriptionFile]}
                                onRemove={removeJobDescription}
                                showCount={false}
                            />
                        </motion.div>
                    )}
                </section>

                {/* Resume Upload Section */}
                <section>
                    <h2 className="text-h3 sm:text-h2 font-semibold text-neutral-text-primary mb-md sm:mb-lg">
                        2. Upload Resumes
                    </h2>

                    <FileDropZone
                        onFilesSelected={handleResumeUpload}
                        accept={ACCEPTED_FILE_TYPES}
                        multiple={true}
                        maxSize={MAX_FILE_SIZE}
                        label="Drop resume files here"
                        description={`Upload multiple resume files (minimum ${MIN_RESUMES} required)`}
                    />

                    {resumeFiles.length > 0 && (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            className="mt-4"
                        >
                            <FileList
                                files={resumeFiles}
                                onRemove={removeResumeFile}
                                showCount={true}
                            />
                        </motion.div>
                    )}

                    {/* Minimum Requirement Message */}
                    {resumeFiles.length > 0 && resumeFiles.length < MIN_RESUMES && (
                        <motion.div
                            initial={{ opacity: 0 }}
                            animate={{ opacity: 1 }}
                            className="mt-md p-md bg-warning/10 border border-warning/30 rounded-medium"
                        >
                            <p className="text-small text-warning">
                                <span className="font-medium">
                                    {MIN_RESUMES - resumeFiles.length} more resume{MIN_RESUMES - resumeFiles.length !== 1 ? 's' : ''} needed
                                </span>
                                {' '}to start screening
                            </p>
                        </motion.div>
                    )}
                </section>

                {/* File Upload Errors */}
                {fileErrors.length > 0 && (
                    <div className="space-y-2">
                        {fileErrors.map((error, index) => (
                            <ErrorMessage
                                key={index}
                                message={error}
                                type="error"
                                autoDismiss={false}
                                onDismiss={() => setFileErrors(prev => prev.filter((_, i) => i !== index))}
                            />
                        ))}
                    </div>
                )}

                {/* Validation Errors */}
                {validationErrors.length > 0 && (
                    <div className="space-y-2">
                        {validationErrors.map((error, index) => (
                            <ErrorMessage
                                key={index}
                                message={error}
                                type="error"
                                autoDismiss={false}
                                onDismiss={() => setValidationErrors(prev => prev.filter((_, i) => i !== index))}
                            />
                        ))}
                    </div>
                )}

                {/* Upload Failure Error */}
                {uploadError && (
                    <ErrorMessage
                        message={uploadError}
                        type="error"
                        autoDismiss={false}
                    />
                )}

                {/* Start Screening Button */}
                <div className="flex justify-center pt-lg">
                    <motion.button
                        onClick={handleStartScreening}
                        disabled={!isValid || isScreening}
                        className={`
              w-full sm:w-auto min-w-touch min-h-touch
              px-xl sm:px-2xl py-md sm:py-lg rounded-large font-semibold text-base sm:text-lg shadow-large
              transition-all duration-fast
              flex items-center justify-center gap-2
              ${isValid && !isScreening
                                ? 'bg-gradient-primary text-neutral-surface hover:shadow-xl cursor-pointer'
                                : 'bg-neutral-border text-neutral-text-secondary cursor-not-allowed'
                            }
            `}
                        whileHover={isValid && !isScreening ? buttonHover : {}}
                        whileTap={isValid && !isScreening ? buttonTap : {}}
                    >
                        {isScreening && (
                            <svg className="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                            </svg>
                        )}
                        {isScreening ? `Screening... ${progress}%` : (isValid ? 'Start Screening' : 'Upload Files to Continue')}
                    </motion.button>
                </div>

                {/* Progress Bar and Status */}
                {isScreening && (
                    <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="space-y-md"
                    >
                        {/* Progress Bar */}
                        <div className="w-full bg-neutral-border rounded-full h-3 overflow-hidden">
                            <motion.div
                                className="h-full bg-gradient-primary rounded-full"
                                initial={{ width: 0 }}
                                animate={{ width: `${progress}%` }}
                                transition={{ duration: 0.3, ease: 'easeOut' }}
                            />
                        </div>

                        {/* Current Step */}
                        {currentStep && (
                            <p className="text-center text-small text-neutral-text-secondary">
                                {currentStep}
                            </p>
                        )}
                    </motion.div>
                )}

                {/* Helper Text */}
                <div className="text-center text-tiny sm:text-small text-neutral-text-secondary px-md">
                    <p>
                        Your files will be processed securely and deleted after screening is complete
                    </p>
                </div>
            </motion.div>
        </div>
    );
};

export default UploadView;

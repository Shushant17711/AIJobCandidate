import { motion, AnimatePresence } from 'framer-motion';
import { fileUploadVariants, smallButtonHover, smallButtonTap } from '../utils/animations';

interface FileListProps {
    files: File[];
    onRemove: (index: number) => void;
    showCount?: boolean;
}

const FileList = ({ files, onRemove, showCount = true }: FileListProps) => {
    const formatFileSize = (bytes: number): string => {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
    };

    if (files.length === 0) {
        return null;
    }

    return (
        <div className="w-full">
            {showCount && (
                <div className="mb-md text-small font-medium text-neutral-text-primary">
                    {files.length} {files.length === 1 ? 'file' : 'files'} uploaded
                </div>
            )}

            <div className="space-y-sm">
                <AnimatePresence mode="popLayout">
                    {files.map((file, index) => (
                        <motion.div
                            key={`${file.name}-${index}`}
                            variants={fileUploadVariants}
                            initial="hidden"
                            animate="visible"
                            exit="exit"
                            custom={index}
                            className="flex items-center justify-between p-md sm:p-lg bg-neutral-surface border border-neutral-border rounded-medium shadow-small hover:shadow-medium transition-shadow duration-fast min-h-touch"
                        >
                            <div className="flex items-center space-x-sm sm:space-x-md flex-1 min-w-0">
                                {/* File Icon */}
                                <div className="shrink-0 w-10 h-10 sm:w-12 sm:h-12 bg-gradient-primary rounded-medium flex items-center justify-center shadow-small">
                                    <svg
                                        className="w-5 h-5 sm:w-6 sm:h-6 text-neutral-surface"
                                        fill="none"
                                        stroke="currentColor"
                                        viewBox="0 0 24 24"
                                    >
                                        <path
                                            strokeLinecap="round"
                                            strokeLinejoin="round"
                                            strokeWidth={2}
                                            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                                        />
                                    </svg>
                                </div>

                                {/* File Info */}
                                <div className="flex-1 min-w-0">
                                    <p className="text-small sm:text-body font-medium text-neutral-text-primary truncate">
                                        {file.name}
                                    </p>
                                    <p className="text-tiny sm:text-small text-neutral-text-secondary">
                                        {formatFileSize(file.size)}
                                    </p>
                                </div>
                            </div>

                            {/* Remove Button */}
                            <motion.button
                                onClick={() => onRemove(index)}
                                className="shrink-0 ml-sm sm:ml-md p-sm sm:p-2.5 min-w-touch min-h-touch flex items-center justify-center text-neutral-text-secondary hover:text-error hover:bg-error/10 rounded-medium transition-colors duration-fast"
                                whileHover={smallButtonHover}
                                whileTap={smallButtonTap}
                                aria-label={`Remove ${file.name}`}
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
                                        d="M6 18L18 6M6 6l12 12"
                                    />
                                </svg>
                            </motion.button>
                        </motion.div>
                    ))}
                </AnimatePresence>
            </div>
        </div>
    );
};

export default FileList;

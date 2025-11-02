import { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion } from 'framer-motion';
import { dropZoneHoverAnimation, fadeInUpVariants } from '../utils/animations';

interface FileDropZoneProps {
    onFilesSelected: (files: File[]) => void;
    accept: Record<string, string[]>;
    multiple?: boolean;
    maxSize?: number;
    label: string;
    description: string;
}

const FileDropZone = ({
    onFilesSelected,
    accept,
    multiple = false,
    maxSize = 10 * 1024 * 1024, // 10MB default
    label,
    description,
}: FileDropZoneProps) => {
    const onDrop = useCallback(
        (acceptedFiles: File[]) => {
            if (acceptedFiles.length > 0) {
                onFilesSelected(acceptedFiles);
            }
        },
        [onFilesSelected]
    );

    const { getRootProps, getInputProps, isDragActive, fileRejections } = useDropzone({
        onDrop,
        accept,
        multiple,
        maxSize,
    });

    return (
        <div className="w-full">
            <div
                {...getRootProps()}
                className={`
          relative border-2 border-dashed rounded-large p-md sm:p-lg lg:p-xl text-center cursor-pointer
          min-h-touch
          transition-all duration-normal ease-out-custom
          ${isDragActive
                        ? 'border-primary bg-primary-light scale-[1.02]'
                        : 'border-neutral-border bg-gradient-background hover:border-primary hover:bg-primary-light/50 hover:scale-[1.01]'
                    }
        `}
            >
                <input {...getInputProps()} />

                <div className="flex flex-col items-center space-y-md sm:space-y-lg">
                    {/* Upload Icon */}
                    <motion.div
                        className={`
              w-12 h-12 sm:w-14 sm:h-14 lg:w-16 lg:h-16 rounded-full flex items-center justify-center
              ${isDragActive ? 'bg-primary' : 'bg-gradient-primary shadow-medium'}
            `}
                        animate={isDragActive ? dropZoneHoverAnimation : {}}
                    >
                        <svg
                            className="w-6 h-6 sm:w-7 sm:h-7 lg:w-8 lg:h-8 text-neutral-surface"
                            fill="none"
                            stroke="currentColor"
                            viewBox="0 0 24 24"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                            />
                        </svg>
                    </motion.div>

                    {/* Text Content */}
                    <div className="px-sm">
                        <h3 className="text-base sm:text-lg font-semibold text-neutral-text-primary mb-1">{label}</h3>
                        <p className="text-small text-neutral-text-secondary">{description}</p>
                        <p className="text-tiny text-neutral-text-secondary mt-sm">
                            {isDragActive ? 'Drop files here...' : 'or click to browse'}
                        </p>
                    </div>

                    {/* File Type Info */}
                    <div className="text-tiny text-neutral-text-secondary">
                        Supported: .txt, .pdf, .docx • Max size: 10MB
                    </div>
                </div>

                {/* Gradient Overlay for Visual Texture */}
                <div className="absolute inset-0 rounded-large bg-linear-to-br from-transparent via-transparent to-primary-light/20 pointer-events-none" />
            </div>

            {/* Error Messages */}
            {fileRejections.length > 0 && (
                <motion.div
                    variants={fadeInUpVariants}
                    initial="hidden"
                    animate="visible"
                    className="mt-md p-md bg-error/10 border border-error/30 rounded-medium"
                >
                    {fileRejections.map(({ file, errors }) => (
                        <div key={file.name} className="text-small text-error">
                            <span className="font-medium">{file.name}:</span>{' '}
                            {errors.map((e) => e.message).join(', ')}
                        </div>
                    ))}
                </motion.div>
            )}
        </div>
    );
};

export default FileDropZone;

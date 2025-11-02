// Re-export everything from testing library
export * from '@testing-library/react';

// Create mock file for testing
export const createMockFile = (
    name: string,
    size: number = 1024,
    type: string = 'text/plain'
): File => {
    const blob = new Blob(['test content'], { type });
    const file = new File([blob], name, { type });
    Object.defineProperty(file, 'size', { value: size });
    return file;
};

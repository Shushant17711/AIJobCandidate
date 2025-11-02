export interface UploadedFile {
    file: File;
    name: string;
    size: number;
    type: string;
}

export interface ScreeningSession {
    sessionId: string;
    status: 'uploading' | 'processing' | 'completed' | 'error';
    progress: number;
    currentStep: string;
    error?: string;
}

export interface RankedCandidate {
    rank: number;
    candidateName: string;
    totalScore: number;
    confidence: 'low' | 'medium' | 'high';
    keywordScore: number;
    skillScore: number;
    tfidfScore: number;
    matchedKeywords: string[];
    matchedSkills: string[];
    missingSkills: string[];
    experienceYears: number | null;
    explanation: string;
}

export interface ScreeningResults {
    sessionId: string;
    candidates: RankedCandidate[];
    timestamp: string;
}

export interface UploadResponse {
    sessionId: string;
    jobDescriptionName: string;
    resumeCount: number;
    resumeNames: string[];
}

export interface StatusResponse {
    sessionId: string;
    status: 'processing' | 'completed' | 'error';
    progress: number;
    currentStep: string;
    currentResume: string;
    processedCount: number;
    totalCount: number;
    error: string | null;
}

export interface ErrorResponse {
    error: string;
    message?: string;
    details?: string[];
    timestamp?: string;
}

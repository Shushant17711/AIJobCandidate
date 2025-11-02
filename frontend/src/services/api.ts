import axios from 'axios';
import type { AxiosInstance, AxiosError } from 'axios';
import type {
    UploadResponse,
    StatusResponse,
    ScreeningResults,
    ErrorResponse,
} from '../types';

class ApiClient {
    private client: AxiosInstance;

    constructor() {
        this.client = axios.create({
            baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000',
            timeout: 30000,
            headers: {
                'Content-Type': 'application/json',
            },
        });

        // Request interceptor
        this.client.interceptors.request.use(
            (config) => {
                return config;
            },
            (error) => {
                return Promise.reject(error);
            }
        );

        // Response interceptor
        this.client.interceptors.response.use(
            (response) => {
                return response;
            },
            (error: AxiosError<ErrorResponse>) => {
                const errorMessage = error.response?.data?.message || error.message;
                return Promise.reject(new Error(errorMessage));
            }
        );
    }

    /**
     * Upload job description and resume files
     */
    async uploadFiles(
        jobDescription: File,
        resumes: File[]
    ): Promise<UploadResponse> {
        const formData = new FormData();
        formData.append('jobDescription', jobDescription);

        resumes.forEach((resume) => {
            formData.append('resumes', resume);
        });

        const response = await this.client.post<UploadResponse>(
            '/api/upload',
            formData,
            {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            }
        );

        return response.data;
    }

    /**
     * Start the screening process for a session
     */
    async startScreening(sessionId: string): Promise<{ sessionId: string; status: string; message: string }> {
        const response = await this.client.post('/api/screen', { sessionId });
        return response.data;
    }

    /**
     * Get current processing status
     */
    async getStatus(sessionId: string): Promise<StatusResponse> {
        const response = await this.client.get<StatusResponse>(
            `/api/status/${sessionId}`
        );
        return response.data;
    }

    /**
     * Get screening results
     */
    async getResults(sessionId: string): Promise<ScreeningResults> {
        const response = await this.client.get<ScreeningResults>(
            `/api/results/${sessionId}`
        );
        return response.data;
    }

    /**
     * Export results as CSV
     */
    async exportCSV(sessionId: string): Promise<Blob> {
        const response = await this.client.get(`/api/export/${sessionId}`, {
            responseType: 'blob',
        });
        return response.data;
    }

    /**
     * Poll status endpoint until completion or error
     */
    async pollStatus(
        sessionId: string,
        onProgress: (status: StatusResponse) => void,
        intervalMs: number = 1000
    ): Promise<StatusResponse> {
        return new Promise((resolve, reject) => {
            const poll = async () => {
                try {
                    const status = await this.getStatus(sessionId);
                    onProgress(status);

                    if (status.status === 'completed') {
                        resolve(status);
                    } else if (status.status === 'error') {
                        reject(new Error(status.error || 'Processing failed'));
                    } else {
                        setTimeout(poll, intervalMs);
                    }
                } catch (error) {
                    reject(error);
                }
            };

            poll();
        });
    }
}

export const apiClient = new ApiClient();
export default apiClient;

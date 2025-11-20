// API client for Talk to Doc backend

import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  UploadResponse,
  TranscriptionResponse,
  MedicalReportResponse,
  GenerateReportRequest,
  HealthResponse,
} from '../types';

// API base URL configuration
// In development: can use full URL like http://localhost:8080/api
// In production: should use absolute path like /talk-to-doc/api
const API_URL = import.meta.env.VITE_API_URL || '/talk-to-doc/api';

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      timeout: 300000, // 5 minutes for long-running operations
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<any>) => {
        // Try to extract detailed error message from FastAPI response
        let errorMessage = 'Error desconocido del servidor';
        let errorDetails = '';

        if (error.response?.data) {
          // FastAPI error format: { detail: "error message" }
          if (typeof error.response.data === 'object' && error.response.data.detail) {
            errorMessage = error.response.data.detail;
          }
          // Custom error format: { message: "error message" }
          else if (error.response.data.message) {
            errorMessage = error.response.data.message;
          }
          // If data is a string, use it directly
          else if (typeof error.response.data === 'string') {
            errorMessage = error.response.data;
          }

          // Add HTTP status to details
          errorDetails = `Status: ${error.response.status} ${error.response.statusText}`;

          // Add more context if available
          if (error.config?.url) {
            errorDetails += `\nEndpoint: ${error.config.method?.toUpperCase()} ${error.config.url}`;
          }
        } else if (error.request) {
          // Request was made but no response received
          errorMessage = 'No se recibió respuesta del servidor. Verifica tu conexión.';
          errorDetails = error.message;
        } else {
          // Something else happened
          errorMessage = error.message || 'Error de red';
        }

        // Create enhanced error object
        const enhancedError = new Error(errorMessage) as Error & { details?: string; status?: number };
        enhancedError.details = errorDetails;
        enhancedError.status = error.response?.status;

        console.error('API Error:', {
          message: errorMessage,
          details: errorDetails,
          status: error.response?.status,
          originalError: error
        });

        throw enhancedError;
      }
    );
  }

  /**
   * Check API health status
   */
  async checkHealth(): Promise<HealthResponse> {
    const response = await this.client.get<HealthResponse>('health');
    return response.data;
  }

  /**
   * Upload an audio file
   */
  async uploadAudioFile(
    file: File,
    onProgress?: (progress: number) => void
  ): Promise<UploadResponse> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await this.client.post<UploadResponse>(
      'upload',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress && progressEvent.total) {
            const percentCompleted = Math.round(
              (progressEvent.loaded * 100) / progressEvent.total
            );
            onProgress(percentCompleted);
          }
        },
      }
    );

    return response.data;
  }

  /**
   * Transcribe an uploaded audio file
   */
  async transcribeAudio(
    fileId: string,
    language: string = 'es',
    detectLanguage: boolean = false
  ): Promise<TranscriptionResponse> {
    const response = await this.client.post<TranscriptionResponse>(
      `transcribe/${fileId}`,
      {
        language,
        detect_language: detectLanguage,
      }
    );

    return response.data;
  }

  /**
   * Generate a medical report from transcription
   */
  async generateReport(
    request: GenerateReportRequest
  ): Promise<MedicalReportResponse> {
    const response = await this.client.post<MedicalReportResponse>(
      'reports',
      request
    );

    return response.data;
  }

  /**
   * Get a specific report by ID
   */
  async getReport(reportId: string): Promise<MedicalReportResponse> {
    const response = await this.client.get<MedicalReportResponse>(
      `reports/${reportId}`
    );

    return response.data;
  }

  /**
   * Download a report as DOCX file
   */
  async downloadReport(reportId: string, filename?: string): Promise<void> {
    const response = await this.client.get(`reports/${reportId}/download`, {
      responseType: 'blob',
    });

    // Create a download link
    const blob = new Blob([response.data], {
      type: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    });

    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename || `informe_${reportId}.docx`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  }

  /**
   * Get a specific transcription by ID
   */
  async getTranscription(
    transcriptionId: string
  ): Promise<TranscriptionResponse> {
    const response = await this.client.get<TranscriptionResponse>(
      `transcribe/${transcriptionId}`
    );

    return response.data;
  }

  /**
   * Delete an uploaded file
   */
  async deleteUploadedFile(fileId: string): Promise<void> {
    await this.client.delete(`upload/${fileId}`);
  }

  /**
   * Get all veterinary word corrections
   */
  async getVeterinaryWords(): Promise<Record<string, Record<string, string>>> {
    const response = await this.client.get('veterinary-terms/words');
    return response.data;
  }

  /**
   * Get all veterinary phrase patterns
   */
  async getVeterinaryPatterns(): Promise<Record<string, any>> {
    const response = await this.client.get('veterinary-terms/patterns');
    return response.data;
  }

  /**
   * Get veterinary terms statistics
   */
  async getVeterinaryStats(): Promise<any> {
    const response = await this.client.get('veterinary-terms/stats');
    return response.data;
  }

  /**
   * Add a new word correction
   */
  async addVeterinaryWord(correction: {
    incorrect: string;
    correct: string;
    category: string;
  }): Promise<any> {
    const response = await this.client.post('veterinary-terms/words', correction);
    return response.data;
  }

  /**
   * Delete a word correction
   */
  async deleteVeterinaryWord(category: string, incorrectTerm: string): Promise<any> {
    const response = await this.client.delete(
      `veterinary-terms/words/${category}/${incorrectTerm}`
    );
    return response.data;
  }

  /**
   * Add a new phrase pattern
   */
  async addVeterinaryPattern(pattern: {
    name: string;
    pattern: string;
    replacement: string;
    description: string;
  }): Promise<any> {
    const response = await this.client.post('veterinary-terms/patterns', pattern);
    return response.data;
  }

  /**
   * Delete a phrase pattern
   */
  async deleteVeterinaryPattern(patternName: string): Promise<any> {
    const response = await this.client.delete(`veterinary-terms/patterns/${patternName}`);
    return response.data;
  }
}

// Export singleton instance
export const apiClient = new APIClient();

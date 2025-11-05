// API client for Talk to Doc backend

import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  UploadResponse,
  TranscriptionResponse,
  MedicalReportResponse,
  GenerateReportRequest,
  HealthResponse,
  ErrorResponse,
} from '../types';

const API_URL = import.meta.env.VITE_API_URL || '/api';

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
      (error: AxiosError<ErrorResponse>) => {
        if (error.response?.data) {
          throw new Error(error.response.data.message || 'API error occurred');
        }
        throw new Error(error.message || 'Network error occurred');
      }
    );
  }

  /**
   * Check API health status
   */
  async checkHealth(): Promise<HealthResponse> {
    const response = await this.client.get<HealthResponse>('/health');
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
      '/upload',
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
      `/transcribe/${fileId}`,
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
      '/reports',
      request
    );

    return response.data;
  }

  /**
   * Get a specific report by ID
   */
  async getReport(reportId: string): Promise<MedicalReportResponse> {
    const response = await this.client.get<MedicalReportResponse>(
      `/reports/${reportId}`
    );

    return response.data;
  }

  /**
   * Download a report as DOCX file
   */
  async downloadReport(reportId: string, filename?: string): Promise<void> {
    const response = await this.client.get(`/reports/${reportId}/download`, {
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
      `/transcribe/${transcriptionId}`
    );

    return response.data;
  }

  /**
   * Delete an uploaded file
   */
  async deleteUploadedFile(fileId: string): Promise<void> {
    await this.client.delete(`/upload/${fileId}`);
  }
}

// Export singleton instance
export const apiClient = new APIClient();

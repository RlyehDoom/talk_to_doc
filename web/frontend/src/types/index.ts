// Type definitions for Talk to Doc API

export enum Species {
  CANINO = 'Canino',
  FELINO = 'Felino',
  EQUINO = 'Equino',
  BOVINO = 'Bovino',
  OTRO = 'Otro',
}

export enum Sex {
  MACHO = 'Macho',
  HEMBRA = 'Hembra',
  MACHO_CASTRADO = 'Macho Castrado',
  HEMBRA_CASTRADA = 'Hembra Castrada',
}

export enum ReportType {
  ECOGRAFIA_ABDOMINAL = 'Ecografía Abdominal',
  RADIOGRAFIA = 'Radiografía',
  ANALISIS_CLINICO = 'Análisis Clínico',
}

export interface UploadResponse {
  file_id: string;
  filename: string;
  size_bytes: number;
  mime_type: string;
  upload_time: string;
}

export interface AudioMetadata {
  duration_seconds: number;
  format: string;
  sample_rate?: number;
  channels?: number;
}

export interface TranscriptionSegment {
  start: number;
  end: number;
  text: string;
}

export interface PatientMetadata {
  patient_name?: string;
  species?: string;
  breed?: string;
  age?: string;
  sex?: string;
  owner_name?: string;
  exam_date?: string;
  requesting_doctor?: string;
}

export interface TranscriptionResponse {
  id: string;
  text: string;
  language: string;
  duration_seconds: number;
  word_count: number;
  processing_time_seconds: number;
  segments: TranscriptionSegment[];
  metadata: AudioMetadata;
  patient_metadata?: PatientMetadata;
  created_at: string;
}

export interface PatientInfo {
  name: string;
  species: string;
  breed: string;
  age: string;
  sex: string;
  owner_name: string;
  exam_date: string;
  requesting_doctor: string;
  clinical_history: string;
}

export interface ReportSection {
  name: string;
  content: string;
  order: number;
}

export interface MedicalReportResponse {
  id: string;
  report_type: string;
  patient_info: PatientInfo;
  sections: ReportSection[];
  conclusions: string;
  is_complete: boolean;
  missing_sections: string[];
  created_at: string;
  markdown: string;
}

export interface GenerateReportRequest {
  transcription_id?: string;
  transcription_text?: string;
  patient_name: string;
  species: Species;
  breed: string;
  age: string;
  sex: Sex;
  owner_name: string;
  exam_date: string;
  requesting_doctor?: string;
  clinical_history?: string;
  report_type?: ReportType;
  sections?: Array<{
    name: string;
    content: string;
    order: number;
  }>;
  conclusions?: string;
}

export interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, any>;
  timestamp: string;
}

export interface HealthResponse {
  status: 'healthy' | 'unhealthy' | 'degraded';
  timestamp: string;
  version: string;
  services: Record<string, boolean>;
}

// Application State Types

export enum ProcessingStage {
  IDLE = 'idle',
  UPLOADING = 'uploading',
  TRANSCRIBING = 'transcribing',
  GENERATING_REPORT = 'generating_report',
  COMPLETE = 'complete',
  ERROR = 'error',
}

export interface AppState {
  stage: ProcessingStage;
  uploadedFile?: UploadResponse;
  transcription?: TranscriptionResponse;
  report?: MedicalReportResponse;
  error?: string;
  progress: number;
}

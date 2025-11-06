import { useState } from 'react';
import { FileAudio, ArrowRight, RotateCcw } from 'lucide-react';
import { AudioUploader } from './components/AudioUploader';
import { ProgressIndicator } from './components/ProgressIndicator';
import { ErrorMessage } from './components/ErrorMessage';
import { TranscriptionView } from './components/TranscriptionView';
import { PatientForm } from './components/PatientForm';
import { ReportView } from './components/ReportView';
import { apiClient } from './services/api';
import type {
  AppState,
  UploadResponse,
  GenerateReportRequest,
} from './types';
import { ProcessingStage as ProcessingStageEnum } from './types';

function App() {
  const [state, setState] = useState<AppState>({
    stage: ProcessingStageEnum.IDLE,
    progress: 0,
  });

  const handleFileSelect = async (file: File) => {
    try {
      setState({
        stage: ProcessingStageEnum.UPLOADING,
        progress: 0,
      });

      const uploadResponse = await apiClient.uploadAudioFile(
        file,
        (progress) => {
          setState((prev) => ({ ...prev, progress }));
        }
      );

      setState((prev) => ({
        ...prev,
        uploadedFile: uploadResponse,
      }));

      // Automatically start transcription
      await handleTranscribe(uploadResponse);
    } catch (error) {
      setState({
        stage: ProcessingStageEnum.ERROR,
        error: error instanceof Error ? error.message : 'Error al subir el archivo',
        progress: 0,
      });
    }
  };

  const handleTranscribe = async (uploadResponse: UploadResponse) => {
    try {
      setState((prev) => ({
        ...prev,
        stage: ProcessingStageEnum.TRANSCRIBING,
        progress: 0,
      }));

      const transcriptionResponse = await apiClient.transcribeAudio(
        uploadResponse.file_id
      );

      setState((prev) => ({
        ...prev,
        stage: ProcessingStageEnum.IDLE,
        transcription: transcriptionResponse,
        progress: 100,
      }));
    } catch (error) {
      setState((prev) => ({
        ...prev,
        stage: ProcessingStageEnum.ERROR,
        error: error instanceof Error ? error.message : 'Error al transcribir el audio',
        progress: 0,
      }));
    }
  };

  const handleGenerateReport = async (request: GenerateReportRequest) => {
    try {
      setState((prev) => ({
        ...prev,
        stage: ProcessingStageEnum.GENERATING_REPORT,
        progress: 0,
      }));

      const reportResponse = await apiClient.generateReport(request);

      setState((prev) => ({
        ...prev,
        stage: ProcessingStageEnum.COMPLETE,
        report: reportResponse,
        progress: 100,
      }));
    } catch (error) {
      setState((prev) => ({
        ...prev,
        stage: ProcessingStageEnum.ERROR,
        error: error instanceof Error ? error.message : 'Error al generar el informe',
        progress: 0,
      }));
    }
  };

  const handleReset = () => {
    setState({
      stage: ProcessingStageEnum.IDLE,
      progress: 0,
    });
  };

  const isProcessing =
    state.stage === ProcessingStageEnum.UPLOADING ||
    state.stage === ProcessingStageEnum.TRANSCRIBING ||
    state.stage === ProcessingStageEnum.GENERATING_REPORT;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-medical rounded-lg">
                <FileAudio className="w-8 h-8 text-white" />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">
                  Talk to Doc
                </h1>
                <p className="text-sm text-gray-600 mt-1">
                  Transcripción y Generación de Informes Médicos
                </p>
              </div>
            </div>
            {(state.transcription || state.report) && (
              <button
                onClick={handleReset}
                className="flex items-center space-x-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors"
              >
                <RotateCcw className="w-4 h-4" />
                <span>Nuevo Proceso</span>
              </button>
            )}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Error Message */}
        {state.error && (
          <div className="mb-6">
            <ErrorMessage
              message={state.error}
              onDismiss={() =>
                setState((prev) => ({ ...prev, error: undefined }))
              }
            />
          </div>
        )}

        {/* Processing Stages */}
        <div className="space-y-8">
          {/* Stage 1: Upload Audio */}
          {state.stage === ProcessingStageEnum.IDLE && !state.transcription && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 rounded-full bg-medical text-white flex items-center justify-center font-semibold">
                  1
                </div>
                <h2 className="text-2xl font-bold text-gray-900">
                  Subir Audio Médico
                </h2>
              </div>
              <AudioUploader
                onFileSelect={handleFileSelect}
                disabled={isProcessing}
              />
            </div>
          )}

          {/* Stage 2: Processing (Upload + Transcribe) */}
          {isProcessing &&
            state.stage !== ProcessingStageEnum.GENERATING_REPORT && (
              <div className="bg-white rounded-lg shadow-md">
                {state.stage === ProcessingStageEnum.UPLOADING && (
                  <ProgressIndicator
                    stage="Subiendo archivo"
                    progress={state.progress}
                    message="Por favor espere mientras se sube el archivo de audio..."
                  />
                )}
                {state.stage === ProcessingStageEnum.TRANSCRIBING && (
                  <ProgressIndicator
                    stage="Transcribiendo audio"
                    message="Procesando con Talk-to-Doc. Esto puede tomar varios minutos..."
                  />
                )}
              </div>
            )}

          {/* Stage 3: Show Transcription + Patient Form */}
          {state.transcription && !state.report && (
            <div className="space-y-8">
              <div className="space-y-4">
                <div className="flex items-center space-x-2">
                  <div className="w-8 h-8 rounded-full bg-green-500 text-white flex items-center justify-center font-semibold">
                    ✓
                  </div>
                  <h2 className="text-2xl font-bold text-gray-900">
                    Transcripción Completa
                  </h2>
                </div>
                <TranscriptionView transcription={state.transcription} />
              </div>

              <div className="flex items-center justify-center">
                <ArrowRight className="w-8 h-8 text-gray-400" />
              </div>

              <div className="space-y-4">
                <div className="flex items-center space-x-2">
                  <div className="w-8 h-8 rounded-full bg-medical text-white flex items-center justify-center font-semibold">
                    2
                  </div>
                  <h2 className="text-2xl font-bold text-gray-900">
                    Generar Informe Médico
                  </h2>
                </div>
                <PatientForm
                  transcriptionId={state.transcription.id}
                  transcriptionText={state.transcription.text}
                  onSubmit={handleGenerateReport}
                  disabled={
                    state.stage === ProcessingStageEnum.GENERATING_REPORT
                  }
                />
              </div>
            </div>
          )}

          {/* Stage 4: Generating Report */}
          {state.stage === ProcessingStageEnum.GENERATING_REPORT && (
            <div className="bg-white rounded-lg shadow-md">
              <ProgressIndicator
                stage="Generando informe médico"
                message="Extrayendo información médica y estructurando el informe..."
              />
            </div>
          )}

          {/* Stage 5: Show Report */}
          {state.report && (
            <div className="space-y-4">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 rounded-full bg-green-500 text-white flex items-center justify-center font-semibold">
                  ✓
                </div>
                <h2 className="text-2xl font-bold text-gray-900">
                  Informe Generado
                </h2>
              </div>
              <ReportView report={state.report} />
            </div>
          )}
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-600">
            <p>
              Talk to Doc v1.0.0 - Transcripción Médica Veterinaria
            </p>
            <p className="mt-1">
              Desarrollado con FastAPI, React y TypeScript
            </p>
            <p className="mt-2 text-gray-500">
              Por <a href="https://joseluisyr.com" target="_blank" rel="noopener noreferrer" className="text-medical hover:text-medical-dark hover:underline font-medium">José Luis Yañez Rojas</a>
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;

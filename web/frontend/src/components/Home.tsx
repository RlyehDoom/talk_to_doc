import { useState, useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';
import { AudioUploader } from './AudioUploader';
import { ProgressIndicator } from './ProgressIndicator';
import { ErrorMessage } from './ErrorMessage';
import { TranscriptionView } from './TranscriptionView';
import { PatientForm } from './PatientForm';
import { ReportView } from './ReportView';
import { apiClient } from '../services/api';
import type {
  AppState,
  UploadResponse,
  GenerateReportRequest,
} from '../types';
import { ProcessingStage as ProcessingStageEnum } from '../types';

export function Home() {
  const location = useLocation();
  const [state, setState] = useState<AppState>({
    stage: ProcessingStageEnum.IDLE,
    progress: 0,
  });

  // Function to reset application state completely
  const handleReset = () => {
    setState({
      stage: ProcessingStageEnum.IDLE,
      progress: 0,
    });
  };

  // Function to go back to patient form (keeping transcription)
  const handleGoBack = () => {
    setState((prev) => ({
      ...prev,
      stage: ProcessingStageEnum.IDLE,
      report: undefined,
    }));
  };

  // Reset state when navigating to home via header button
  useEffect(() => {
    const state = location.state as { reset?: boolean; timestamp?: number } | null;
    if (state?.reset) {
      handleReset();
    }
  }, [location.key, location.state]);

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

  const isProcessing =
    state.stage === ProcessingStageEnum.UPLOADING ||
    state.stage === ProcessingStageEnum.TRANSCRIBING ||
    state.stage === ProcessingStageEnum.GENERATING_REPORT;

  return (
    <div className="space-y-4 sm:space-y-6">
      {/* Error Message */}
      {state.error && (
        <div className="mb-4 sm:mb-6">
          <ErrorMessage
            message={state.error}
            onDismiss={() =>
              setState((prev) => ({ ...prev, error: undefined }))
            }
          />
        </div>
      )}

      {/* Processing Stages */}
      <div className="space-y-6 sm:space-y-8">
        {/* Stage 1: Upload Audio */}
        {state.stage === ProcessingStageEnum.IDLE && !state.transcription && (
          <div className="space-y-3 sm:space-y-4">
            <div className="flex items-center space-x-2">
              <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-medical text-white flex items-center justify-center font-semibold text-sm sm:text-base flex-shrink-0">
                1
              </div>
              <h2 className="text-lg sm:text-xl lg:text-2xl font-bold text-gray-900">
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
          <div className="space-y-6 sm:space-y-8">
            <div className="space-y-3 sm:space-y-4">
              <div className="flex items-center space-x-2">
                <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-green-500 text-white flex items-center justify-center font-semibold text-sm sm:text-base flex-shrink-0">
                  ✓
                </div>
                <h2 className="text-lg sm:text-xl lg:text-2xl font-bold text-gray-900">
                  Transcripción Completa
                </h2>
              </div>
              <TranscriptionView transcription={state.transcription} />
            </div>

            <div className="flex items-center justify-center">
              <ArrowRight className="w-6 h-6 sm:w-8 sm:h-8 text-gray-400" />
            </div>

            <div className="space-y-3 sm:space-y-4">
              <div className="flex items-center space-x-2">
                <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-medical text-white flex items-center justify-center font-semibold text-sm sm:text-base flex-shrink-0">
                  2
                </div>
                <h2 className="text-lg sm:text-xl lg:text-2xl font-bold text-gray-900">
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
          <div className="space-y-3 sm:space-y-4">
            <div className="flex items-center space-x-2">
              <div className="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-green-500 text-white flex items-center justify-center font-semibold text-sm sm:text-base flex-shrink-0">
                ✓
              </div>
              <h2 className="text-lg sm:text-xl lg:text-2xl font-bold text-gray-900">
                Informe Generado
              </h2>
            </div>
            <ReportView
              report={state.report}
              onGoBack={handleGoBack}
              onReset={handleReset}
            />
          </div>
        )}
      </div>
    </div>
  );
}

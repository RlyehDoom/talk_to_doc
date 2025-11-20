import React, { useState, useEffect } from 'react';
import { Loader2, Check, Clock } from 'lucide-react';

interface ProcessingStep {
  id: string;
  label: string;
  description: string;
  estimatedTime: string;
}

const TRANSCRIPTION_STEPS: ProcessingStep[] = [
  {
    id: 'transcribing',
    label: 'Transcribiendo audio',
    description: 'Convirtiendo audio a texto con Deepgram AI',
    estimatedTime: '1-3 segundos'
  },
  {
    id: 'postprocessing',
    label: 'Corrigiendo términos veterinarios',
    description: 'Aplicando correcciones de diccionario médico',
    estimatedTime: 'Instantáneo'
  },
  {
    id: 'extracting',
    label: 'Extrayendo datos del paciente',
    description: 'Identificando nombre, especie, raza, edad y más con AI',
    estimatedTime: '10-30 segundos'
  },
  {
    id: 'finalizing',
    label: 'Finalizando',
    description: 'Preparando resultado final',
    estimatedTime: '1-2 segundos'
  }
];

export const TranscriptionProgress: React.FC = () => {
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<Set<string>>(new Set());

  useEffect(() => {
    // Simulate progression through steps based on typical timing
    const timers: number[] = [];

    // Step 1: Transcribing (1-2 seconds)
    timers.push(setTimeout(() => {
      setCompletedSteps(prev => new Set([...prev, 'transcribing']));
      setCurrentStepIndex(1);
    }, 2000));

    // Step 2: Post-processing (instant)
    timers.push(setTimeout(() => {
      setCompletedSteps(prev => new Set([...prev, 'postprocessing']));
      setCurrentStepIndex(2);
    }, 2100));

    // Step 3: Extracting metadata (10-30 seconds) - This is the slow part
    // We'll stay on this step the longest

    return () => {
      timers.forEach(timer => clearTimeout(timer));
    };
  }, []);

  return (
    <div className="p-6 space-y-6">
      <div className="flex flex-col items-center">
        <Loader2 className="w-12 h-12 text-medical animate-spin mb-4" />
        <h3 className="text-xl font-semibold text-gray-900 text-center">
          Procesando Transcripción
        </h3>
        <p className="text-sm text-gray-600 mt-2 text-center">
          Por favor espera mientras procesamos tu audio...
        </p>
      </div>

      <div className="space-y-3">
        {TRANSCRIPTION_STEPS.map((step, index) => {
          const isCompleted = completedSteps.has(step.id);
          const isCurrent = index === currentStepIndex;

          return (
            <div
              key={step.id}
              className={`relative flex items-start space-x-3 p-4 rounded-lg border-2 transition-all duration-300 ${
                isCurrent
                  ? 'border-medical bg-blue-50'
                  : isCompleted
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 bg-gray-50'
              }`}
            >
              {/* Step Icon */}
              <div className="flex-shrink-0 mt-1">
                {isCompleted ? (
                  <div className="w-6 h-6 rounded-full bg-green-500 flex items-center justify-center">
                    <Check className="w-4 h-4 text-white" />
                  </div>
                ) : isCurrent ? (
                  <Loader2 className="w-6 h-6 text-medical animate-spin" />
                ) : (
                  <div className="w-6 h-6 rounded-full bg-gray-300 flex items-center justify-center">
                    <Clock className="w-4 h-4 text-gray-500" />
                  </div>
                )}
              </div>

              {/* Step Content */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4
                    className={`text-sm font-semibold ${
                      isCurrent || isCompleted
                        ? 'text-gray-900'
                        : 'text-gray-500'
                    }`}
                  >
                    {step.label}
                  </h4>
                  {isCurrent && (
                    <span className="text-xs text-medical font-medium">
                      {step.estimatedTime}
                    </span>
                  )}
                </div>
                <p
                  className={`text-xs mt-1 ${
                    isCurrent || isCompleted
                      ? 'text-gray-600'
                      : 'text-gray-400'
                  }`}
                >
                  {step.description}
                </p>
              </div>
            </div>
          );
        })}
      </div>

      {/* Progress Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
        <div className="flex items-start space-x-2">
          <div className="text-blue-600 mt-0.5">
            <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
            </svg>
          </div>
          <div>
            <p className="text-sm font-medium text-blue-900">
              ¿Por qué tarda?
            </p>
            <p className="text-xs text-blue-700 mt-1">
              La transcripción es muy rápida (1-3 segundos), pero la extracción
              inteligente de datos del paciente con AI toma más tiempo (10-30 segundos).
              Esto nos permite identificar automáticamente el nombre, especie, raza, edad y
              otros datos del paciente de tu audio.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

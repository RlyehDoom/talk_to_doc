import React from 'react';
import { FileText, Clock, Languages, MessageSquare } from 'lucide-react';
import type { TranscriptionResponse } from '../types';

interface TranscriptionViewProps {
  transcription: TranscriptionResponse;
}

export const TranscriptionView: React.FC<TranscriptionViewProps> = ({
  transcription,
}) => {
  const formatDuration = (seconds: number): string => {
    const minutes = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const formatTimestamp = (seconds: number): string => {
    const minutes = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    const ms = Math.floor((seconds % 1) * 100);
    return `${minutes}:${secs.toString().padStart(2, '0')}.${ms.toString().padStart(2, '0')}`;
  };

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-medical to-medical-dark p-6 text-white">
        <div className="flex items-center space-x-3">
          <FileText className="w-8 h-8" />
          <div>
            <h2 className="text-2xl font-bold">Transcripción</h2>
            <p className="text-sm text-blue-100 mt-1">
              Audio procesado exitosamente
            </p>
          </div>
        </div>
      </div>

      {/* Metadata */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 p-6 bg-gray-50 border-b">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-medical-light rounded-lg">
            <Clock className="w-5 h-5 text-medical" />
          </div>
          <div>
            <p className="text-xs text-gray-600">Duración</p>
            <p className="text-sm font-semibold text-gray-900">
              {formatDuration(transcription.duration_seconds)}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <div className="p-2 bg-medical-light rounded-lg">
            <Languages className="w-5 h-5 text-medical" />
          </div>
          <div>
            <p className="text-xs text-gray-600">Idioma</p>
            <p className="text-sm font-semibold text-gray-900 uppercase">
              {transcription.language}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-3">
          <div className="p-2 bg-medical-light rounded-lg">
            <MessageSquare className="w-5 h-5 text-medical" />
          </div>
          <div>
            <p className="text-xs text-gray-600">Palabras</p>
            <p className="text-sm font-semibold text-gray-900">
              {transcription.word_count}
            </p>
          </div>
        </div>
      </div>

      {/* Full Text */}
      <div className="p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-3">
          Texto Completo
        </h3>
        <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
          <p className="text-gray-800 leading-relaxed whitespace-pre-wrap">
            {transcription.text}
          </p>
        </div>
      </div>

      {/* Segments */}
      {transcription.segments && transcription.segments.length > 0 && (
        <div className="p-6 pt-0">
          <h3 className="text-lg font-semibold text-gray-900 mb-3">
            Segmentos con Marcas de Tiempo
          </h3>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {transcription.segments.map((segment, index) => (
              <div
                key={index}
                className="flex items-start space-x-3 p-3 bg-gray-50 rounded hover:bg-gray-100 transition-colors"
              >
                <span className="text-xs font-mono text-medical-dark font-semibold mt-0.5">
                  {formatTimestamp(segment.start)}
                </span>
                <span className="text-sm text-gray-800 flex-1">
                  {segment.text}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Processing Info */}
      <div className="px-6 pb-6">
        <div className="text-xs text-gray-500 space-y-1">
          <p>
            Procesado en {transcription.processing_time_seconds.toFixed(2)}{' '}
            segundos
          </p>
          <p>ID de transcripción: {transcription.id}</p>
        </div>
      </div>
    </div>
  );
};

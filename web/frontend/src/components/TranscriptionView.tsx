import React, { useState } from 'react';
import { FileText, Clock, Languages, MessageSquare, ChevronDown, ChevronUp } from 'lucide-react';
import type { TranscriptionResponse } from '../types';

interface TranscriptionViewProps {
  transcription: TranscriptionResponse;
}

export const TranscriptionView: React.FC<TranscriptionViewProps> = ({
  transcription,
}) => {
  const [isSegmentsExpanded, setIsSegmentsExpanded] = useState(false);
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
      <div className="bg-gradient-to-r from-medical to-medical-dark p-4 sm:p-6 text-white">
        <div className="flex items-center space-x-2 sm:space-x-3">
          <FileText className="w-6 h-6 sm:w-8 sm:h-8 flex-shrink-0" />
          <div className="min-w-0">
            <h2 className="text-lg sm:text-xl lg:text-2xl font-bold truncate">Transcripción</h2>
            <p className="text-xs sm:text-sm text-blue-100 mt-0.5 sm:mt-1">
              Audio procesado exitosamente
            </p>
          </div>
        </div>
      </div>

      {/* Metadata */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 sm:gap-4 p-4 sm:p-6 bg-gray-50 border-b">
        <div className="flex items-center space-x-2 sm:space-x-3">
          <div className="p-1.5 sm:p-2 bg-medical-light rounded-lg flex-shrink-0">
            <Clock className="w-4 h-4 sm:w-5 sm:h-5 text-medical" />
          </div>
          <div className="min-w-0">
            <p className="text-xs text-gray-600">Duración</p>
            <p className="text-sm font-semibold text-gray-900">
              {formatDuration(transcription.duration_seconds)}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2 sm:space-x-3">
          <div className="p-1.5 sm:p-2 bg-medical-light rounded-lg flex-shrink-0">
            <Languages className="w-4 h-4 sm:w-5 sm:h-5 text-medical" />
          </div>
          <div className="min-w-0">
            <p className="text-xs text-gray-600">Idioma</p>
            <p className="text-sm font-semibold text-gray-900 uppercase">
              {transcription.language}
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2 sm:space-x-3">
          <div className="p-1.5 sm:p-2 bg-medical-light rounded-lg flex-shrink-0">
            <MessageSquare className="w-4 h-4 sm:w-5 sm:h-5 text-medical" />
          </div>
          <div className="min-w-0">
            <p className="text-xs text-gray-600">Palabras</p>
            <p className="text-sm font-semibold text-gray-900">
              {transcription.word_count}
            </p>
          </div>
        </div>
      </div>

      {/* Full Text */}
      <div className="p-4 sm:p-6">
        <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-2 sm:mb-3">
          Texto Completo
        </h3>
        <div className="bg-gray-50 rounded-lg p-3 sm:p-4 border border-gray-200">
          <p className="text-sm sm:text-base text-gray-800 leading-relaxed whitespace-pre-wrap">
            {transcription.text}
          </p>
        </div>
      </div>

      {/* Segments - Collapsible */}
      {transcription.segments && transcription.segments.length > 0 && (
        <div className="p-4 sm:p-6 pt-0 border-t">
          <button
            onClick={() => setIsSegmentsExpanded(!isSegmentsExpanded)}
            className="flex items-center justify-between w-full text-left group hover:bg-gray-50 -mx-2 px-2 py-2 rounded transition-colors"
          >
            <h3 className="text-base sm:text-lg font-semibold text-gray-900">
              Segmentos con Marcas de Tiempo
              <span className="text-sm font-normal text-gray-500 ml-2">
                ({transcription.segments.length})
              </span>
            </h3>
            {isSegmentsExpanded ? (
              <ChevronUp className="w-5 h-5 text-gray-500 group-hover:text-medical transition-colors flex-shrink-0" />
            ) : (
              <ChevronDown className="w-5 h-5 text-gray-500 group-hover:text-medical transition-colors flex-shrink-0" />
            )}
          </button>

          {isSegmentsExpanded && (
            <div className="space-y-2 max-h-80 sm:max-h-96 overflow-y-auto mt-3">
              {transcription.segments.map((segment, index) => (
                <div
                  key={index}
                  className="flex items-start space-x-2 sm:space-x-3 p-2 sm:p-3 bg-gray-50 rounded hover:bg-gray-100 transition-colors"
                >
                  <span className="text-xs font-mono text-medical-dark font-semibold mt-0.5 flex-shrink-0">
                    {formatTimestamp(segment.start)}
                  </span>
                  <span className="text-xs sm:text-sm text-gray-800 flex-1 leading-relaxed">
                    {segment.text}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Processing Info - Always Visible */}
      <div className="px-4 sm:px-6 pb-4 sm:pb-6 border-t pt-4">
        <div className="text-xs text-gray-500 space-y-1">
          <p>
            Procesado en {transcription.processing_time_seconds.toFixed(2)}{' '}
            segundos
          </p>
          <p className="truncate">ID de transcripción: {transcription.id}</p>
        </div>
      </div>
    </div>
  );
};

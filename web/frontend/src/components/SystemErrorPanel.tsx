import { useState } from 'react';
import { AlertTriangle, ChevronDown, ChevronRight, XCircle } from 'lucide-react';

interface SystemError {
  type: 'extraction' | 'validation' | 'processing' | 'unknown';
  message: string;
  details?: string;
  timestamp: Date;
}

interface SystemErrorPanelProps {
  errors: SystemError[];
  onDismiss: () => void;
  hasTranscription?: boolean;
}

export function SystemErrorPanel({ errors, onDismiss, hasTranscription = false }: SystemErrorPanelProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  if (errors.length === 0) return null;

  // Check if any error is a critical processing error (not just extraction)
  const hasCriticalError = errors.some(e =>
    e.type === 'processing' && e.message.includes('transcripción')
  );

  const getErrorIcon = (type: SystemError['type']) => {
    switch (type) {
      case 'extraction':
        return '🔍';
      case 'validation':
        return '✓';
      case 'processing':
        return '⚙️';
      default:
        return '❗';
    }
  };

  const getErrorTypeLabel = (type: SystemError['type']) => {
    switch (type) {
      case 'extraction':
        return 'Error de Extracción';
      case 'validation':
        return 'Error de Validación';
      case 'processing':
        return 'Error de Procesamiento';
      default:
        return 'Error del Sistema';
    }
  };

  return (
    <div className="bg-yellow-50 border-l-4 border-yellow-400 rounded-lg shadow-md overflow-hidden">
      {/* Header */}
      <div className="p-3 sm:p-4">
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-2 flex-1">
            <AlertTriangle className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <h3 className="text-sm font-semibold text-yellow-800">
                {hasCriticalError ? 'Error del Sistema' : 'Advertencia del Sistema'}
              </h3>
              <p className="text-xs text-yellow-700 mt-1">
                Se encontraron {errors.length} error{errors.length > 1 ? 'es' : ''} durante el procesamiento.
                {hasCriticalError
                  ? ' Por favor, revisa los detalles técnicos a continuación para más información.'
                  : hasTranscription
                    ? ' La transcripción está disponible pero algunos datos pueden no haberse extraído correctamente.'
                    : ' Algunos datos pueden no haberse procesado correctamente.'}
              </p>
            </div>
          </div>
          <button
            onClick={onDismiss}
            className="text-yellow-600 hover:text-yellow-800 transition-colors ml-2"
            aria-label="Cerrar"
          >
            <XCircle className="w-5 h-5" />
          </button>
        </div>

        {/* Toggle Button */}
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          className="mt-3 flex items-center space-x-1 text-xs font-medium text-yellow-700 hover:text-yellow-900 transition-colors"
        >
          {isExpanded ? (
            <ChevronDown className="w-4 h-4" />
          ) : (
            <ChevronRight className="w-4 h-4" />
          )}
          <span>{isExpanded ? 'Ocultar detalles' : 'Ver detalles técnicos'}</span>
        </button>
      </div>

      {/* Expanded Error Details */}
      {isExpanded && (
        <div className="border-t border-yellow-200 bg-yellow-50/50">
          <div className="p-3 sm:p-4 space-y-3">
            {errors.map((error, index) => (
              <div
                key={index}
                className="bg-white rounded-md p-3 border border-yellow-200"
              >
                <div className="flex items-start space-x-2">
                  <span className="text-lg flex-shrink-0">{getErrorIcon(error.type)}</span>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-semibold text-yellow-800">
                        {getErrorTypeLabel(error.type)}
                      </span>
                      <span className="text-xs text-gray-500">
                        {error.timestamp.toLocaleTimeString('es-ES')}
                      </span>
                    </div>
                    <p className="text-sm text-gray-700 break-words">
                      {error.message}
                    </p>
                    {error.details && (
                      <details className="mt-2">
                        <summary className="text-xs text-gray-600 cursor-pointer hover:text-gray-800">
                          Detalles técnicos
                        </summary>
                        <pre className="mt-1 text-xs text-gray-600 bg-gray-50 p-2 rounded overflow-x-auto">
                          {error.details}
                        </pre>
                      </details>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export type { SystemError };

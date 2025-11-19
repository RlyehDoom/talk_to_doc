import React from 'react';
import { AlertCircle, X } from 'lucide-react';

interface ErrorMessageProps {
  message: string;
  onDismiss?: () => void;
}

export const ErrorMessage: React.FC<ErrorMessageProps> = ({
  message,
  onDismiss,
}) => {
  return (
    <div className="bg-red-50 border-l-4 border-red-400 p-3 sm:p-4 rounded-r">
      <div className="flex items-start gap-2 sm:gap-3">
        <div className="flex-shrink-0">
          <AlertCircle className="h-4 w-4 sm:h-5 sm:w-5 text-red-400" />
        </div>
        <div className="flex-1 min-w-0">
          <p className="text-xs sm:text-sm text-red-700 leading-relaxed">{message}</p>
        </div>
        {onDismiss && (
          <div className="flex-shrink-0">
            <button
              onClick={onDismiss}
              className="inline-flex text-red-400 hover:text-red-500 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500 rounded p-0.5"
            >
              <span className="sr-only">Dismiss</span>
              <X className="h-4 w-4 sm:h-5 sm:w-5" />
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

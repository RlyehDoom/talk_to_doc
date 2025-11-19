import React from 'react';
import { Loader2 } from 'lucide-react';

interface ProgressIndicatorProps {
  stage: string;
  progress?: number;
  message?: string;
}

export const ProgressIndicator: React.FC<ProgressIndicatorProps> = ({
  stage,
  progress,
  message,
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-4 sm:p-6 lg:p-8 space-y-3 sm:space-y-4">
      <Loader2 className="w-10 h-10 sm:w-12 sm:h-12 text-medical animate-spin" />
      <div className="text-center px-2">
        <h3 className="text-base sm:text-lg font-semibold text-gray-900">{stage}</h3>
        {message && (
          <p className="mt-1 text-xs sm:text-sm text-gray-600 leading-relaxed">{message}</p>
        )}
      </div>
      {progress !== undefined && (
        <div className="w-full max-w-md px-4 sm:px-0">
          <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-medical transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="mt-2 text-xs sm:text-sm text-center text-gray-600">
            {progress}%
          </p>
        </div>
      )}
    </div>
  );
};

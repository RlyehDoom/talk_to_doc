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
    <div className="flex flex-col items-center justify-center p-8 space-y-4">
      <Loader2 className="w-12 h-12 text-medical animate-spin" />
      <div className="text-center">
        <h3 className="text-lg font-semibold text-gray-900">{stage}</h3>
        {message && (
          <p className="mt-1 text-sm text-gray-600">{message}</p>
        )}
      </div>
      {progress !== undefined && (
        <div className="w-full max-w-md">
          <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-medical transition-all duration-300 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="mt-2 text-sm text-center text-gray-600">
            {progress}%
          </p>
        </div>
      )}
    </div>
  );
};

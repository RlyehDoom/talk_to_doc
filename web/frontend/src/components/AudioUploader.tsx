import React, { useCallback, useState } from 'react';
import { Upload, File, X } from 'lucide-react';

interface AudioUploaderProps {
  onFileSelect: (file: File) => void;
  disabled?: boolean;
}

export const AudioUploader: React.FC<AudioUploaderProps> = ({
  onFileSelect,
  disabled = false,
}) => {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      e.stopPropagation();
      setDragActive(false);

      if (disabled) return;

      if (e.dataTransfer.files && e.dataTransfer.files[0]) {
        const file = e.dataTransfer.files[0];
        if (isValidAudioFile(file)) {
          setSelectedFile(file);
          onFileSelect(file);
        } else {
          alert('Por favor, seleccione un archivo de audio válido (.mp3, .wav, .m4a, .flac, .ogg, .webm)');
        }
      }
    },
    [onFileSelect, disabled]
  );

  const handleFileInput = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      if (disabled) return;

      if (e.target.files && e.target.files[0]) {
        const file = e.target.files[0];
        if (isValidAudioFile(file)) {
          setSelectedFile(file);
          onFileSelect(file);
        } else {
          alert('Por favor, seleccione un archivo de audio válido (.mp3, .wav, .m4a, .flac, .ogg, .webm)');
        }
      }
    },
    [onFileSelect, disabled]
  );

  const isValidAudioFile = (file: File): boolean => {
    const validExtensions = ['.mp3', '.wav', '.m4a', '.flac', '.ogg', '.webm'];
    const fileName = file.name.toLowerCase();
    return validExtensions.some(ext => fileName.endsWith(ext));
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
  };

  const clearFile = () => {
    setSelectedFile(null);
  };

  return (
    <div className="w-full">
      <div
        className={`
          relative border-2 border-dashed rounded-lg p-4 sm:p-6 lg:p-8
          transition-all duration-200 ease-in-out
          ${dragActive ? 'border-medical bg-medical-light' : 'border-gray-300 bg-white'}
          ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer hover:border-medical hover:bg-gray-50'}
        `}
        onDragEnter={handleDrag}
        onDragLeave={handleDrag}
        onDragOver={handleDrag}
        onDrop={handleDrop}
      >
        <input
          type="file"
          id="audio-file-input"
          className="sr-only"
          accept=".mp3,.wav,.m4a,.flac,.ogg,.webm,audio/*"
          onChange={handleFileInput}
          disabled={disabled}
        />

        {!selectedFile ? (
          <label
            htmlFor="audio-file-input"
            className="flex flex-col items-center justify-center space-y-3 sm:space-y-4 cursor-pointer"
          >
            <Upload className="w-12 h-12 sm:w-14 sm:h-14 lg:w-16 lg:h-16 text-gray-400" />
            <div className="text-center px-2">
              <p className="text-base sm:text-lg font-medium text-gray-900">
                Arrastra tu archivo de audio aquí
              </p>
              <p className="mt-1 text-xs sm:text-sm text-gray-600">
                o haz clic para seleccionar un archivo
              </p>
              <p className="mt-2 text-xs text-gray-500">
                MP3, WAV, M4A, FLAC, OGG, WEBM (máx. 100MB)
              </p>
            </div>
          </label>
        ) : (
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center space-x-2 sm:space-x-3 min-w-0 flex-1">
              <File className="w-8 h-8 sm:w-10 sm:h-10 text-medical flex-shrink-0" />
              <div className="min-w-0">
                <p className="text-xs sm:text-sm font-medium text-gray-900 truncate">
                  {selectedFile.name}
                </p>
                <p className="text-xs text-gray-500">
                  {formatFileSize(selectedFile.size)}
                </p>
              </div>
            </div>
            {!disabled && (
              <button
                onClick={clearFile}
                className="p-1.5 sm:p-2 text-gray-400 hover:text-red-500 transition-colors rounded-full hover:bg-gray-100 flex-shrink-0"
              >
                <X className="w-4 h-4 sm:w-5 sm:h-5" />
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

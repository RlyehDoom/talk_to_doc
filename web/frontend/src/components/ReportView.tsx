import React from 'react';
import { FileText, Download, CheckCircle2, AlertTriangle, User, Edit2, Save, X, RefreshCw, ArrowLeft } from 'lucide-react';
import type { MedicalReportResponse, ReportSection } from '../types';
import { apiClient } from '../services/api';


interface ReportViewProps {
  report: MedicalReportResponse;
  onGoBack: () => void;
  onReset: () => void;
}

export const ReportView: React.FC<ReportViewProps> = ({ report, onGoBack, onReset }) => {
  const [downloading, setDownloading] = React.useState(false);
  const [editingSections, setEditingSections] = React.useState<{ [key: number]: string }>({});
  const [editedSections, setEditedSections] = React.useState<ReportSection[]>(report.sections || []);

  const handleDownload = async () => {
    try {
      setDownloading(true);
      const filename = `Informe_${report.patient_info.name}_${report.patient_info.exam_date}.docx`;
      await apiClient.downloadReport(report.id, filename);
    } catch (error) {
      console.error('Error downloading report:', error);
      alert('Error al descargar el informe. Por favor, inténtelo de nuevo.');
    } finally {
      setDownloading(false);
    }
  };

  const startEditingSection = (index: number, content: string) => {
    setEditingSections({ ...editingSections, [index]: content });
  };

  const saveSection = (index: number) => {
    const editedContent = editingSections[index];
    if (editedContent !== undefined) {
      const updatedSections = [...editedSections];
      updatedSections[index] = {
        ...updatedSections[index],
        content: editedContent,
      };
      setEditedSections(updatedSections);

      // Remove from editing state
      const newEditingState = { ...editingSections };
      delete newEditingState[index];
      setEditingSections(newEditingState);
    }
  };

  const cancelEdit = (index: number) => {
    const newEditingState = { ...editingSections };
    delete newEditingState[index];
    setEditingSections(newEditingState);
  };

  const updateEditingContent = (index: number, content: string) => {
    setEditingSections({ ...editingSections, [index]: content });
  };

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-emerald-600 to-emerald-700 p-4 sm:p-6 text-white">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 sm:gap-0">
          <div className="flex items-center space-x-2 sm:space-x-3 min-w-0">
            <FileText className="w-6 h-6 sm:w-8 sm:h-8 flex-shrink-0" />
            <div className="min-w-0">
              <h2 className="text-lg sm:text-xl lg:text-2xl font-bold truncate">{report.report_type}</h2>
              <p className="text-xs sm:text-sm text-emerald-100 mt-0.5 sm:mt-1">
                Informe Médico Generado
              </p>
            </div>
          </div>
          <button
            onClick={handleDownload}
            disabled={downloading}
            className="flex items-center justify-center space-x-2 px-3 sm:px-4 py-2 bg-white text-emerald-700 rounded-lg hover:bg-emerald-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed text-sm sm:text-base flex-shrink-0"
          >
            <Download className="w-4 h-4 sm:w-5 sm:h-5" />
            <span className="font-medium">
              {downloading ? 'Descargando...' : 'Descargar DOCX'}
            </span>
          </button>
        </div>
      </div>

      {/* Status Badge */}
      <div className="px-4 sm:px-6 py-3 sm:py-4 bg-gray-50 border-b">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center space-x-2">
            {report.is_complete ? (
              <>
                <CheckCircle2 className="w-4 h-4 sm:w-5 sm:h-5 text-green-500 flex-shrink-0" />
                <span className="text-xs sm:text-sm font-medium text-green-700">
                  Informe Completo
                </span>
              </>
            ) : (
              <>
                <AlertTriangle className="w-4 h-4 sm:w-5 sm:h-5 text-yellow-500 flex-shrink-0" />
                <span className="text-xs sm:text-sm font-medium text-yellow-700">
                  Informe Incompleto
                </span>
              </>
            )}
          </div>
          {!report.is_complete && report.missing_sections.length > 0 && (
            <span className="text-xs text-gray-600 flex-shrink-0">
              {report.missing_sections.length} sección(es) faltante(s)
            </span>
          )}
        </div>
      </div>

      {/* Patient Info Card */}
      <div className="p-4 sm:p-6 bg-gradient-to-br from-blue-50 to-indigo-50 border-b">
        <div className="flex items-center space-x-2 mb-3 sm:mb-4">
          <User className="w-4 h-4 sm:w-5 sm:h-5 text-medical flex-shrink-0" />
          <h3 className="text-base sm:text-lg font-semibold text-gray-900">
            Información del Paciente
          </h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4">
          <InfoItem label="Paciente" value={report.patient_info.name} />
          <InfoItem label="Especie" value={report.patient_info.species} />
          <InfoItem label="Raza" value={report.patient_info.breed} />
          <InfoItem label="Edad" value={report.patient_info.age} />
          <InfoItem label="Sexo" value={report.patient_info.sex} />
          <InfoItem
            label="Propietario"
            value={report.patient_info.owner_name}
          />
          <InfoItem
            label="Fecha de Examen"
            value={report.patient_info.exam_date}
          />
          <InfoItem
            label="Médico Solicitante"
            value={report.patient_info.requesting_doctor}
          />
          <InfoItem
            label="Historia Clínica"
            value={report.patient_info.clinical_history}
            span="full"
          />
        </div>
      </div>

      {/* Description Section - Shows all sections with content */}
      {editedSections && editedSections.length > 0 && (
        <div className="p-4 sm:p-6 border-b">
          <h3 className="text-base sm:text-lg font-bold text-gray-900 mb-3 sm:mb-4">Descripción:</h3>
          <div className="space-y-3 sm:space-y-4">
            {editedSections
              .filter(section => section.content && section.content.trim().length > 0)
              .sort((a, b) => a.order - b.order)
              .map((section, index) => {
                const isEditing = editingSections[index] !== undefined;
                return (
                  <div key={index} className="group relative">
                    {isEditing ? (
                      <div className="space-y-2">
                        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                          <span className="text-sm sm:text-base font-bold text-gray-900">{section.name}:</span>
                          <div className="flex space-x-2">
                            <button
                              onClick={() => saveSection(index)}
                              className="flex items-center justify-center space-x-1 px-2 sm:px-3 py-1 text-xs sm:text-sm bg-green-500 text-white rounded hover:bg-green-600 transition-colors"
                            >
                              <Save className="w-3 h-3 sm:w-4 sm:h-4" />
                              <span>Guardar</span>
                            </button>
                            <button
                              onClick={() => cancelEdit(index)}
                              className="flex items-center justify-center space-x-1 px-2 sm:px-3 py-1 text-xs sm:text-sm bg-gray-500 text-white rounded hover:bg-gray-600 transition-colors"
                            >
                              <X className="w-3 h-3 sm:w-4 sm:h-4" />
                              <span>Cancelar</span>
                            </button>
                          </div>
                        </div>
                        <textarea
                          value={editingSections[index]}
                          onChange={(e) => updateEditingContent(index, e.target.value)}
                          className="w-full p-2 sm:p-3 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-transparent text-gray-700 leading-relaxed"
                          rows={3}
                          autoFocus
                        />
                      </div>
                    ) : (
                      <div className="flex items-start justify-between gap-2">
                        <div className="text-sm sm:text-base text-gray-700 leading-relaxed flex-1 min-w-0">
                          <span className="font-bold text-gray-900">{section.name}:</span>{' '}
                          <span>{section.content}</span>
                        </div>
                        <button
                          onClick={() => startEditingSection(index, section.content)}
                          className="opacity-0 group-hover:opacity-100 transition-opacity p-1.5 sm:p-2 text-medical hover:bg-blue-50 rounded flex-shrink-0"
                          title="Editar sección"
                        >
                          <Edit2 className="w-3 h-3 sm:w-4 sm:h-4" />
                        </button>
                      </div>
                    )}
                  </div>
                );
              })}
          </div>
        </div>
      )}

      {/* Conclusions */}
      {report.conclusions && report.conclusions.trim().length > 0 && (
        <div className="px-4 sm:px-6 pb-4 sm:pb-6">
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-3 sm:p-4 rounded-r">
            <h3 className="text-base sm:text-lg font-semibold text-gray-900 mb-2">
              Conclusiones
            </h3>
            <p className="text-sm sm:text-base text-gray-800 leading-relaxed whitespace-pre-wrap">
              {report.conclusions}
            </p>
          </div>
        </div>
      )}

      {/* Footer */}
      <div className="px-4 sm:px-6 pb-4 sm:pb-6 space-y-3 sm:space-y-4">
        <div className="text-xs text-gray-500 space-y-1">
          <p>Generado: {new Date(report.created_at).toLocaleString('es-ES')}</p>
          <p className="truncate">ID de informe: {report.id}</p>
        </div>

        {/* Navigation Buttons */}
        <div className="pt-3 sm:pt-4 border-t">
          <div className="flex flex-col sm:flex-row gap-2 sm:gap-3">
            <button
              onClick={onGoBack}
              className="flex items-center justify-center space-x-2 px-4 sm:px-6 py-2.5 sm:py-3 bg-gray-600 text-white text-sm sm:text-base rounded-lg hover:bg-gray-700 transition-colors"
            >
              <ArrowLeft className="w-4 h-4 sm:w-5 sm:h-5" />
              <span className="font-medium">Editar Datos</span>
            </button>
            <button
              onClick={onReset}
              className="flex items-center justify-center space-x-2 px-4 sm:px-6 py-2.5 sm:py-3 bg-medical text-white text-sm sm:text-base rounded-lg hover:bg-medical-dark transition-colors"
            >
              <RefreshCw className="w-4 h-4 sm:w-5 sm:h-5" />
              <span className="font-medium">Nuevo Audio</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

// Helper component for patient info
interface InfoItemProps {
  label: string;
  value: string;
  span?: 'full';
}

const InfoItem: React.FC<InfoItemProps> = ({ label, value, span }) => (
  <div className={span === 'full' ? 'col-span-full' : ''}>
    <p className="text-xs font-medium text-gray-600 mb-1">{label}</p>
    <p className="text-sm font-semibold text-gray-900">{value}</p>
  </div>
);

import React from 'react';
import ReactMarkdown from 'react-markdown';
import { FileText, Download, CheckCircle2, AlertTriangle, User } from 'lucide-react';
import type { MedicalReportResponse } from '../types';
import { apiClient } from '../services/api';

interface ReportViewProps {
  report: MedicalReportResponse;
}

export const ReportView: React.FC<ReportViewProps> = ({ report }) => {
  const [downloading, setDownloading] = React.useState(false);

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

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-emerald-600 to-emerald-700 p-6 text-white">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <FileText className="w-8 h-8" />
            <div>
              <h2 className="text-2xl font-bold">{report.report_type}</h2>
              <p className="text-sm text-emerald-100 mt-1">
                Informe Médico Generado
              </p>
            </div>
          </div>
          <button
            onClick={handleDownload}
            disabled={downloading}
            className="flex items-center space-x-2 px-4 py-2 bg-white text-emerald-700 rounded-lg hover:bg-emerald-50 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Download className="w-5 h-5" />
            <span className="font-medium">
              {downloading ? 'Descargando...' : 'Descargar DOCX'}
            </span>
          </button>
        </div>
      </div>

      {/* Status Badge */}
      <div className="px-6 py-4 bg-gray-50 border-b">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            {report.is_complete ? (
              <>
                <CheckCircle2 className="w-5 h-5 text-green-500" />
                <span className="text-sm font-medium text-green-700">
                  Informe Completo
                </span>
              </>
            ) : (
              <>
                <AlertTriangle className="w-5 h-5 text-yellow-500" />
                <span className="text-sm font-medium text-yellow-700">
                  Informe Incompleto
                </span>
              </>
            )}
          </div>
          {!report.is_complete && report.missing_sections.length > 0 && (
            <span className="text-xs text-gray-600">
              {report.missing_sections.length} sección(es) faltante(s)
            </span>
          )}
        </div>
      </div>

      {/* Patient Info Card */}
      <div className="p-6 bg-gradient-to-br from-blue-50 to-indigo-50 border-b">
        <div className="flex items-center space-x-2 mb-4">
          <User className="w-5 h-5 text-medical" />
          <h3 className="text-lg font-semibold text-gray-900">
            Información del Paciente
          </h3>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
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

      {/* Report Content (Markdown) */}
      <div className="p-6">
        <div className="prose prose-sm md:prose-base max-w-none">
          <ReactMarkdown
            components={{
              h1: ({ children }) => (
                <h1 className="text-3xl font-bold text-gray-900 mb-4 pb-2 border-b-2 border-medical">
                  {children}
                </h1>
              ),
              h2: ({ children }) => (
                <h2 className="text-2xl font-bold text-gray-900 mt-6 mb-3">
                  {children}
                </h2>
              ),
              h3: ({ children }) => (
                <h3 className="text-xl font-semibold text-gray-800 mt-4 mb-2">
                  {children}
                </h3>
              ),
              p: ({ children }) => (
                <p className="text-gray-700 leading-relaxed mb-3">{children}</p>
              ),
              ul: ({ children }) => (
                <ul className="list-disc list-inside space-y-1 mb-3 text-gray-700">
                  {children}
                </ul>
              ),
              li: ({ children }) => (
                <li className="ml-4">{children}</li>
              ),
              strong: ({ children }) => (
                <strong className="font-semibold text-gray-900">
                  {children}
                </strong>
              ),
            }}
          >
            {report.markdown}
          </ReactMarkdown>
        </div>
      </div>

      {/* Conclusions */}
      {report.conclusions && report.conclusions.length > 0 && (
        <div className="px-6 pb-6">
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 rounded-r">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Conclusiones
            </h3>
            <ul className="space-y-2">
              {report.conclusions.map((conclusion, index) => (
                <li key={index} className="flex items-start space-x-2">
                  <span className="text-yellow-600 mt-1">•</span>
                  <span className="text-gray-800">{conclusion}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Footer */}
      <div className="px-6 pb-6">
        <div className="text-xs text-gray-500 space-y-1">
          <p>Generado: {new Date(report.created_at).toLocaleString('es-ES')}</p>
          <p>ID de informe: {report.id}</p>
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

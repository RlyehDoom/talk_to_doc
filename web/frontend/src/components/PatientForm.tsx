import { useState, useEffect } from 'react';
import { User, Calendar, FileText } from 'lucide-react';
import type { GenerateReportRequest, PatientMetadata } from '../types';
import { Species as SpeciesEnum, Sex as SexEnum, ReportType as ReportTypeEnum } from '../types';
import { extractPatientData } from '../utils/extractPatientData';
import { extractSections, type ExtractedSection } from '../utils/extractSections';
import type { SystemError } from './SystemErrorPanel';

interface PatientFormProps {
  transcriptionId?: string;
  transcriptionText?: string;
  patientMetadata?: PatientMetadata;
  onSubmit: (request: GenerateReportRequest) => void;
  disabled?: boolean;
  onExtractionErrors?: (errors: SystemError[]) => void;
}

export const PatientForm: React.FC<PatientFormProps> = ({
  transcriptionId,
  transcriptionText,
  patientMetadata,
  onSubmit,
  disabled = false,
  onExtractionErrors,
}) => {
  const [formData, setFormData] = useState<Partial<GenerateReportRequest>>({
    transcription_id: transcriptionId,
    transcription_text: transcriptionText,
    patient_name: '',
    species: SpeciesEnum.CANINO,
    breed: '',
    age: '',
    sex: SexEnum.MACHO,
    owner_name: '',
    exam_date: new Date().toISOString().split('T')[0],
    requesting_doctor: 'CO',
    clinical_history: 'General.',
    report_type: ReportTypeEnum.ECOGRAFIA_ABDOMINAL,
    conclusions: '',
  });

  const [sections, setSections] = useState<ExtractedSection[]>([]);

  // Extract conclusions from transcription
  const extractConclusions = (text: string): string => {
    if (!text) return '';

    const lowerText = text.toLowerCase();

    // Look for conclusion keywords in Spanish
    // Capture everything after "conclusión:" or "conclusiones:" until end of text
    const conclusionPattern = /(?:conclusi[oó]n|conclusiones)[:\s,]+(.+?)$/is;
    const match = lowerText.match(conclusionPattern);

    console.log('🔍 Extracting conclusions:', {
      textLength: text.length,
      lowerTextSample: lowerText.substring(Math.max(0, lowerText.length - 100)),
      patternMatched: !!match,
      matchGroups: match ? match.length : 0,
    });

    if (match && match[1]) {
      // Get the original case text from the position found
      const matchIndex = lowerText.indexOf(match[0]);
      const conclusionStart = lowerText.indexOf(match[1], matchIndex);
      const originalConclusion = text.substring(conclusionStart).trim();

      console.log('✅ Conclusion extracted:', {
        matchedText: match[0],
        capturedGroup: match[1],
        originalConclusion: originalConclusion,
      });

      // Clean up conclusion text (remove trailing punctuation like periods if it's too long)
      return originalConclusion;
    }

    console.log('⚠️ No conclusion pattern matched');
    return '';
  };

  // Auto-fill form fields when transcription text is available
  useEffect(() => {
    if (transcriptionText) {
      const errors: SystemError[] = [];
      let extractedData: any = {};
      let extractedSections: ExtractedSection[] = [];
      let extractedConclusions = '';

      // Priority 1: Use LLM-extracted metadata from backend if available
      if (patientMetadata) {
        console.log('✓ Using LLM-extracted patient metadata from backend', patientMetadata);
        extractedData = patientMetadata;
      } else {
        // Priority 2: Fallback to frontend regex extraction
        try {
          extractedData = extractPatientData(transcriptionText);
          console.log('✓ Patient data extraction (regex) successful', extractedData);
        } catch (error) {
          const errorMessage = error instanceof Error ? error.message : 'Error desconocido';
          console.error('✗ Patient data extraction failed:', error);
          errors.push({
            type: 'extraction',
            message: 'No se pudieron extraer los datos del paciente de la transcripción',
            details: `Error: ${errorMessage}\n\nTranscripción (primeros 200 caracteres):\n${transcriptionText.substring(0, 200)}...`,
            timestamp: new Date(),
          });
        }
      }

      // Try to extract sections
      try {
        extractedSections = extractSections(transcriptionText);
        console.log('✓ Sections extraction successful:', extractedSections.length, 'sections found');
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Error desconocido';
        console.error('✗ Sections extraction failed:', error);
        errors.push({
          type: 'extraction',
          message: 'No se pudieron extraer las secciones del informe de la transcripción',
          details: `Error: ${errorMessage}`,
          timestamp: new Date(),
        });
      }

      // Try to extract conclusions
      try {
        extractedConclusions = extractConclusions(transcriptionText);
        console.log('✓ Conclusions extraction successful');
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'Error desconocido';
        console.error('✗ Conclusions extraction failed:', error);
        errors.push({
          type: 'extraction',
          message: 'No se pudieron extraer las conclusiones de la transcripción',
          details: `Error: ${errorMessage}`,
          timestamp: new Date(),
        });
      }

      // Update form data (even if some extractions failed)
      setFormData((prev) => ({
        ...prev,
        transcription_id: transcriptionId,
        transcription_text: transcriptionText,
        // Only update fields if extraction found data
        ...(extractedData.patient_name && { patient_name: extractedData.patient_name }),
        ...(extractedData.species && { species: extractedData.species }),
        ...(extractedData.breed && { breed: extractedData.breed }),
        ...(extractedData.age && { age: extractedData.age }),
        ...(extractedData.sex && { sex: extractedData.sex }),
        ...(extractedData.owner_name && { owner_name: extractedData.owner_name }),
        ...(extractedData.exam_date && { exam_date: extractedData.exam_date }),
        ...(extractedData.requesting_doctor && { requesting_doctor: extractedData.requesting_doctor }),
        ...(extractedConclusions && { conclusions: extractedConclusions }),
      }));

      setSections(extractedSections);

      // Report errors to parent component
      if (errors.length > 0 && onExtractionErrors) {
        onExtractionErrors(errors);
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [transcriptionText, transcriptionId, patientMetadata]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSectionChange = (index: number, newContent: string) => {
    setSections((prev) => {
      const updated = [...prev];
      updated[index] = { ...updated[index], content: newContent };
      return updated;
    });
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    // Validate required fields
    if (!formData.patient_name || !formData.breed || !formData.age || !formData.owner_name) {
      alert('Por favor, complete todos los campos requeridos.');
      return;
    }

    // Include sections in the request
    const requestData = {
      ...formData,
      sections: sections.map(s => ({
        name: s.name,
        content: s.content,
        order: s.order,
      })),
    };

    onSubmit(requestData as GenerateReportRequest);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-4 sm:p-6">
      <div className="flex items-center space-x-2 sm:space-x-3 mb-4 sm:mb-6">
        <User className="w-5 h-5 sm:w-6 sm:h-6 text-medical flex-shrink-0" />
        <h2 className="text-lg sm:text-xl font-bold text-gray-900">
          Información del Paciente
        </h2>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Patient Information */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label htmlFor="patient_name" className="block text-sm font-medium text-gray-700 mb-1">
              Nombre del Paciente <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="patient_name"
              name="patient_name"
              value={formData.patient_name}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
              placeholder="Ej: Dora"
            />
          </div>

          <div>
            <label htmlFor="species" className="block text-sm font-medium text-gray-700 mb-1">
              Especie <span className="text-red-500">*</span>
            </label>
            <select
              id="species"
              name="species"
              value={formData.species}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
            >
              {Object.values(SpeciesEnum).map((species) => (
                <option key={species} value={species}>
                  {species}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="breed" className="block text-sm font-medium text-gray-700 mb-1">
              Raza <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="breed"
              name="breed"
              value={formData.breed}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
              placeholder="Ej: Beagle"
            />
          </div>

          <div>
            <label htmlFor="age" className="block text-sm font-medium text-gray-700 mb-1">
              Edad <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="age"
              name="age"
              value={formData.age}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
              placeholder="Ej: 5 años"
            />
          </div>

          <div>
            <label htmlFor="sex" className="block text-sm font-medium text-gray-700 mb-1">
              Sexo <span className="text-red-500">*</span>
            </label>
            <select
              id="sex"
              name="sex"
              value={formData.sex}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
            >
              {Object.values(SexEnum).map((sex) => (
                <option key={sex} value={sex}>
                  {sex}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="owner_name" className="block text-sm font-medium text-gray-700 mb-1">
              Nombre del Propietario <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              id="owner_name"
              name="owner_name"
              value={formData.owner_name}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
              placeholder="Ej: Cristian Muñoz"
            />
          </div>
        </div>

        {/* Exam Information */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-4 border-t">
          <div>
            <label htmlFor="exam_date" className="block text-sm font-medium text-gray-700 mb-1">
              <Calendar className="inline w-4 h-4 mr-1" />
              Fecha de Examen <span className="text-red-500">*</span>
            </label>
            <input
              type="date"
              id="exam_date"
              name="exam_date"
              value={formData.exam_date}
              onChange={handleChange}
              required
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
            />
          </div>

          <div>
            <label htmlFor="requesting_doctor" className="block text-sm font-medium text-gray-700 mb-1">
              Médico Solicitante
            </label>
            <input
              type="text"
              id="requesting_doctor"
              name="requesting_doctor"
              value={formData.requesting_doctor}
              onChange={handleChange}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
              placeholder="Ej: CO"
            />
          </div>

          <div>
            <label htmlFor="report_type" className="block text-sm font-medium text-gray-700 mb-1">
              Tipo de Informe
            </label>
            <select
              id="report_type"
              name="report_type"
              value={formData.report_type}
              onChange={handleChange}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
            >
              {Object.values(ReportTypeEnum).map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="clinical_history" className="block text-sm font-medium text-gray-700 mb-1">
              Historia Clínica
            </label>
            <input
              type="text"
              id="clinical_history"
              name="clinical_history"
              value={formData.clinical_history}
              onChange={handleChange}
              disabled={disabled}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed"
              placeholder="Ej: General."
            />
          </div>
        </div>

        {/* Description Section - Editable Sections */}
        {sections.length > 0 && (
          <div className="pt-4 sm:pt-6 border-t mt-4 sm:mt-6">
            <div className="flex items-center space-x-2 mb-3 sm:mb-4">
              <FileText className="w-4 h-4 sm:w-5 sm:h-5 text-medical flex-shrink-0" />
              <h3 className="text-base sm:text-lg font-semibold text-gray-900">
                Descripción del Informe
              </h3>
            </div>
            <p className="text-xs sm:text-sm text-gray-600 mb-3 sm:mb-4 leading-relaxed">
              Revise y edite las secciones extraídas de la transcripción antes de generar el informe.
            </p>
            <div className="space-y-3 sm:space-y-4 bg-gray-50 p-3 sm:p-4 rounded-lg">
              {sections.map((section, index) => (
                <div key={index} className="space-y-1.5 sm:space-y-2">
                  <label className="block text-xs sm:text-sm font-semibold text-gray-900">
                    {section.name}:
                  </label>
                  <textarea
                    value={section.content}
                    onChange={(e) => handleSectionChange(index, e.target.value)}
                    disabled={disabled}
                    className="w-full px-2.5 sm:px-3 py-2 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-medical disabled:bg-gray-100 disabled:cursor-not-allowed text-gray-700 leading-relaxed"
                    rows={2}
                    placeholder={`Descripción de ${section.name}`}
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Conclusions Section */}
        <div className="pt-4 sm:pt-6 border-t">
          <div className="flex items-center space-x-2 mb-3 sm:mb-4">
            <FileText className="w-4 h-4 sm:w-5 sm:h-5 text-medical flex-shrink-0" />
            <h3 className="text-base sm:text-lg font-semibold text-gray-900">
              Conclusiones
            </h3>
          </div>
          <p className="text-xs sm:text-sm text-gray-600 mb-3 sm:mb-4 leading-relaxed">
            Escriba las conclusiones del examen médico. Este campo es opcional.
          </p>
          <textarea
            name="conclusions"
            value={formData.conclusions || ''}
            onChange={handleChange}
            disabled={disabled}
            placeholder="Ejemplo: Vejiga de contenido normal sin alteraciones evidentes."
            className="w-full px-2.5 sm:px-3 py-2 sm:py-3 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-medical focus:border-transparent resize-y disabled:bg-gray-100 disabled:cursor-not-allowed"
            rows={3}
          />
        </div>

        {/* Submit Button */}
        <div className="pt-3 sm:pt-4">
          <button
            type="submit"
            disabled={disabled}
            className="w-full px-4 sm:px-6 py-2.5 sm:py-3 bg-medical text-white text-sm sm:text-base font-medium rounded-lg hover:bg-medical-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-medical disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {disabled ? 'Generando Informe...' : 'Generar Informe Médico'}
          </button>
        </div>
      </form>
    </div>
  );
};

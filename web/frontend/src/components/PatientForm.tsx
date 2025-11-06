import { useState, useEffect } from 'react';
import { User, Calendar } from 'lucide-react';
import type { GenerateReportRequest } from '../types';
import { Species as SpeciesEnum, Sex as SexEnum, ReportType as ReportTypeEnum } from '../types';
import { extractPatientData } from '../utils/extractPatientData';

interface PatientFormProps {
  transcriptionId?: string;
  transcriptionText?: string;
  onSubmit: (request: GenerateReportRequest) => void;
  disabled?: boolean;
}

export const PatientForm: React.FC<PatientFormProps> = ({
  transcriptionId,
  transcriptionText,
  onSubmit,
  disabled = false,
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
  });

  // Auto-fill form fields when transcription text is available
  useEffect(() => {
    if (transcriptionText) {
      const extractedData = extractPatientData(transcriptionText);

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
      }));
    }
  }, [transcriptionText, transcriptionId]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    // Validate required fields
    if (!formData.patient_name || !formData.breed || !formData.age || !formData.owner_name) {
      alert('Por favor, complete todos los campos requeridos.');
      return;
    }

    onSubmit(formData as GenerateReportRequest);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center space-x-3 mb-6">
        <User className="w-6 h-6 text-medical" />
        <h2 className="text-xl font-bold text-gray-900">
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

        {/* Submit Button */}
        <div className="pt-4">
          <button
            type="submit"
            disabled={disabled}
            className="w-full px-6 py-3 bg-medical text-white font-medium rounded-lg hover:bg-medical-dark focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-medical disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {disabled ? 'Generando Informe...' : 'Generar Informe Médico'}
          </button>
        </div>
      </form>
    </div>
  );
};

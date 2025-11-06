/**
 * Utility to extract patient data from Spanish medical transcription text
 */

import { Species, Sex } from '../types';

export interface ExtractedPatientData {
  patient_name?: string;
  species?: Species;
  breed?: string;
  age?: string;
  sex?: Sex;
  owner_name?: string;
  exam_date?: string;
  requesting_doctor?: string;
}

/**
 * Extract patient name from transcription
 * Looks for patterns like "paciente: [name]" or just the first word(s)
 */
const extractPatientName = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "paciente: [name]" or "paciente [name]"
  const patientMatch = lowerText.match(/paciente[:\s]+([a-záéíóúñ]+)/i);
  if (patientMatch) return capitalize(patientMatch[1]);

  // Pattern: First word before comma (common in veterinary reports)
  // Example: "curoy, canino, raza mestiza..."
  const firstWordMatch = text.match(/^([a-záéíóúñ]+)/i);
  if (firstWordMatch) return capitalize(firstWordMatch[1]);

  return undefined;
};

/**
 * Extract species from transcription
 * Looks for Spanish veterinary species terms
 */
const extractSpecies = (text: string): Species | undefined => {
  const lowerText = text.toLowerCase();

  // Direct species mentions (masculine and feminine forms)
  if (lowerText.includes('canino') || lowerText.includes('canina') ||
      lowerText.includes('perro') || lowerText.includes('perra') ||
      lowerText.includes('can ')) {
    return Species.CANINO;
  }
  if (lowerText.includes('felino') || lowerText.includes('felina') ||
      lowerText.includes('gato') || lowerText.includes('gata')) {
    return Species.FELINO;
  }
  if (lowerText.includes('equino') || lowerText.includes('equina') ||
      lowerText.includes('caballo') || lowerText.includes('yegua')) {
    return Species.EQUINO;
  }
  if (lowerText.includes('bovino') || lowerText.includes('bovina') ||
      lowerText.includes('vaca') || lowerText.includes('toro')) {
    return Species.BOVINO;
  }

  return undefined;
};

/**
 * Extract breed from transcription
 * Looks for patterns like "raza [breed]" or "rasa [breed]"
 */
const extractBreed = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "raza/rasa [breed]"
  const breedMatch = lowerText.match(/ras[az][:\s]+([a-záéíóúñ\s]+?)(?=,|\.|\s+edad|\s+sexo|$)/i);
  if (breedMatch) {
    const breed = breedMatch[1].trim();
    return capitalize(breed);
  }

  return undefined;
};

/**
 * Extract age from transcription
 * Looks for patterns like "edad [X] años" or "[X] años"
 */
const extractAge = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "edad [number] años/meses"
  const ageMatch = lowerText.match(/edad[:\s]+(\d+)\s*(años?|meses?)/i);
  if (ageMatch) {
    return `${ageMatch[1]} ${ageMatch[2]}`;
  }

  // Pattern: "[number] años/meses" without "edad" prefix
  const simpleAgeMatch = lowerText.match(/(\d+)\s*(años?|meses?)/i);
  if (simpleAgeMatch) {
    return `${simpleAgeMatch[1]} ${simpleAgeMatch[2]}`;
  }

  return undefined;
};

/**
 * Extract sex from transcription
 * Looks for Spanish sex terms (masculino, femenino, macho, hembra, castrado, etc.)
 */
const extractSex = (text: string): Sex | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "sexo [sex]"
  const sexMatch = lowerText.match(/sexo[:\s]+([a-záéíóúñ\s]+?)(?=,|\.|\s+con|\s+propietario|$)/i);
  const sexText = sexMatch ? sexMatch[1].toLowerCase() : lowerText;

  // Check for castrated/sterilized
  if (sexText.includes('castrado') || sexText.includes('esterilizado') || sexText.includes('castrada') || sexText.includes('esterilizada')) {
    if (sexText.includes('macho') || sexText.includes('masculino')) {
      return Sex.MACHO_CASTRADO;
    }
    if (sexText.includes('hembra') || sexText.includes('femenino')) {
      return Sex.HEMBRA_CASTRADA;
    }
  }

  // Check for male
  if (sexText.includes('macho') || sexText.includes('masculino')) {
    return Sex.MACHO;
  }

  // Check for female
  if (sexText.includes('hembra') || sexText.includes('femenino') || sexText.includes('femenina')) {
    return Sex.HEMBRA;
  }

  return undefined;
};

/**
 * Extract owner name from transcription
 * Looks for patterns like "propietario [name]" or "dueño [name]"
 */
const extractOwnerName = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "propietario es [name]" or "dueño es [name]"
  const ownerMatch = lowerText.match(/(?:propietario|dueño|dueña)[:\s]+(?:es\s+)?([a-záéíóúñ\s]+?)(?=,|\.|\s+el doctor|\s+la fecha|$)/i);
  if (ownerMatch) {
    const name = ownerMatch[1].trim();
    return capitalizeWords(name);
  }

  return undefined;
};

/**
 * Extract exam date from transcription
 * Looks for date patterns in Spanish format
 */
const extractExamDate = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "fecha de [day] de [month] de [year]" or "[day] de [month] de [year]"
  const dateMatch = lowerText.match(/(?:fecha[:\s]+(?:de\s+)?)?(\d{1,2})\s+de\s+([a-záéíóúñ]+)\s+de\s+(\d{4})/i);
  if (dateMatch) {
    const day = parseInt(dateMatch[1]);
    const monthName = dateMatch[2].toLowerCase();
    const year = parseInt(dateMatch[3]);

    const months: Record<string, number> = {
      'enero': 0, 'febrero': 1, 'marzo': 2, 'abril': 3,
      'mayo': 4, 'junio': 5, 'julio': 6, 'agosto': 7,
      'septiembre': 8, 'octubre': 9, 'noviembre': 10, 'diciembre': 11
    };

    const month = months[monthName];
    if (month !== undefined) {
      const date = new Date(year, month, day);
      return date.toISOString().split('T')[0]; // YYYY-MM-DD format
    }
  }

  return undefined;
};

/**
 * Extract requesting doctor from transcription
 * Looks for patterns like "doctor solicitante [name]" or "médico solicitante [name]"
 */
const extractRequestingDoctor = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern: "doctor/médico solicitante [name]"
  const doctorMatch = lowerText.match(/(?:doctor|médico|medico)\s+solicitante[:\s]+(?:es\s+)?([a-záéíóúñ\s]+?)(?=,|\.|\s+como|\s+descripción|$)/i);
  if (doctorMatch) {
    const name = doctorMatch[1].trim();
    return capitalizeWords(name);
  }

  return undefined;
};

/**
 * Capitalize first letter of a string
 */
const capitalize = (str: string): string => {
  return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
};

/**
 * Capitalize first letter of each word
 */
const capitalizeWords = (str: string): string => {
  return str.split(/\s+/).map(word => capitalize(word)).join(' ');
};

/**
 * Main function to extract all patient data from transcription text
 */
export const extractPatientData = (transcriptionText: string): ExtractedPatientData => {
  if (!transcriptionText) return {};

  return {
    patient_name: extractPatientName(transcriptionText),
    species: extractSpecies(transcriptionText),
    breed: extractBreed(transcriptionText),
    age: extractAge(transcriptionText),
    sex: extractSex(transcriptionText),
    owner_name: extractOwnerName(transcriptionText),
    exam_date: extractExamDate(transcriptionText),
    requesting_doctor: extractRequestingDoctor(transcriptionText),
  };
};

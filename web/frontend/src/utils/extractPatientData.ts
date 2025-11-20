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
 * Looks for patterns like "nombre [name]", "paciente: [name]", or first word before comma
 */
const extractPatientName = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern 1: "nombre [name]" (most common in reports)
  const nameMatch = lowerText.match(/nombre[:\s]+([a-záéíóúñ]+)/i);
  if (nameMatch) {
    console.log('🐕 Patient name extracted (Pattern 1 - nombre):', nameMatch[1]);
    return capitalize(nameMatch[1]);
  }

  // Pattern 2: "paciente: [name]" or "paciente [name]"
  const patientMatch = lowerText.match(/paciente[:\s]+([a-záéíóúñ]+)/i);
  if (patientMatch) {
    console.log('🐕 Patient name extracted (Pattern 2 - paciente):', patientMatch[1]);
    return capitalize(patientMatch[1]);
  }

  // Pattern 3: First word before comma (fallback, common in veterinary reports)
  // Example: "curoy, canino, raza mestiza..."
  // Only use if word is followed by comma and species keywords
  const firstWordMatch = text.match(/^([a-záéíóúñ]+),\s*(?:canin[oa]|felin[oa]|equin[oa]|bovin[oa])/i);
  if (firstWordMatch) {
    console.log('🐕 Patient name extracted (Pattern 3 - first word before comma):', firstWordMatch[1]);
    return capitalize(firstWordMatch[1]);
  }

  console.log('⚠️ No patient name pattern matched');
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

  // Pattern 1: "raza/rasa [breed]" (most explicit and direct)
  // Matches: "raza mestiza", "rasa labrador", etc.
  // Skip auxiliary verbs like "es" - "raza es canino" should capture "canino", not "es"
  const breedMatch1 = lowerText.match(/\bra[sz]a\s+(?:es\s+)?([a-záéíóúñ]+)/i);
  if (breedMatch1) {
    const breed = breedMatch1[1].trim();
    // Filter out words that follow "raza" but aren't breed names
    const excludeWords = ['el', 'la', 'los', 'las', 'de', 'con', 'y', 'del', 'es'];
    if (breed.length > 0 && !excludeWords.includes(breed.toLowerCase())) {
      console.log('🐕 Breed extracted (Pattern 1):', breed);
      return capitalize(breed);
    }
  }

  // Pattern 2: After species mention, capture word before "edad" or "sexo"
  // Example: "pesicanina, raza mestiza, edad" or "canino mestiza edad"
  const breedMatch2 = lowerText.match(/(?:canin[oa]|felin[oa]|equin[oa]|bovin[oa])[^,]*,\s*(?:ra[sz]a\s+)?([a-záéíóúñ]+)(?:\s+|\s*,\s*)(?:edad|sexo)/i);
  if (breedMatch2) {
    const breed = breedMatch2[1].trim();
    // Filter out common words that aren't breeds
    const excludeWords = ['el', 'la', 'los', 'las', 'de', 'con', 'y', 'edad', 'años', 'año', 'meses', 'mes', 'sexo', 'macho', 'hembra'];
    if (breed.length > 0 && !excludeWords.includes(breed.toLowerCase())) {
      console.log('🐕 Breed extracted (Pattern 2):', breed);
      return capitalize(breed);
    }
  }

  // Pattern 3: Simple pattern after species without age/sex anchor
  const breedMatch3 = lowerText.match(/(?:canin[oa]|felin[oa]|equin[oa]|bovin[oa])[,\s]+([a-záéíóúñ]+)/i);
  if (breedMatch3) {
    const breed = breedMatch3[1].trim();
    const excludeWords = ['el', 'la', 'los', 'las', 'de', 'con', 'y', 'edad', 'años', 'año', 'meses', 'mes', 'sexo', 'macho', 'hembra', 'raza', 'rasa'];
    if (breed.length > 2 && !excludeWords.includes(breed.toLowerCase())) {
      console.log('🐕 Breed extracted (Pattern 3):', breed);
      return capitalize(breed);
    }
  }

  console.log('⚠️ No breed pattern matched');
  return undefined;
};

/**
 * Convert Spanish number words to digits
 */
const spanishNumberToDigit = (word: string): string | undefined => {
  const numbers: Record<string, string> = {
    'un': '1', 'uno': '1', 'una': '1',
    'dos': '2',
    'tres': '3',
    'cuatro': '4',
    'cinco': '5',
    'seis': '6',
    'siete': '7',
    'ocho': '8',
    'nueve': '9',
    'diez': '10',
    'once': '11',
    'doce': '12',
    'trece': '13',
    'catorce': '14',
    'quince': '15',
    'dieciséis': '16', 'dieciseis': '16',
    'diecisiete': '17',
    'dieciocho': '18',
    'diecinueve': '19',
    'veinte': '20',
  };
  return numbers[word.toLowerCase()];
};

/**
 * Extract age from transcription
 * Looks for patterns like "edad [X] años" or "[X] años"
 * Supports both numeric and word forms (e.g., "8 años" or "ocho años")
 */
const extractAge = (text: string): string | undefined => {
  const lowerText = text.toLowerCase();

  // Pattern 1: "edad [number/word] años/meses/año/mes"
  const ageMatch1 = lowerText.match(/edad[:\s]+(\d+|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|once|doce|trece|catorce|quince|dieciséis|dieciseis|diecisiete|dieciocho|diecinueve|veinte)\s*(años?|meses?|año|mes)/i);
  if (ageMatch1) {
    let number = ageMatch1[1];
    // Convert word to number if needed
    if (!/^\d+$/.test(number)) {
      const digit = spanishNumberToDigit(number);
      if (digit) number = digit;
    }
    const unit = ageMatch1[2];
    const normalizedUnit = unit.includes('año') ? 'años' : 'meses';
    return `${number} ${normalizedUnit}`;
  }

  // Pattern 2: "de [number] años/meses"
  const ageMatch2 = lowerText.match(/de\s+(\d+)\s*(años?|meses?|año|mes)/i);
  if (ageMatch2) {
    const number = ageMatch2[1];
    const unit = ageMatch2[2];
    const normalizedUnit = unit.includes('año') ? 'años' : 'meses';
    return `${number} ${normalizedUnit}`;
  }

  // Pattern 3: "[number] años/meses" (standalone, first occurrence)
  const ageMatch3 = lowerText.match(/(\d+)\s*(años?|meses?|año|mes)(?!\s+de)/i);
  if (ageMatch3) {
    const number = ageMatch3[1];
    const unit = ageMatch3[2];
    const normalizedUnit = unit.includes('año') ? 'años' : 'meses';
    return `${number} ${normalizedUnit}`;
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
const extractExamDate = (text: string): string => {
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

  // If no date found in transcription, return today's date
  console.log('📅 No exam date found in transcription, using current date');
  return new Date().toISOString().split('T')[0]; // YYYY-MM-DD format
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

  const extracted = {
    patient_name: extractPatientName(transcriptionText),
    species: extractSpecies(transcriptionText),
    breed: extractBreed(transcriptionText),
    age: extractAge(transcriptionText),
    sex: extractSex(transcriptionText),
    owner_name: extractOwnerName(transcriptionText),
    exam_date: extractExamDate(transcriptionText),
    requesting_doctor: extractRequestingDoctor(transcriptionText),
  };

  // Debug logging
  console.log('🔍 Patient Data Extraction Debug:', {
    transcriptionText: transcriptionText.substring(0, 200) + '...',
    extracted
  });

  return extracted;
};

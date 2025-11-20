/**
 * Utility to extract organ/system sections from Spanish veterinary transcription text
 */

export interface ExtractedSection {
  name: string;
  content: string;
  order: number;
}

// Standard ecographic abdomen sections in order
const STANDARD_SECTIONS = [
  "Vejiga",
  "Uretra",
  "Reproductivo",
  "Bazo",
  "Riñón izquierdo",
  "Riñón derecho",
  "Estómago",
  "Duodeno",
  "Yeyuno",
  "Íleon",
  "Colon",
  "Hígado",
  "Vesícula biliar",
  "Linfonodos",
  "Páncreas",
  "Adrenal izquierda",
  "Adrenal derecha",
  "Cavidad peritoneal",
  "Otros",
  "Imagen diafragmática",
];

/**
 * Extract content for a specific section from transcription text
 */
const extractSectionContent = (text: string, sectionName: string): string => {
  const lowerText = text.toLowerCase();
  const lowerSectionName = sectionName.toLowerCase();

  // Create regex patterns for this section
  // Pattern 1: "section_name: content" until first period (simple case)
  const pattern1 = new RegExp(
    `${lowerSectionName}[:\\s,]+([^.]+)\\.`,
    'i'
  );

  // Pattern 2: Look for section name followed by description until next section, conclusion keywords, or period
  const pattern2 = new RegExp(
    `${lowerSectionName}[:\\s,]+(.+?)(?=(?:vejiga|uretra|reproductivo|bazo|riñón|estómago|duodeno|yeyuno|íleon|colon|hígado|vesícula|linfonodos|páncreas|adrenal|cavidad|otros|imagen|conclusi[oó]n|conclusiones|\\.|$))`,
    'i'
  );

  // Try pattern 1 first
  const match1 = lowerText.match(pattern1);
  if (match1 && match1[1]) {
    // Get the original case from the original text
    const startIndex = lowerText.indexOf(match1[0]);
    const originalContent = text.substring(
      startIndex + lowerSectionName.length,
      startIndex + match1[0].length - 1
    ).replace(/^[:\s,]+/, '').trim();

    if (originalContent.length > 0) {
      return originalContent;
    }
  }

  // Try pattern 2
  const match2 = lowerText.match(pattern2);
  if (match2 && match2[1]) {
    const startIndex = lowerText.indexOf(match2[0]);
    const originalContent = text.substring(
      startIndex + lowerSectionName.length,
      startIndex + match2[0].length
    ).replace(/^[:\s,]+/, '').trim();

    if (originalContent.length > 0 && originalContent.length < 500) {
      return originalContent;
    }
  }

  return '';
};

/**
 * Extract all sections from transcription text
 */
export const extractSections = (transcriptionText: string): ExtractedSection[] => {
  if (!transcriptionText) return [];

  const extractedSections: ExtractedSection[] = [];

  STANDARD_SECTIONS.forEach((sectionName, index) => {
    const content = extractSectionContent(transcriptionText, sectionName);

    if (content) {
      extractedSections.push({
        name: sectionName,
        content,
        order: index,
      });

      // Debug logging for each extracted section
      console.log(`📝 Extracted ${sectionName}:`, content);
    }
  });

  console.log('📋 Sections extracted:', extractedSections.length, 'from', STANDARD_SECTIONS.length, 'total');
  console.log('Full transcription text:', transcriptionText);

  return extractedSections.sort((a, b) => a.order - b.order);
};

/**
 * Get all standard section names
 */
export const getAllStandardSections = (): string[] => {
  return [...STANDARD_SECTIONS];
};

"""Post-processor for veterinary transcription corrections."""

import json
import re
from pathlib import Path
from typing import Dict, List, Tuple, Pattern

import structlog

logger = structlog.get_logger()


class TranscriptionPostProcessor:
    """Post-processes transcriptions to fix common errors in veterinary context.

    Applies context-aware corrections for terms that Whisper commonly transcribes
    incorrectly due to phonetic similarity but different meanings.

    Correction rules are loaded from veterinary_terms.json for easy maintenance.
    """

    def __init__(self, terms_file: Path = None):
        """Initialize post-processor with veterinary-specific correction rules.

        Args:
            terms_file: Path to JSON file with correction terms.
                       If None, uses default veterinary_terms.json
        """
        if terms_file is None:
            terms_file = Path(__file__).parent / "veterinary_terms.json"

        # Load correction terms from JSON
        self._load_terms(terms_file)

        logger.info(
            "Loaded veterinary correction terms",
            word_corrections=len(self._word_corrections),
            phrase_patterns=len(self._phrase_patterns),
            species_normalizations=len(self._species_corrections),
        )

    def _load_terms(self, terms_file: Path) -> None:
        """Load correction terms from JSON file.

        Args:
            terms_file: Path to JSON file with correction terms
        """
        try:
            with open(terms_file, 'r', encoding='utf-8') as f:
                terms_data = json.load(f)

            # Build flat word corrections dictionary from all categories
            self._word_corrections: Dict[str, str] = {}

            word_corrections = terms_data.get("word_corrections", {})
            for category, terms in word_corrections.items():
                if category.startswith("_"):  # Skip comments
                    continue
                if isinstance(terms, dict):
                    self._word_corrections.update(terms)

            # Build phrase patterns from JSON
            self._phrase_patterns: List[Tuple[Pattern, str]] = []

            phrase_patterns = terms_data.get("phrase_patterns", {})
            for pattern_name, pattern_data in phrase_patterns.items():
                if pattern_name.startswith("_"):  # Skip comments
                    continue

                pattern_str = pattern_data.get("pattern")
                replacement = pattern_data.get("replacement")
                flags_list = pattern_data.get("flags", [])

                # Convert string flags to re flags
                flags = 0
                if "IGNORECASE" in flags_list:
                    flags |= re.IGNORECASE
                if "MULTILINE" in flags_list:
                    flags |= re.MULTILINE
                if "DOTALL" in flags_list:
                    flags |= re.DOTALL

                compiled_pattern = re.compile(pattern_str, flags)
                self._phrase_patterns.append((compiled_pattern, replacement))

            # Load species normalization
            self._species_corrections = terms_data.get("species_normalization", {})

            logger.info(
                "Successfully loaded veterinary terms",
                terms_file=str(terms_file),
                word_corrections_count=len(self._word_corrections),
                phrase_patterns_count=len(self._phrase_patterns),
            )

        except FileNotFoundError:
            logger.error(
                "Veterinary terms file not found",
                terms_file=str(terms_file),
            )
            # Initialize with empty dicts to avoid errors
            self._word_corrections = {}
            self._phrase_patterns = []
            self._species_corrections = {}

        except json.JSONDecodeError as e:
            logger.error(
                "Invalid JSON in veterinary terms file",
                terms_file=str(terms_file),
                error=str(e),
            )
            # Initialize with empty dicts to avoid errors
            self._word_corrections = {}
            self._phrase_patterns = []
            self._species_corrections = {}

    def process(self, text: str) -> str:
        """Apply all post-processing corrections to transcription text.

        Args:
            text: Raw transcription text from Whisper

        Returns:
            Corrected transcription text
        """
        if not text:
            return text

        original_text = text

        # Step 1: Apply phrase-level pattern corrections (most specific)
        for pattern, replacement in self._phrase_patterns:
            text = pattern.sub(replacement, text)

        # Step 2: Apply word-level corrections
        words = text.split()
        corrected_words = []

        for word in words:
            # Clean punctuation for matching
            clean_word = word.strip('.,;:!?¿¡()"').lower()

            # Check if word needs correction
            if clean_word in self._word_corrections:
                # Get correction from dictionary
                corrected = self._word_corrections[clean_word]

                # Debug logging for specific word
                if clean_word == "vaso":
                    logger.info(
                        "🔍 DEBUG: Processing 'vaso'",
                        original_word=word,
                        clean_word=clean_word,
                        dictionary_correction=corrected,
                        first_char_upper=word[0].isupper() if word else False,
                    )

                # Preserve capitalization from original word
                if word and word[0].isupper():
                    corrected = corrected.capitalize()
                elif word and word[0].islower():
                    # If original word starts with lowercase, make correction lowercase too
                    corrected = corrected.lower()

                # Reattach punctuation
                for char in word:
                    if char in '.,;:!?¿¡()"' and char not in corrected:
                        if word.index(char) == 0:
                            corrected = char + corrected
                        else:
                            corrected = corrected + char

                # Debug logging for specific word
                if clean_word == "vaso":
                    logger.info(
                        "✅ DEBUG: Corrected 'vaso'",
                        original=word,
                        corrected=corrected,
                    )

                corrected_words.append(corrected)
            else:
                corrected_words.append(word)

        text = ' '.join(corrected_words)

        # Log if corrections were made
        if text != original_text:
            logger.info(
                "Applied transcription corrections",
                changes_made=True,
                original_length=len(original_text),
                corrected_length=len(text),
            )

        return text

    def correct_species(self, species_text: str) -> str:
        """Normalize species text to standard form.

        Args:
            species_text: Raw species text from transcription

        Returns:
            Normalized species name
        """
        species_lower = species_text.lower().strip()
        return self._species_corrections.get(species_lower, species_text)

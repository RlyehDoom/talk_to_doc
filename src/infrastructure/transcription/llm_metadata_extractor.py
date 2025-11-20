"""LLM-based metadata extractor for veterinary transcriptions."""

import json
import structlog
from typing import Optional, Dict, Any
from pathlib import Path
import httpx

logger = structlog.get_logger()


class LLMMetadataExtractor:
    """Extracts structured metadata from veterinary transcriptions using LLM."""

    def __init__(
        self,
        enabled: bool = True,
        model: str = "gemma2",
        ollama_url: str = "http://localhost:11434",
        timeout: float = 30.0,
        template_path: Optional[Path] = None,
    ):
        """Initialize LLM metadata extractor.

        Args:
            enabled: Whether to use LLM metadata extraction (default: True)
            model: Ollama model name (default: llama3.2:1b)
            ollama_url: Ollama API URL (default: http://localhost:11434)
            timeout: Request timeout in seconds (default: 30.0)
            template_path: Path to prompt template file
        """
        self.enabled = enabled
        self.model = model
        self.ollama_url = ollama_url
        self.timeout = timeout
        self._client = httpx.AsyncClient(timeout=timeout)

        # Load prompt template
        if template_path is None:
            template_path = (
                Path(__file__).parent.parent.parent.parent
                / "templates"
                / "llm"
                / "metadata_extraction.md"
            )
        self.template_path = template_path
        self._prompt_template = self._load_template()

        if self.enabled:
            logger.info(
                "LLM metadata extractor initialized",
                model=model,
                ollama_url=ollama_url,
                template=str(template_path),
            )
        else:
            logger.info("LLM metadata extraction disabled")

    async def extract_metadata(self, text: str) -> Optional[Dict[str, Any]]:
        """Extract structured metadata from transcription text.

        Args:
            text: Transcription text from Whisper

        Returns:
            Dictionary with extracted metadata fields, or None if extraction fails
        """
        if not self.enabled:
            return None

        if not text or len(text.strip()) == 0:
            return None

        log = logger.bind(text_length=len(text))

        print(f"\n{'='*80}")
        print(f"🔍 LLM METADATA EXTRACTION STARTING")
        print(f"{'='*80}")
        print(f"Model: {self.model}")
        print(f"Input length: {len(text)} characters")
        print(f"{'='*80}\n")

        log.info("Starting LLM metadata extraction", model=self.model)

        try:
            # Build extraction prompt
            prompt = self._build_extraction_prompt(text)

            # Call Ollama API
            print("⏳ Calling Ollama API for metadata extraction...")
            response = await self._client.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "keep_alive": -1,  # Keep model in memory indefinitely
                    "options": {
                        "temperature": 0.2,  # Low temperature for structured output
                        "top_p": 0.9,
                        "num_predict": 512,  # Response length for JSON metadata
                    },
                },
            )
            print("✅ Ollama API responded")

            if response.status_code != 200:
                log.error(
                    "LLM API request failed",
                    status_code=response.status_code,
                    response=response.text,
                )
                return None

            result = response.json()
            raw_response = result.get("response", "").strip()

            if not raw_response:
                log.warning("LLM returned empty response")
                print("⚠️  LLM returned empty response")
                return None

            # Parse JSON response
            metadata = self._parse_json_response(raw_response)

            if metadata:
                # Validate and normalize metadata
                metadata = self._validate_and_normalize_metadata(metadata)

                print(f"\n✅ Metadata extraction completed")
                print(f"   Extracted fields: {list(metadata.keys())}")
                print(f"   Patient: {metadata.get('patient_name', 'N/A')}")
                print(f"   Species: {metadata.get('species', 'N/A')}")
                print(f"   Owner: {metadata.get('owner_name', 'N/A')}\n")

                log.info(
                    "Metadata extraction completed",
                    fields_extracted=len(metadata),
                    patient_name=metadata.get("patient_name"),
                    species=metadata.get("species"),
                )
            else:
                print("⚠️  Failed to parse metadata from LLM response")

            return metadata

        except httpx.ConnectError as e:
            log.warning(
                "Could not connect to Ollama API, skipping metadata extraction",
                error=str(e),
                ollama_url=self.ollama_url,
            )
            return None

        except Exception as e:
            log.error(
                "Metadata extraction failed",
                error=str(e),
                error_type=type(e).__name__,
            )
            return None

    def _load_template(self) -> str:
        """Load prompt template from file.

        Returns:
            Prompt template string
        """
        try:
            if not self.template_path.exists():
                logger.warning(
                    "Template file not found, using fallback prompt",
                    template_path=str(self.template_path),
                )
                return self._get_fallback_template()

            with open(self.template_path, "r", encoding="utf-8") as f:
                template = f.read()

            logger.info(
                "Loaded metadata extraction template from file",
                template_path=str(self.template_path),
                template_length=len(template),
            )
            return template

        except Exception as e:
            logger.error(
                "Failed to load template, using fallback",
                error=str(e),
                template_path=str(self.template_path),
            )
            return self._get_fallback_template()

    def _get_fallback_template(self) -> str:
        """Get fallback template if file loading fails."""
        return """Extrae la siguiente información de la transcripción veterinaria.
Responde SOLO con JSON válido, sin explicaciones adicionales.

Campos: patient_name, species, breed, age, sex, owner_name, exam_date, requesting_doctor

TRANSCRIPCIÓN:
{text}

RESPUESTA JSON:"""

    def _build_extraction_prompt(self, text: str) -> str:
        """Build extraction prompt with transcription text.

        Args:
            text: Transcription text

        Returns:
            Complete prompt for LLM
        """
        return self._prompt_template.replace("{text}", text)

    def _parse_json_response(self, response: str) -> Optional[Dict[str, Any]]:
        """Parse JSON from LLM response, handling various formats.

        Args:
            response: Raw LLM response text

        Returns:
            Parsed dictionary or None if parsing fails
        """
        try:
            # Try direct JSON parsing
            return json.loads(response)
        except json.JSONDecodeError:
            pass

        # Try to extract JSON from markdown code blocks
        if "```json" in response:
            try:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            except (IndexError, json.JSONDecodeError):
                pass

        # Try to extract JSON from code blocks without language
        if "```" in response:
            try:
                json_str = response.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            except (IndexError, json.JSONDecodeError):
                pass

        # Try to find JSON object in the response
        try:
            start = response.index("{")
            end = response.rindex("}") + 1
            json_str = response[start:end]
            return json.loads(json_str)
        except (ValueError, json.JSONDecodeError):
            pass

        logger.warning(
            "Failed to parse JSON from LLM response",
            response_preview=response[:200],
        )
        return None

    def _validate_and_normalize_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize extracted metadata.

        Args:
            metadata: Raw metadata from LLM

        Returns:
            Validated and normalized metadata
        """
        # Normalize species to valid enum values
        if "species" in metadata and metadata["species"]:
            species_raw = str(metadata["species"]).lower().strip()

            # Mapping of common variations to valid species
            species_mapping = {
                # Canino variations
                "canino": "Canino",
                "canina": "Canino",
                "can": "Canino",
                "perro": "Canino",
                "perra": "Canino",
                "cadequilo": "Canino",  # Common misrecognition
                "canequilo": "Canino",  # Common misrecognition

                # Felino variations
                "felino": "Felino",
                "felina": "Felino",
                "gato": "Felino",
                "gata": "Felino",
                "fel": "Felino",

                # Equino variations
                "equino": "Equino",
                "equina": "Equino",
                "caballo": "Equino",
                "yegua": "Equino",

                # Bovino variations
                "bovino": "Bovino",
                "bovina": "Bovino",
                "vaca": "Bovino",
                "toro": "Bovino",
                "buey": "Bovino",
            }

            normalized_species = species_mapping.get(species_raw, "Otro")

            if normalized_species != metadata["species"]:
                logger.info(
                    "Normalized species value",
                    original=metadata["species"],
                    normalized=normalized_species,
                )
                print(f"   ⚠️  Species normalized: '{metadata['species']}' → '{normalized_species}'")

            metadata["species"] = normalized_species

        # Normalize sex to valid enum values
        if "sex" in metadata and metadata["sex"]:
            sex_raw = str(metadata["sex"]).lower().strip()

            sex_mapping = {
                "macho": "Macho",
                "masculino": "Macho",
                "m": "Macho",
                "hembra": "Hembra",
                "femenino": "Hembra",
                "h": "Hembra",
                "f": "Hembra",
                "macho castrado": "Macho Castrado",
                "castrado": "Macho Castrado",
                "hembra castrada": "Hembra Castrada",
                "castrada": "Hembra Castrada",
            }

            normalized_sex = sex_mapping.get(sex_raw)
            if normalized_sex and normalized_sex != metadata["sex"]:
                logger.info(
                    "Normalized sex value",
                    original=metadata["sex"],
                    normalized=normalized_sex,
                )
                metadata["sex"] = normalized_sex

        return metadata

    async def close(self) -> None:
        """Close HTTP client."""
        await self._client.aclose()

    def __del__(self):
        """Cleanup on deletion."""
        try:
            import asyncio

            loop = asyncio.get_event_loop()
            if loop.is_running():
                loop.create_task(self.close())
            else:
                loop.run_until_complete(self.close())
        except Exception:
            pass  # Ignore cleanup errors

"""LLM-based intelligent post-processor for transcriptions.

This module uses a local LLM to intelligently correct transcription errors,
especially for veterinary context, proper names, and spelled-out text.
"""

import structlog
from typing import Optional
from pathlib import Path
import httpx

logger = structlog.get_logger()


class LLMPostProcessor:
    """Post-processes transcriptions using a local LLM for intelligent corrections."""

    def __init__(
        self,
        enabled: bool = False,
        model: str = "llama3.2:1b",
        ollama_url: str = "http://localhost:11434",
        timeout: float = 30.0,
        template_path: Optional[Path] = None,
    ):
        """Initialize LLM post-processor.

        Args:
            enabled: Whether to use LLM post-processing (default: False)
            model: Ollama model name (default: llama3.2:1b)
            ollama_url: Ollama API URL (default: http://localhost:11434)
            timeout: Request timeout in seconds (default: 30.0)
            template_path: Path to prompt template file (default: templates/llm/veterinary_transcription_correction.md)
        """
        self.enabled = enabled
        self.model = model
        self.ollama_url = ollama_url
        self.timeout = timeout
        self._client = httpx.AsyncClient(timeout=timeout)

        # Load prompt template
        if template_path is None:
            template_path = Path(__file__).parent.parent.parent.parent / "templates" / "llm" / "veterinary_transcription_correction.md"
        self.template_path = template_path
        self._prompt_template = self._load_template()

        if self.enabled:
            logger.info(
                "LLM post-processor initialized",
                model=model,
                ollama_url=ollama_url,
                template=str(template_path),
            )
        else:
            logger.info("LLM post-processor disabled")

    async def process(self, text: str) -> str:
        """Process transcription text with LLM for intelligent corrections.

        Args:
            text: Raw transcription text from Whisper

        Returns:
            Corrected and improved text
        """
        if not self.enabled:
            return text

        if not text or len(text.strip()) == 0:
            return text

        log = logger.bind(text_length=len(text))

        print(f"\n{'='*80}")
        print(f"🤖 LLM POST-PROCESSING STARTING")
        print(f"{'='*80}")
        print(f"Model: {self.model}")
        print(f"URL: {self.ollama_url}")
        print(f"Input length: {len(text)} characters")
        print(f"{'='*80}\n")

        log.info("Starting LLM post-processing", model=self.model, text_length=len(text))

        try:
            # Build specialized prompt for veterinary transcription correction
            prompt = self._build_correction_prompt(text)

            # Call Ollama API
            print("⏳ Calling Ollama API...")
            response = await self._client.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "keep_alive": -1,  # Keep model in memory indefinitely
                    "options": {
                        "temperature": 0.3,  # Balanced temperature for variety without randomness
                        "top_p": 0.9,
                        "top_k": 40,
                        "repeat_penalty": 1.2,  # Penalize repetitions
                        "frequency_penalty": 0.7,  # Reduce repeated tokens
                        "presence_penalty": 0.6,  # Encourage new topics
                        "num_predict": 512,  # Limit response length (prevent runaway generation)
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
                return text  # Return original text on error

            result = response.json()
            corrected_text = result.get("response", "").strip()

            if not corrected_text:
                log.warning("LLM returned empty response, using original text")
                print("⚠️  LLM returned empty response, using original text")
                return text

            print(f"\n✅ LLM processing completed")
            print(f"   Original length: {len(text)} characters")
            print(f"   Corrected length: {len(corrected_text)} characters")
            print(f"   Changes made: {'Yes' if text != corrected_text else 'No'}\n")

            log.info(
                "LLM post-processing completed",
                original_length=len(text),
                corrected_length=len(corrected_text),
                changes_made=text != corrected_text,
            )

            return corrected_text

        except httpx.ConnectError as e:
            log.warning(
                "Could not connect to Ollama API, skipping LLM post-processing",
                error=str(e),
                ollama_url=self.ollama_url,
            )
            return text

        except Exception as e:
            log.error(
                "LLM post-processing failed",
                error=str(e),
                error_type=type(e).__name__,
            )
            return text  # Return original text on error

    def _load_template(self) -> str:
        """Load prompt template from file.

        Returns:
            Prompt template string

        Raises:
            FileNotFoundError: If template file doesn't exist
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
                "Loaded prompt template from file",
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
        return """Eres un asistente especializado en corregir transcripciones de audio médico veterinario.

Corrige la siguiente transcripción automática:
- Convierte deletreos a palabras correctas
- Capitaliza nombres propios
- Corrige términos médicos veterinarios
- NO inventes información
- NO repitas el texto
- Responde SOLO con la transcripción corregida

TRANSCRIPCIÓN ORIGINAL:
{text}

TRANSCRIPCIÓN CORREGIDA:"""

    def _build_correction_prompt(self, text: str) -> str:
        """Build specialized prompt for veterinary transcription correction.

        Args:
            text: Raw transcription text

        Returns:
            Prompt for LLM
        """
        return self._prompt_template.replace("{text}", text)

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

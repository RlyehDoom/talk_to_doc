"""API routes for veterinary terms management."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

logger = structlog.get_logger()

router = APIRouter(
    prefix="/veterinary-terms",
    tags=["veterinary-terms"],
)

# Path to veterinary terms JSON
TERMS_FILE = Path(__file__).parent.parent.parent.parent / "src" / "infrastructure" / "transcription" / "veterinary_terms.json"


class WordCorrection(BaseModel):
    """Word correction entry."""
    incorrect: str = Field(..., description="Incorrect term")
    correct: str = Field(..., description="Correct term")
    category: str = Field(..., description="Category (anatomical_terms, medical_terms, etc.)")


class PhrasePattern(BaseModel):
    """Phrase pattern entry."""
    name: str = Field(..., description="Pattern name")
    pattern: str = Field(..., description="Regex pattern")
    replacement: str = Field(..., description="Replacement text")
    description: str = Field(..., description="Description of what this corrects")


class VeterinaryTermsResponse(BaseModel):
    """Complete veterinary terms data."""
    word_corrections: Dict[str, Dict[str, str]]
    phrase_patterns: Dict[str, Dict[str, Any]]
    species_normalization: Dict[str, str]


def _load_terms() -> dict:
    """Load veterinary terms from JSON file."""
    try:
        with open(TERMS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error("Failed to load veterinary terms", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to load veterinary terms: {e}"
        )


def _save_terms(data: dict) -> None:
    """Save veterinary terms to JSON file."""
    try:
        with open(TERMS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error("Failed to save veterinary terms", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save veterinary terms: {e}"
        )


@router.get("/", response_model=VeterinaryTermsResponse)
async def get_all_terms():
    """Get all veterinary terms."""
    logger.debug("Fetching all veterinary terms")
    data = _load_terms()
    return data


@router.get("/words")
async def get_word_corrections():
    """Get all word corrections grouped by category."""
    logger.debug("Fetching word corrections")
    data = _load_terms()
    return data.get("word_corrections", {})


@router.get("/patterns")
async def get_phrase_patterns():
    """Get all phrase patterns."""
    logger.debug("Fetching phrase patterns")
    data = _load_terms()
    return data.get("phrase_patterns", {})


@router.post("/words", status_code=status.HTTP_201_CREATED)
async def add_word_correction(correction: WordCorrection):
    """Add a new word correction."""
    logger.info(
        "Adding word correction",
        incorrect=correction.incorrect,
        correct=correction.correct,
        category=correction.category
    )

    data = _load_terms()

    # Validate category exists
    if correction.category not in data["word_corrections"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid category: {correction.category}"
        )

    # Add the correction
    data["word_corrections"][correction.category][correction.incorrect] = correction.correct

    _save_terms(data)

    return {
        "message": "Word correction added successfully",
        "correction": correction.dict()
    }


@router.delete("/words/{category}/{incorrect_term}")
async def delete_word_correction(category: str, incorrect_term: str):
    """Delete a word correction."""
    logger.info(
        "Deleting word correction",
        category=category,
        incorrect_term=incorrect_term
    )

    data = _load_terms()

    # Validate category exists
    if category not in data["word_corrections"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Category not found: {category}"
        )

    # Delete the correction
    if incorrect_term in data["word_corrections"][category]:
        del data["word_corrections"][category][incorrect_term]
        _save_terms(data)
        return {
            "message": "Word correction deleted successfully",
            "category": category,
            "term": incorrect_term
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Term not found: {incorrect_term}"
        )


@router.post("/patterns", status_code=status.HTTP_201_CREATED)
async def add_phrase_pattern(pattern: PhrasePattern):
    """Add a new phrase pattern."""
    logger.info(
        "Adding phrase pattern",
        name=pattern.name,
        pattern=pattern.pattern
    )

    data = _load_terms()

    # Check if pattern already exists
    if pattern.name in data["phrase_patterns"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Pattern already exists: {pattern.name}"
        )

    # Add the pattern
    data["phrase_patterns"][pattern.name] = {
        "pattern": pattern.pattern,
        "replacement": pattern.replacement,
        "flags": ["IGNORECASE"],
        "description": pattern.description
    }

    _save_terms(data)

    return {
        "message": "Phrase pattern added successfully",
        "pattern": pattern.dict()
    }


@router.delete("/patterns/{pattern_name}")
async def delete_phrase_pattern(pattern_name: str):
    """Delete a phrase pattern."""
    logger.info("Deleting phrase pattern", pattern_name=pattern_name)

    data = _load_terms()

    # Delete the pattern
    if pattern_name in data["phrase_patterns"]:
        del data["phrase_patterns"][pattern_name]
        _save_terms(data)
        return {
            "message": "Phrase pattern deleted successfully",
            "pattern_name": pattern_name
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pattern not found: {pattern_name}"
        )


@router.get("/stats")
async def get_statistics():
    """Get statistics about veterinary terms."""
    logger.debug("Fetching veterinary terms statistics")

    data = _load_terms()

    # Count word corrections by category
    word_counts = {}
    total_words = 0
    for category, corrections in data["word_corrections"].items():
        if not category.startswith("_"):
            count = len(corrections)
            word_counts[category] = count
            total_words += count

    # Count phrase patterns
    pattern_count = len([k for k in data["phrase_patterns"].keys() if not k.startswith("_")])

    # Count species normalizations
    species_count = len([k for k in data["species_normalization"].keys() if not k.startswith("_")])

    return {
        "total_word_corrections": total_words,
        "word_corrections_by_category": word_counts,
        "total_phrase_patterns": pattern_count,
        "total_species_normalizations": species_count,
        "categories": list(word_counts.keys())
    }

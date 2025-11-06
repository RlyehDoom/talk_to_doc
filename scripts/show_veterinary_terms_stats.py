#!/usr/bin/env python3
"""Show statistics about veterinary_terms.json."""

import json
import sys
from pathlib import Path
from collections import defaultdict


def main():
    """Main function to show statistics."""
    # Find JSON file
    script_dir = Path(__file__).parent
    json_file = script_dir.parent / 'src' / 'infrastructure' / 'transcription' / 'veterinary_terms.json'

    if not json_file.exists():
        print(f"❌ Error: JSON file not found at {json_file}", file=sys.stderr)
        sys.exit(1)

    # Load JSON
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"❌ Error: Invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)

    print("=" * 70)
    print("VETERINARY TERMS STATISTICS")
    print("=" * 70)
    print()

    # Word corrections by category
    print("Word Corrections by Category:")
    print("-" * 70)

    word_corrections = data.get('word_corrections', {})
    total_words = 0

    for category, terms in sorted(word_corrections.items()):
        if category.startswith('_'):  # Skip comments
            continue
        if isinstance(terms, dict):
            count = len(terms)
            total_words += count
            print(f"  {category:25s}: {count:4d} terms")

    print("-" * 70)
    print(f"  {'TOTAL':25s}: {total_words:4d} terms")
    print()

    # Phrase patterns
    phrase_patterns = data.get('phrase_patterns', {})
    pattern_count = len([k for k in phrase_patterns.keys() if not k.startswith('_')])

    print("Phrase Patterns:")
    print("-" * 70)
    for pattern_name, pattern_data in sorted(phrase_patterns.items()):
        if pattern_name.startswith('_'):
            continue
        desc = pattern_data.get('description', 'No description')
        print(f"  {pattern_name:25s}: {desc}")

    print("-" * 70)
    print(f"  {'TOTAL':25s}: {pattern_count:4d} patterns")
    print()

    # Species normalization
    species_norm = data.get('species_normalization', {})
    print("Species Normalizations:")
    print("-" * 70)
    print(f"  Total species variants: {len(species_norm)}")

    # Group by target species
    by_target = defaultdict(list)
    for variant, target in species_norm.items():
        by_target[target].append(variant)

    for target, variants in sorted(by_target.items()):
        print(f"  {target:15s}: {', '.join(sorted(variants))}")

    print()
    print("=" * 70)
    print("Summary:")
    print("=" * 70)
    print(f"  Total word corrections: {total_words}")
    print(f"  Total phrase patterns: {pattern_count}")
    print(f"  Total species variants: {len(species_norm)}")
    print(f"  Total corrections: {total_words + pattern_count}")
    print()

    # Most common corrections (show a few examples)
    print("Sample Corrections:")
    print("-" * 70)

    # Flatten all corrections
    all_corrections = {}
    for category, terms in word_corrections.items():
        if not category.startswith('_') and isinstance(terms, dict):
            all_corrections.update(terms)

    # Show first 10
    for i, (incorrect, correct) in enumerate(sorted(all_corrections.items())[:10]):
        if incorrect != correct:  # Only show actual corrections
            print(f"  {incorrect:20s} -> {correct}")

    if len(all_corrections) > 10:
        print(f"  ... and {len(all_corrections) - 10} more")

    print()
    print("=" * 70)
    print(f"File: {json_file}")
    print("=" * 70)


if __name__ == '__main__':
    main()

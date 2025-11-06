#!/usr/bin/env python3
"""Script to easily add new terms to veterinary_terms.json."""

import argparse
import json
import sys
from pathlib import Path


def main():
    """Main function to add veterinary term."""
    parser = argparse.ArgumentParser(
        description='Add a new veterinary term correction to the JSON file'
    )
    parser.add_argument(
        '--incorrect',
        required=True,
        help='Incorrect term (as transcribed by Whisper)'
    )
    parser.add_argument(
        '--correct',
        required=True,
        help='Correct term (how it should be)'
    )
    parser.add_argument(
        '--category',
        required=True,
        choices=[
            'anatomical_terms',
            'medical_terms',
            'patient_terms',
            'sex_terms',
            'clinical_terms'
        ],
        help='Category to add the term to'
    )
    parser.add_argument(
        '--json-file',
        default=None,
        help='Path to veterinary_terms.json (default: auto-detect)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be added without modifying the file'
    )

    args = parser.parse_args()

    # Find JSON file
    if args.json_file:
        json_file = Path(args.json_file)
    else:
        # Try to find it relative to script location
        script_dir = Path(__file__).parent
        json_file = script_dir.parent / 'src' / 'infrastructure' / 'transcription' / 'veterinary_terms.json'

    if not json_file.exists():
        print(f"ERROR: JSON file not found at {json_file}", file=sys.stderr)
        sys.exit(1)

    # Load existing JSON
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"ERROR: Invalid JSON in file: {e}", file=sys.stderr)
        sys.exit(1)

    # Check if category exists
    if args.category not in data['word_corrections']:
        print(f"ERROR: Category '{args.category}' not found in JSON", file=sys.stderr)
        print(f"Available categories: {', '.join(data['word_corrections'].keys())}")
        sys.exit(1)

    # Check if term already exists
    category_terms = data['word_corrections'][args.category]
    if args.incorrect in category_terms:
        existing = category_terms[args.incorrect]
        if existing == args.correct:
            print(f"INFO: Term '{args.incorrect}' already maps to '{args.correct}'")
            sys.exit(0)
        else:
            print(f"WARNING: '{args.incorrect}' already maps to '{existing}'")
            response = input(f"Replace with '{args.correct}'? (y/N): ")
            if response.lower() != 'y':
                print("Aborted.")
                sys.exit(0)

    # Add the term
    category_terms[args.incorrect] = args.correct

    if args.dry_run:
        print("\nDRY RUN - No changes made\n")
        print(f"Would add to category '{args.category}':")
        print(f"  '{args.incorrect}' -> '{args.correct}'")
        print(f"\nTotal terms in category: {len(category_terms)}")
    else:
        # Save back to file with proper formatting
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print("\nSuccessfully added term!\n")
        print(f"Category: {args.category}")
        print(f"Incorrect: '{args.incorrect}'")
        print(f"Correct: '{args.correct}'")
        print(f"\nTotal terms in category: {len(category_terms)}")
        print(f"\nRemember to:")
        print("  1. Test the changes: python -m pytest tests/unit/test_transcription_postprocessor.py")
        print("  2. Restart the service to load new terms")
        print("  3. Commit the changes: git add veterinary_terms.json && git commit -m 'Add term: {}'".format(args.incorrect))


if __name__ == '__main__':
    main()

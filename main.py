#!/usr/bin/env python3
"""
Candidate Discovery CLI.

Usage:
    python main.py --job example_job.md --max-candidates 50
    python main.py --job example_job.md --include-not-open  # Include candidates not marked "Open to Work"
    python main.py --job example_job.md --mock  # Test mode without API calls
"""

import argparse
import os
import sys
from pathlib import Path

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.config import load_config
from src.pipeline import CandidateDiscoveryPipeline


def main():
    parser = argparse.ArgumentParser(
        description="Automated LinkedIn Candidate Discovery & Ranking"
    )
    parser.add_argument(
        "--job", "-j",
        required=True,
        help="Path to job description file (markdown or text)"
    )
    parser.add_argument(
        "--max-candidates", "-m",
        type=int,
        default=50,
        help="Maximum number of candidates to scrape (default: 50)"
    )
    parser.add_argument(
        "--include-not-open",
        action="store_true",
        help="Include candidates NOT marked as 'Open to Work' (default: only open to work)"
    )
    parser.add_argument(
        "--output-dir", "-o",
        default="output",
        help="Directory for output files (default: output)"
    )
    parser.add_argument(
        "--format", "-f",
        nargs="+",
        choices=["json", "csv", "markdown"],
        default=["json", "csv", "markdown"],
        help="Output formats (default: all)"
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use mock scraper for testing (no API calls)"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress progress output"
    )

    args = parser.parse_args()

    # Check job file exists
    job_path = Path(args.job)
    if not job_path.exists():
        print(f"Error: Job file not found: {args.job}")
        sys.exit(1)

    # Load configuration
    config = load_config()

    # Validate configuration
    if not args.mock:
        errors = config.validate()
        if errors:
            print("Configuration errors:")
            for error in errors:
                print(f"  - {error}")
            print("\nSet environment variables or use --mock for testing.")
            sys.exit(1)

    # Initialize AI client
    ai_client = None
    if config.ai.openai_api_key:
        try:
            from openai import OpenAI
            ai_client = OpenAI(api_key=config.ai.openai_api_key)
            if not args.quiet:
                print("Using OpenAI for AI-powered evaluation")
        except ImportError:
            if not args.quiet:
                print("Warning: openai package not installed. Using rule-based evaluation.")

    elif config.ai.anthropic_api_key:
        try:
            import anthropic
            ai_client = anthropic.Anthropic(api_key=config.ai.anthropic_api_key)
            if not args.quiet:
                print("Using Anthropic for AI-powered evaluation")
        except ImportError:
            if not args.quiet:
                print("Warning: anthropic package not installed. Using rule-based evaluation.")

    # Create pipeline
    pipeline = CandidateDiscoveryPipeline(
        config=config,
        ai_client=ai_client,
        mock_scraper=args.mock,
    )

    # Read job description
    job_description = job_path.read_text()

    # Determine open to work filter
    open_to_work_only = not args.include_not_open

    if not args.quiet:
        print(f"\n{'='*60}")
        print("CANDIDATE DISCOVERY PIPELINE")
        print(f"{'='*60}")
        print(f"Job file: {args.job}")
        print(f"Max candidates to scrape: {args.max_candidates}")
        print(f"Open to Work filter: {'Yes (only open to work)' if open_to_work_only else 'No (all candidates)'}")
        print(f"Output formats: {', '.join(args.format)}")
        print(f"Mode: {'Mock (testing)' if args.mock else 'Live'}")
        print(f"{'='*60}\n")

    # Run pipeline
    try:
        results = pipeline.run(
            job_description=job_description,
            max_candidates=args.max_candidates,
            open_to_work_only=open_to_work_only,
            save_output=True,
            output_dir=args.output_dir,
            output_formats=args.format,
            verbose=not args.quiet,
        )

        if not args.quiet:
            print(f"\n{'='*60}")
            print("PIPELINE COMPLETE")
            print(f"{'='*60}")
            print(f"Total evaluated: {results.total_evaluated}")
            print(f"SOLID candidates (80-100): {results.solid_count}")
            print(f"MID candidates (50-79): {results.mid_count}")
            print(f"HARD PASS candidates (0-49): {results.hard_pass_count}")
            print(f"\nAll {results.total_evaluated} candidates saved to output files.")

    except Exception as e:
        print(f"\nError running pipeline: {e}")
        if not args.quiet:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

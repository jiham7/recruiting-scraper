"""
Candidate Discovery Pipeline.

Orchestrates the full flow from job description to ranked candidates.
"""

from pathlib import Path
from typing import Optional

from .config import Config, load_config
from .models import (
    JobRequirements,
    LinkedInSearchQuery,
    CandidateProfile,
    CandidateEvaluation,
    RankingResults,
)
from .job_parser import JobParser
from .query_builder import QueryBuilder
from .linkedin_scraper import LinkedInScraper, MockLinkedInScraper
from .evaluator import CandidateEvaluator
from .ranker import CandidateRanker, OutputFormatter, save_results


class CandidateDiscoveryPipeline:
    """
    Full pipeline for candidate discovery and ranking.

    Flow:
    1. Parse job description -> JobRequirements
    2. Build search query -> LinkedInSearchQuery
    3. Scrape LinkedIn -> List[CandidateProfile]
    4. Evaluate candidates -> List[CandidateEvaluation]
    5. Rank and format -> RankingResults
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        ai_client=None,
        mock_scraper: bool = False,
    ):
        """
        Initialize the pipeline.

        Args:
            config: Configuration object. Loads from env if not provided.
            ai_client: AI client for parsing and evaluation.
            mock_scraper: Use mock scraper for testing.
        """
        self.config = config or load_config()
        self.ai_client = ai_client

        # Initialize components
        self.parser = JobParser(ai_client)
        self.query_builder = QueryBuilder(max_items=self.config.search.max_candidates)

        if mock_scraper:
            self.scraper = MockLinkedInScraper()
        else:
            self.scraper = LinkedInScraper(self.config.apify)

        self.evaluator = CandidateEvaluator(ai_client)
        self.ranker = CandidateRanker(top_n=10)
        self.formatter = OutputFormatter()

    def run(
        self,
        job_description: str,
        max_candidates: Optional[int] = None,
        open_to_work_only: bool = True,
        save_output: bool = True,
        output_dir: str = "output",
        output_formats: Optional[list[str]] = None,
        verbose: bool = True,
    ) -> RankingResults:
        """
        Run the full pipeline.

        Args:
            job_description: The job description text.
            max_candidates: Maximum candidates to scrape.
            open_to_work_only: If True, only evaluate candidates marked as "Open to Work".
            save_output: Whether to save results to files.
            output_dir: Directory for output files.
            output_formats: Output formats (json, csv, markdown).
            verbose: Print progress messages.

        Returns:
            RankingResults with ALL ranked candidates (not just top N).
        """
        # Step 1: Parse job description
        if verbose:
            print("Step 1/5: Parsing job description...")
        requirements = self.parser.parse(job_description)
        if verbose:
            print(f"  Title: {requirements.title}")
            print(f"  Required skills: {', '.join(requirements.required_skills[:5])}")
            print(f"  Seniority: {', '.join(requirements.seniority_levels)}")

        # Step 2: Build search query
        if verbose:
            print("\nStep 2/5: Building search query...")
        if max_candidates:
            self.query_builder.max_items = max_candidates
        query = self.query_builder.build(requirements)
        if verbose:
            print(f"  Search query: {query.search_query}")
            print(f"  Job titles: {query.current_job_titles[:3]}...")

        # Step 3: Scrape LinkedIn
        if verbose:
            print("\nStep 3/5: Searching LinkedIn...")
        search_results = self.scraper.search(query)
        candidates = search_results.candidates
        if verbose:
            print(f"  Found {len(candidates)} candidates")

        # Step 3b: Filter by "Open to Work" status if requested
        if open_to_work_only:
            original_count = len(candidates)
            candidates = [c for c in candidates if c.is_open_to_work]
            if verbose:
                print(f"  Filtered to {len(candidates)} candidates marked 'Open to Work' (excluded {original_count - len(candidates)})")

        if not candidates:
            if verbose:
                print("  No candidates to evaluate after filtering.")
            return RankingResults(
                job_requirements=requirements,
                ranked_candidates=[],
                total_evaluated=0,
            )

        # Step 4: Evaluate candidates
        if verbose:
            print("\nStep 4/5: Evaluating candidates...")
        evaluations = []
        for i, candidate in enumerate(candidates, 1):
            if verbose:
                print(f"  Evaluating {i}/{len(candidates)}: {candidate.full_name}...")
            evaluation = self.evaluator.evaluate(candidate, requirements)
            evaluations.append(evaluation)

        # Step 5: Rank and format
        if verbose:
            print("\nStep 5/5: Ranking candidates...")
        results = self.ranker.rank(evaluations, requirements)

        # Save output - save ALL candidates, not just top N
        if save_output:
            formats = output_formats or ["json", "csv", "markdown"]
            # Pass None for top_n to save all candidates
            saved = save_results(results, output_dir, top_n=None, formats=formats)
            if verbose:
                print(f"\nSaved results to:")
                for fmt, path in saved.items():
                    print(f"  {fmt}: {path}")

        # Print summary to console (show top 10 for readability)
        if verbose:
            print("\n" + self.formatter.to_console(results, top_n=10))

        return results

    def run_from_file(
        self,
        job_file: str,
        **kwargs,
    ) -> RankingResults:
        """
        Run pipeline with job description from a file.

        Args:
            job_file: Path to job description file.
            **kwargs: Additional arguments passed to run().

        Returns:
            RankingResults.
        """
        job_path = Path(job_file)
        if not job_path.exists():
            raise FileNotFoundError(f"Job description file not found: {job_file}")

        job_description = job_path.read_text()
        return self.run(job_description, **kwargs)


def run_pipeline(
    job_description: str,
    api_keys: Optional[dict] = None,
    max_candidates: int = 50,
    top_n: int = 10,
    mock: bool = False,
    verbose: bool = True,
) -> RankingResults:
    """
    Convenience function to run the full pipeline.

    Args:
        job_description: The job description text.
        api_keys: Dictionary with 'apify', 'openai', or 'anthropic' keys.
        max_candidates: Maximum candidates to retrieve.
        top_n: Number of top candidates to return.
        mock: Use mock scraper for testing.
        verbose: Print progress.

    Returns:
        RankingResults.

    Example:
        results = run_pipeline(
            job_description="We need a senior frontend engineer...",
            api_keys={
                "apify": "your-apify-token",
                "openai": "your-openai-key",
            },
            max_candidates=50,
            top_n=10,
        )
    """
    import os

    # Set API keys if provided
    if api_keys:
        if "apify" in api_keys:
            os.environ["APIFY_API_TOKEN"] = api_keys["apify"]
        if "openai" in api_keys:
            os.environ["OPENAI_API_KEY"] = api_keys["openai"]
        if "anthropic" in api_keys:
            os.environ["ANTHROPIC_API_KEY"] = api_keys["anthropic"]

    # Initialize AI client
    ai_client = None
    config = load_config()

    if config.ai.openai_api_key:
        try:
            from openai import OpenAI
            ai_client = OpenAI(api_key=config.ai.openai_api_key)
        except ImportError:
            print("Warning: openai package not installed. Using rule-based evaluation.")

    elif config.ai.anthropic_api_key:
        try:
            import anthropic
            ai_client = anthropic.Anthropic(api_key=config.ai.anthropic_api_key)
        except ImportError:
            print("Warning: anthropic package not installed. Using rule-based evaluation.")

    # Create and run pipeline
    pipeline = CandidateDiscoveryPipeline(
        config=config,
        ai_client=ai_client,
        mock_scraper=mock,
    )

    return pipeline.run(
        job_description=job_description,
        max_candidates=max_candidates,
        top_n=top_n,
        verbose=verbose,
    )

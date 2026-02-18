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

        # Load top schools list from query builder
        self.top_schools = QueryBuilder.TOP_50_US_UNIVERSITIES

    def _filter_top_schools(self, candidates: list) -> list:
        """
        Filter candidates to only those from top 50 US universities.

        Checks each candidate's education history against the TOP_50_US_UNIVERSITIES list.
        """
        filtered = []
        for candidate in candidates:
            if self._has_top_school(candidate):
                filtered.append(candidate)
        return filtered

    def _filter_by_company_experience(self, candidates: list, company_filter: str, verbose: bool = False) -> list:
        """
        Strictly filter candidates to only those with actual work experience
        at companies in the specified domain.

        LinkedIn's pastCompanies search filter is fuzzy, so this post-scrape
        check enforces the requirement by examining each candidate's experience history.
        """
        # Get the full company list for the domain (not limited to 10)
        if company_filter in ("crypto", "cryptocurrency"):
            target_companies = QueryBuilder.DOMAIN_COMPANIES["cryptocurrency"]
        elif company_filter == "trading":
            target_companies = QueryBuilder.DOMAIN_COMPANIES["trading"]
        elif company_filter == "fintech":
            target_companies = QueryBuilder.DOMAIN_COMPANIES["fintech"]
        elif company_filter == "big_tech":
            target_companies = QueryBuilder.DOMAIN_COMPANIES["big_tech"]
        elif company_filter == "all":
            target_companies = []
            for domain_companies in QueryBuilder.DOMAIN_COMPANIES.values():
                target_companies.extend(domain_companies)
        else:
            return candidates  # No strict filter for "auto" mode

        # Normalize company names for matching
        target_lower = [c.lower() for c in target_companies]

        filtered = []
        for candidate in candidates:
            matched_company = self._find_matching_company(candidate, target_lower)
            if matched_company:
                # Store the matched company on the candidate for output
                candidate._matched_company = matched_company
                filtered.append(candidate)
                if verbose:
                    print(f"    PASS: {candidate.full_name} — matched '{matched_company}' in experience")
            else:
                if verbose:
                    all_companies = [exp.company for exp in (candidate.experiences or [])]
                    print(f"    REJECT: {candidate.full_name} — no match. Companies: {all_companies}")
        return filtered

    # Known false positives: company names that start with a crypto company name
    # but are unrelated businesses. Add entries here as you discover them.
    COMPANY_FALSE_POSITIVES = {
        # "Circle" false positives
        "circle media", "circle k", "circleci", "circle ci", "circle cardiovascular",
        "circle medical", "circle logistics", "circle graphics",
        # "Alchemy" false positives
        "alchemy (a p&g", "alchemy p&g", "alchemy pay", "alchemy leads",
        "alchemy systems", "alchemy global",
        # "Gemini" false positives
        "gemini solutions", "gemini consulting", "gemini energy", "gemini health",
        # "Phantom" false positives
        "phantom auto", "phantom fireworks", "phantom design",
        # "Jupiter" false positives
        "jupiter medical", "jupiter intelligence", "jupiter systems",
    }

    def _find_matching_company(self, candidate, target_companies_lower: list[str]) -> Optional[str]:
        """
        Find which target company a candidate has experience at.

        Returns the matched company name or None.
        Uses strict matching with false-positive rejection.
        """
        if not candidate.experiences:
            return None

        for exp in candidate.experiences:
            company_name = (exp.company or "").strip()
            company_lower = company_name.lower()

            # Skip known false positives first
            if any(company_lower.startswith(fp) for fp in self.COMPANY_FALSE_POSITIVES):
                continue

            for target in target_companies_lower:
                # Exact match
                if company_lower == target:
                    return company_name

                # Target is a prefix: "Coinbase" matches "Coinbase Developer Platform"
                # Must be followed by space or comma (word boundary)
                if company_lower.startswith(target + " ") or company_lower.startswith(target + ","):
                    return company_name

                # Multi-word targets (e.g. "solana labs", "jump crypto"): also check
                # if company starts with target
                if " " in target and company_lower.startswith(target):
                    return company_name

        return None

    def _filter_by_grad_year(self, candidates: list, min_year: Optional[int], max_year: Optional[int], verbose: bool = False) -> list:
        """
        Filter candidates by college graduation year.

        Uses the end_year of education entries (typically undergrad) to estimate
        when the candidate graduated. This serves as a proxy for experience level.

        Args:
            candidates: List of candidates.
            min_year: Minimum graduation year (inclusive). e.g., 2015 = graduated 2015 or later.
            max_year: Maximum graduation year (inclusive). e.g., 2022 = graduated 2022 or earlier.
        """
        filtered = []
        for candidate in candidates:
            grad_year = self._get_grad_year(candidate)
            if grad_year is None:
                # If we can't determine grad year, include them (don't penalize missing data)
                if verbose:
                    print(f"    KEEP (no grad year): {candidate.full_name}")
                filtered.append(candidate)
                continue

            passes = True
            if min_year and grad_year < min_year:
                passes = False
            if max_year and grad_year > max_year:
                passes = False

            if passes:
                if verbose:
                    print(f"    PASS: {candidate.full_name} (grad year: {grad_year})")
                filtered.append(candidate)
            else:
                if verbose:
                    print(f"    REJECT: {candidate.full_name} (grad year: {grad_year})")
        return filtered

    def _get_grad_year(self, candidate) -> Optional[int]:
        """
        Get the most likely undergraduate graduation year.

        Looks for bachelor's degrees first, then falls back to the earliest
        end_year from any education entry.
        """
        if not candidate.education:
            return None

        # First try to find a bachelor's/undergrad degree
        for edu in candidate.education:
            if edu.end_year and edu.degree:
                degree_lower = edu.degree.lower()
                if any(term in degree_lower for term in ["bachelor", "bs", "ba", "b.s.", "b.a.", "bsc", "beng"]):
                    return edu.end_year

        # Fallback: use the earliest end_year (likely undergrad)
        end_years = [edu.end_year for edu in candidate.education if edu.end_year]
        if end_years:
            return min(end_years)

        return None

    def _has_top_school(self, candidate) -> bool:
        """Check if candidate attended a top 50 US university."""
        if not candidate.education:
            return False

        for edu in candidate.education:
            school_name = edu.school.lower() if edu.school else ""
            # Check if any top school name matches
            for top_school in self.top_schools:
                if top_school.lower() in school_name:
                    return True
        return False

    def run(
        self,
        job_description: str,
        max_candidates: Optional[int] = None,
        open_to_work_only: bool = False,
        location_preset: Optional[str] = "auto",
        experience_filter: Optional[str] = "any",
        company_filter: Optional[str] = "auto",
        top_schools_only: bool = False,
        top_cs_schools: bool = False,
        no_pipe_headlines: bool = True,
        min_grad_year: Optional[int] = None,
        max_grad_year: Optional[int] = None,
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
            open_to_work_only: If True, only evaluate candidates marked as "Open to Work" (default: False, include all).
            location_preset: Location filter preset ("auto", "usa", "usa_tech_hubs", "sf_nyc_chicago", etc.).
            experience_filter: Years of experience filter ("any", "0-2", "3-5", "6-10", "10+", "3-10").
            company_filter: Company filter type ("auto", "crypto", "fintech", "trading", "big_tech", "all").
            top_schools_only: If True, only include candidates from top 50 US universities.
            top_cs_schools: If True, apply LinkedIn search filter for top CS programs (21 schools).
            no_pipe_headlines: If True, exclude candidates with '|' in their headline (default: True).
            min_grad_year: Minimum college graduation year (e.g., 2015). Filters out candidates who graduated before this year.
            max_grad_year: Maximum college graduation year (e.g., 2022). Filters out candidates who graduated after this year.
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
        query = self.query_builder.build(
            requirements,
            location_preset=location_preset,
            experience_filter=experience_filter,
            company_filter=company_filter,
            use_school_filter=top_cs_schools,
        )
        if verbose:
            print(f"  Search query: {query.search_query}")
            print(f"  Job titles: {query.current_job_titles[:3]}...")
            if query.locations:
                print(f"  Locations: {query.locations}")
            if query.schools:
                print(f"  Schools filter: {len(query.schools)} top CS programs")
            if query.years_of_experience_ids:
                print(f"  Experience IDs: {query.years_of_experience_ids}")

        # Step 3: Scrape LinkedIn
        if verbose:
            print("\nStep 3/5: Searching LinkedIn...")
        search_results = self.scraper.search(query)
        candidates = search_results.candidates
        if verbose:
            print(f"  Found {len(candidates)} candidates")

        # Step 3b: Apply post-scrape filters

        # Filter by "Open to Work" status if requested
        if open_to_work_only:
            original_count = len(candidates)
            candidates = [c for c in candidates if c.is_open_to_work]
            if verbose:
                print(f"  Filtered to {len(candidates)} candidates marked 'Open to Work' (excluded {original_count - len(candidates)})")

        # Filter out candidates with '|' in headline (keyword stuffing indicator)
        if no_pipe_headlines:
            original_count = len(candidates)
            candidates = [c for c in candidates if '|' not in (c.headline or '')]
            if verbose:
                print(f"  Filtered to {len(candidates)} candidates without '|' in headline (excluded {original_count - len(candidates)})")

        # Strict company experience verification
        # LinkedIn's pastCompanies filter is fuzzy, so we verify against actual experience
        if company_filter and company_filter not in ("auto", "all"):
            original_count = len(candidates)
            candidates = self._filter_by_company_experience(candidates, company_filter, verbose=verbose)
            if verbose:
                print(f"  Verified {len(candidates)} candidates with actual {company_filter} company experience (excluded {original_count - len(candidates)})")

        # Filter by graduation year (proxy for experience level / age)
        if min_grad_year or max_grad_year:
            original_count = len(candidates)
            candidates = self._filter_by_grad_year(candidates, min_grad_year, max_grad_year, verbose=verbose)
            if verbose:
                year_range = f"{min_grad_year or '...'}-{max_grad_year or '...'}"
                print(f"  Filtered to {len(candidates)} candidates with grad year in {year_range} (excluded {original_count - len(candidates)})")

        # Filter by top 50 US universities
        if top_schools_only:
            original_count = len(candidates)
            candidates = self._filter_top_schools(candidates)
            if verbose:
                print(f"  Filtered to {len(candidates)} candidates from top 50 US universities (excluded {original_count - len(candidates)})")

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

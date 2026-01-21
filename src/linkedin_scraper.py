"""
LinkedIn Scraper Client.

Handles communication with Apify's LinkedIn People Scraper actor.
"""

import re
from datetime import datetime
from typing import Optional

try:
    from apify_client import ApifyClient
    APIFY_AVAILABLE = True
except ImportError:
    APIFY_AVAILABLE = False
    ApifyClient = None

from .config import ApifyConfig
from .models import (
    LinkedInSearchQuery,
    CandidateProfile,
    CandidateExperience,
    CandidateEducation,
    SearchResults,
)


class LinkedInScraper:
    """Client for Apify LinkedIn People Scraper."""

    def __init__(self, config: Optional[ApifyConfig] = None):
        """
        Initialize the scraper client.

        Args:
            config: Apify configuration. Uses default if not provided.
        """
        if not APIFY_AVAILABLE:
            raise ImportError(
                "apify-client package is required. "
                "Install with: pip install apify-client"
            )

        self.config = config or ApifyConfig()
        if not self.config.api_token:
            raise ValueError(
                "Apify API token is required. "
                "Set APIFY_API_TOKEN environment variable or pass in config."
            )
        self.client = ApifyClient(self.config.api_token)

    def search(
        self,
        query: LinkedInSearchQuery,
        wait_for_completion: bool = True,
        poll_interval: int = 5,
    ) -> SearchResults:
        """
        Execute a LinkedIn search.

        Args:
            query: The search query to execute.
            wait_for_completion: Whether to wait for the actor to finish.
            poll_interval: Seconds between status checks.

        Returns:
            SearchResults containing found candidates.
        """
        # Prepare actor input
        run_input = query.to_apify_input()
        run_input["profileScraperMode"] = self.config.profile_scraper_mode

        # Start the actor run
        print(f"Starting LinkedIn search with query: {query.search_query}")
        print(f"Filters: titles={query.current_job_titles}, locations={query.locations}")

        run = self.client.actor(self.config.actor_id).call(
            run_input=run_input,
            wait_secs=300 if wait_for_completion else 0,
        )

        # Fetch results from the dataset
        candidates = []
        dataset = self.client.dataset(run["defaultDatasetId"])

        for item in dataset.iterate_items():
            try:
                candidate = self._parse_profile(item)
                candidates.append(candidate)
            except Exception as e:
                print(f"Error parsing profile: {e}")
                continue

        print(f"Found {len(candidates)} candidates")

        return SearchResults(
            query=query,
            candidates=candidates,
            total_found=len(candidates),
            search_timestamp=datetime.now(),
        )

    def _parse_profile(self, data: dict) -> CandidateProfile:
        """Parse raw Apify data into a CandidateProfile."""
        # Extract experiences
        experiences = []
        for exp in data.get("experience", []) or []:
            experiences.append(CandidateExperience(
                company=exp.get("companyName", "Unknown"),
                title=exp.get("title", "Unknown"),
                start_date=exp.get("startDate"),
                end_date=exp.get("endDate"),
                duration_months=self._parse_duration(exp.get("duration")),
                description=exp.get("description"),
                location=exp.get("location"),
            ))

        # Extract education
        education = []
        for edu in data.get("education", []) or []:
            education.append(CandidateEducation(
                school=edu.get("schoolName", "Unknown"),
                degree=edu.get("degree"),
                field_of_study=edu.get("fieldOfStudy"),
                start_year=self._parse_year(edu.get("startDate")),
                end_year=self._parse_year(edu.get("endDate")),
            ))

        # Extract skills
        skills = []
        for skill in data.get("skills", []) or []:
            if isinstance(skill, dict):
                skills.append(skill.get("name", ""))
            elif isinstance(skill, str):
                skills.append(skill)

        # Get current position
        current_company = None
        current_title = None
        if experiences:
            # First experience is usually current
            current = experiences[0]
            end_date = current.end_date
            # Handle end_date being None, string, or dict
            is_current = (
                end_date is None
                or (isinstance(end_date, str) and end_date.lower() == "present")
                or (isinstance(end_date, dict))  # Sometimes returned as dict for "Present"
            )
            if is_current:
                current_company = current.company
                current_title = current.title

        # Parse location (can be string or object)
        location = data.get("location")
        if isinstance(location, dict):
            location = location.get("linkedinText") or location.get("parsed", {}).get("text")

        # Parse name (try multiple fields)
        full_name = (
            data.get("fullName")
            or data.get("name")
            or data.get("firstName", "") + " " + data.get("lastName", "")
        ).strip() or "Unknown"

        return CandidateProfile(
            linkedin_url=data.get("linkedinUrl", data.get("url", "")),
            full_name=full_name,
            headline=data.get("headline"),
            location=location,
            summary=data.get("summary", data.get("about")),
            experiences=experiences,
            education=education,
            skills=skills,
            current_company=current_company,
            current_title=current_title,
            connections_count=data.get("connectionsCount"),
            profile_picture_url=data.get("profilePicture"),
            is_open_to_work=data.get("openToWork", False),
            raw_data=data,
        )

    def _parse_duration(self, duration_str: Optional[str]) -> Optional[int]:
        """Parse duration string to months."""
        if not duration_str:
            return None

        try:
            # Handle formats like "2 years 3 months", "1 year", "6 months"
            months = 0
            duration_lower = duration_str.lower()

            # Extract years
            if "year" in duration_lower:
                year_match = re.search(r"(\d+)\s*year", duration_lower)
                if year_match:
                    months += int(year_match.group(1)) * 12

            # Extract months
            if "month" in duration_lower:
                month_match = re.search(r"(\d+)\s*month", duration_lower)
                if month_match:
                    months += int(month_match.group(1))

            return months if months > 0 else None
        except Exception:
            return None

    def _parse_year(self, date_str: Optional[str]) -> Optional[int]:
        """Extract year from date string."""
        if not date_str:
            return None

        try:
            year_match = re.search(r"(\d{4})", date_str)
            if year_match:
                return int(year_match.group(1))
            return None
        except Exception:
            return None

    def get_run_status(self, run_id: str) -> dict:
        """Get the status of an actor run."""
        return self.client.run(run_id).get()


class MockLinkedInScraper:
    """
    Mock scraper for testing without API calls.

    Returns sample candidate data for development and testing.
    """

    def search(
        self,
        query: LinkedInSearchQuery,
        wait_for_completion: bool = True,
        poll_interval: int = 5,
    ) -> SearchResults:
        """Return mock search results."""
        # Generate sample candidates
        candidates = self._generate_mock_candidates(query.max_items)

        return SearchResults(
            query=query,
            candidates=candidates,
            total_found=len(candidates),
            search_timestamp=datetime.now(),
        )

    def _generate_mock_candidates(self, count: int) -> list[CandidateProfile]:
        """Generate mock candidate profiles."""
        sample_companies = [
            ("Coinbase", "Senior Frontend Engineer"),
            ("Stripe", "Staff Engineer"),
            ("Google", "Software Engineer III"),
            ("Meta", "Senior Software Engineer"),
            ("Alchemy", "Frontend Engineer"),
            ("Jump Crypto", "Senior Developer"),
            ("Unknown Startup", "CTO"),  # Synthetic profile example
        ]

        candidates = []
        for i in range(min(count, len(sample_companies))):
            company, title = sample_companies[i]
            candidates.append(CandidateProfile(
                linkedin_url=f"https://linkedin.com/in/candidate-{i}",
                full_name=f"Test Candidate {i + 1}",
                headline=f"{title} at {company}",
                location="San Francisco, CA",
                summary=f"Experienced engineer with background in {company}.",
                experiences=[
                    CandidateExperience(
                        company=company,
                        title=title,
                        start_date="Jan 2020",
                        end_date="Present",
                        duration_months=48,
                        description="Built scalable systems...",
                    )
                ],
                education=[
                    CandidateEducation(
                        school="Stanford University",
                        degree="BS",
                        field_of_study="Computer Science",
                        end_year=2018,
                    )
                ],
                skills=["React", "TypeScript", "WebSocket", "D3.js"],
                current_company=company,
                current_title=title,
                raw_data={},
            ))

        return candidates


def create_scraper(config: Optional[ApifyConfig] = None, mock: bool = False):
    """
    Factory function to create a scraper instance.

    Args:
        config: Apify configuration.
        mock: If True, return a mock scraper for testing.

    Returns:
        LinkedInScraper or MockLinkedInScraper instance.
    """
    if mock:
        return MockLinkedInScraper()
    return LinkedInScraper(config)

"""
LinkedIn Search Query Builder.

Converts parsed job requirements into optimized LinkedIn search queries.
"""

from typing import Optional

from .config import (
    SENIORITY_LEVELS,
    YEARS_OF_EXPERIENCE,
    INDUSTRY_CODES,
    FUNCTION_CODES,
)
from .models import JobRequirements, LinkedInSearchQuery


class QueryBuilder:
    """Builds LinkedIn search queries from job requirements."""

    # Apify API limits
    MAX_ITEMS_PER_FIELD = 10

    # Mapping of skills to job title keywords for search
    SKILL_TO_TITLE_MAP = {
        "react": ["React Developer", "Frontend Engineer", "React Engineer"],
        "typescript": ["TypeScript Developer", "Frontend Engineer"],
        "javascript": ["JavaScript Developer", "Frontend Engineer", "Full Stack Developer"],
        "python": ["Python Developer", "Backend Engineer", "Software Engineer"],
        "node": ["Node.js Developer", "Backend Engineer", "Full Stack Developer"],
        "solana": ["Solana Developer", "Blockchain Engineer", "Web3 Developer"],
        "ethereum": ["Ethereum Developer", "Smart Contract Developer", "Blockchain Engineer"],
        "web3": ["Web3 Developer", "Blockchain Engineer", "DeFi Developer"],
        "defi": ["DeFi Developer", "DeFi Engineer", "Protocol Engineer"],
        "websocket": ["Real-time Engineer", "Backend Engineer"],
        "d3": ["Data Visualization Engineer", "Frontend Engineer"],
        "kubernetes": ["DevOps Engineer", "Platform Engineer", "SRE"],
        "aws": ["Cloud Engineer", "DevOps Engineer", "Solutions Architect"],
    }

    # Companies known for strong engineering in relevant domains
    DOMAIN_COMPANIES = {
        "cryptocurrency": [
            "Coinbase", "Binance", "Kraken", "FTX", "Gemini",
            "Alchemy", "Infura", "Consensys", "Fireblocks",
            "Solana Labs", "Jump Crypto", "Paradigm",
        ],
        "trading": [
            "Jane Street", "Two Sigma", "Citadel", "Jump Trading",
            "Virtu Financial", "Hudson River Trading", "Tower Research",
        ],
        "fintech": [
            "Stripe", "Square", "Plaid", "Robinhood", "Chime",
            "Affirm", "Brex", "Ramp",
        ],
        "big_tech": [
            "Google", "Meta", "Amazon", "Apple", "Microsoft",
            "Netflix", "Uber", "Airbnb", "Dropbox",
        ],
    }

    def __init__(self, max_items: int = 50):
        """
        Initialize the query builder.

        Args:
            max_items: Maximum number of candidates to retrieve.
        """
        self.max_items = max_items

    def build(self, requirements: JobRequirements) -> LinkedInSearchQuery:
        """
        Build a LinkedIn search query from job requirements.

        Args:
            requirements: Parsed job requirements.

        Returns:
            LinkedInSearchQuery ready for Apify.
        """
        query = LinkedInSearchQuery(max_items=self.max_items)

        # Build free-text search query (simplified for better results)
        query.search_query = self._build_search_query(requirements)

        # Set job titles based on role and skills (limit to API max)
        # Using currentJobTitles can be restrictive, so keep it focused
        query.current_job_titles = self._build_job_titles(requirements)[:self.MAX_ITEMS_PER_FIELD]

        # Set locations if specified (limit to API max)
        if requirements.locations:
            query.locations = requirements.locations[:self.MAX_ITEMS_PER_FIELD]

        # Note: Additional filters (seniority, industry, function) can make results
        # too restrictive when combined. We rely primarily on search query + job titles.
        # Uncomment these if you need more targeted results:

        # query.seniority_level_ids = self._map_seniority_levels(requirements.seniority_levels)
        # query.years_of_experience_ids = self._map_years_of_experience(
        #     requirements.years_experience_min,
        #     requirements.years_experience_max
        # )
        # industry_ids = self._map_industries(requirements.industries)
        # query.industry_ids = industry_ids[:self.MAX_ITEMS_PER_FIELD] if industry_ids else None
        # query.function_ids = self._determine_functions(requirements)

        return query

    def _build_search_query(self, requirements: JobRequirements) -> str:
        """Build the free-text search query string."""
        # Combine key skills for search
        key_terms = []

        # Add top required skills
        for skill in requirements.required_skills[:5]:
            key_terms.append(skill)

        # Add differentiators
        for diff in requirements.differentiators[:3]:
            # Extract key terms from differentiator descriptions
            if "trading" in diff.lower():
                key_terms.append("trading")
            if "real-time" in diff.lower() or "realtime" in diff.lower():
                key_terms.append("real-time")
            if "dashboard" in diff.lower():
                key_terms.append("dashboard")

        # Remove duplicates while preserving order
        seen = set()
        unique_terms = []
        for term in key_terms:
            if term.lower() not in seen:
                seen.add(term.lower())
                unique_terms.append(term)

        return " ".join(unique_terms) if unique_terms else None

    def _build_job_titles(self, requirements: JobRequirements) -> list[str]:
        """Generate relevant job titles to search for."""
        titles = set()

        # Start with the job title itself
        if requirements.title:
            titles.add(requirements.title)

        # Add variations based on seniority
        base_titles = ["Engineer", "Developer"]
        prefixes = []

        if "senior" in requirements.seniority_levels:
            prefixes.extend(["Senior", "Staff", "Lead"])
        if "manager" in requirements.seniority_levels:
            prefixes.extend(["Engineering Manager", "Tech Lead"])
        if "director" in requirements.seniority_levels:
            prefixes.extend(["Director", "Head of"])

        # Add skill-based titles
        for skill in requirements.required_skills:
            skill_lower = skill.lower()
            if skill_lower in self.SKILL_TO_TITLE_MAP:
                titles.update(self.SKILL_TO_TITLE_MAP[skill_lower])

        # Combine prefixes with base titles
        for prefix in prefixes:
            for base in base_titles:
                titles.add(f"{prefix} {base}")

        # Add domain-specific titles based on industries
        if "cryptocurrency" in requirements.industries or "defi" in [s.lower() for s in requirements.required_skills]:
            titles.update([
                "Blockchain Engineer",
                "Web3 Developer",
                "Protocol Engineer",
                "DeFi Developer",
                "Smart Contract Developer",
            ])

        return list(titles)[:15]  # Limit to avoid overly broad search

    def _map_seniority_levels(self, seniority_levels: list[str]) -> Optional[list[str]]:
        """Map seniority level names to LinkedIn IDs."""
        if not seniority_levels:
            return None

        ids = []
        for level in seniority_levels:
            level_lower = level.lower()
            if level_lower in SENIORITY_LEVELS:
                ids.append(SENIORITY_LEVELS[level_lower])

        return ids if ids else None

    def _map_years_of_experience(
        self,
        min_years: Optional[int],
        max_years: Optional[int]
    ) -> Optional[list[str]]:
        """Map years of experience to LinkedIn filter IDs."""
        if min_years is None:
            return None

        ids = []

        # Map to LinkedIn's experience ranges
        if min_years <= 2:
            ids.append(YEARS_OF_EXPERIENCE["1-2"])
        if min_years <= 5:
            ids.append(YEARS_OF_EXPERIENCE["3-5"])
        if min_years <= 10 or max_years is None or max_years >= 6:
            ids.append(YEARS_OF_EXPERIENCE["6-10"])
        if max_years is None or max_years > 10:
            ids.append(YEARS_OF_EXPERIENCE["more than 10"])

        return ids if ids else None

    def _map_industries(self, industries: list[str]) -> Optional[list[str]]:
        """Map industry names to LinkedIn IDs."""
        if not industries:
            return None

        ids = []
        for industry in industries:
            industry_lower = industry.lower()
            if industry_lower in INDUSTRY_CODES:
                ids.append(INDUSTRY_CODES[industry_lower])

        return ids if ids else None

    def _determine_functions(self, requirements: JobRequirements) -> Optional[list[str]]:
        """Determine relevant job functions based on requirements."""
        functions = set()

        # Check title for function hints
        title_lower = requirements.title.lower()

        if any(term in title_lower for term in ["engineer", "developer", "architect"]):
            functions.add(FUNCTION_CODES["engineering"])
        if "product" in title_lower:
            functions.add(FUNCTION_CODES["product management"])
        if "design" in title_lower:
            functions.add(FUNCTION_CODES["design"])
        if "data" in title_lower or "analyst" in title_lower:
            functions.add(FUNCTION_CODES["research"])

        # Default to engineering for technical roles
        if not functions:
            functions.add(FUNCTION_CODES["engineering"])

        return list(functions) if functions else None

    def _expand_companies(self, requirements: JobRequirements) -> list[str]:
        """Expand company preferences with known good companies."""
        companies = set(requirements.companies_preferred)

        # Add domain-relevant companies
        for industry in requirements.industries:
            industry_lower = industry.lower()
            if industry_lower in ["cryptocurrency", "defi", "blockchain"]:
                companies.update(self.DOMAIN_COMPANIES["cryptocurrency"][:5])
            if industry_lower in ["trading", "market making"]:
                companies.update(self.DOMAIN_COMPANIES["trading"][:5])
            if industry_lower in ["fintech", "financial services"]:
                companies.update(self.DOMAIN_COMPANIES["fintech"][:5])

        # Always include some big tech for strong engineering background
        companies.update(self.DOMAIN_COMPANIES["big_tech"][:3])

        return list(companies)


def build_search_query(
    requirements: JobRequirements,
    max_items: int = 50
) -> LinkedInSearchQuery:
    """
    Convenience function to build a search query.

    Args:
        requirements: Parsed job requirements.
        max_items: Maximum candidates to retrieve.

    Returns:
        LinkedInSearchQuery object.
    """
    builder = QueryBuilder(max_items=max_items)
    return builder.build(requirements)

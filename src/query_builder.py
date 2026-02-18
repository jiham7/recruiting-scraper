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
    # These map to Tech Evaluation doc Dimension 2: Employer Entity Verification (25% weight)
    # TOP SHELF (90-100): Unicorn ($1B+), 200+ employees, Tier-1 investors
    # Top 10 crypto companies used for search filter (sent to LinkedIn API, max 10)
    # Edit this list to change which companies the crypto filter targets
    TOP_10_CRYPTO_COMPANIES = [
        "Coinbase", "Binance", "Kraken", "Gemini", "Circle",
        "Alchemy", "Consensys", "Fireblocks", "Solana Labs", "Chainalysis",
    ]

    DOMAIN_COMPANIES = {
        "cryptocurrency": [
            # Tier 1 - Unicorns/Major Players
            "Coinbase", "Binance", "Kraken", "Gemini", "Blockchain.com",
            "Alchemy", "Infura", "Consensys", "Fireblocks", "Circle",
            "Solana Labs", "Jump Crypto", "Paradigm", "a16z crypto",
            "Chainalysis", "Anchorage", "Paxos", "BitGo", "Dapper Labs",
            # Tier 2 - Well-funded startups
            "Phantom", "Magic Eden", "Tensor", "Jupiter", "Marinade",
            "Drift Protocol", "Mango Markets", "Serum", "Raydium",
        ],
        "trading": [
            # Tier 1 - Elite quant firms
            "Jane Street", "Two Sigma", "Citadel", "Jump Trading",
            "Virtu Financial", "Hudson River Trading", "Tower Research",
            "DRW", "Susquehanna", "IMC Trading", "Optiver", "Flow Traders",
            "Akuna Capital", "Belvedere Trading", "Wolverine Trading",
        ],
        "fintech": [
            # Tier 1 - Unicorns
            "Stripe", "Square", "Block", "Plaid", "Robinhood", "Chime",
            "Affirm", "Brex", "Ramp", "Checkout.com", "Revolut",
            "Wise", "Nubank", "Klarna", "Adyen", "Marqeta",
        ],
        "big_tech": [
            # FAANG+ and major tech companies
            "Google", "Meta", "Amazon", "Apple", "Microsoft",
            "Netflix", "Uber", "Airbnb", "Dropbox", "Twitter",
            "Snap", "Pinterest", "LinkedIn", "Salesforce", "Adobe",
            "Figma", "Notion", "Slack", "Discord", "Datadog",
            "Snowflake", "Databricks", "Palantir", "SpaceX", "Tesla",
        ],
        "real_time_systems": [
            # Companies known for high-performance/real-time systems
            "Bloomberg", "Refinitiv", "FactSet", "Trading Technologies",
            "Twitch", "Discord", "Zoom", "Agora", "PubNub",
            "Ably", "Pusher", "Firebase", "Supabase",
        ],
    }

    # Top CS programs for education filter (Dimension 5: 5% weight)
    # Focus on programs known for strong systems/performance engineering
    TOP_CS_SCHOOLS = [
        # US Top Programs
        "Stanford University", "MIT", "Carnegie Mellon University",
        "UC Berkeley", "University of California, Berkeley",
        "California Institute of Technology", "Caltech",
        "University of Illinois", "UIUC",
        "University of Washington", "Georgia Tech",
        "Cornell University", "Princeton University",
        "University of Michigan", "UCLA", "Columbia University",
        # International
        "University of Waterloo", "University of Toronto",
        "ETH Zurich", "University of Cambridge", "University of Oxford",
        "National University of Singapore", "Tsinghua University",
    ]

    # Pre-defined location sets for common use cases
    LOCATION_PRESETS = {
        "usa": ["United States"],
        "usa_major_cities": [
            "San Francisco Bay Area", "New York City Metropolitan Area",
            "Seattle, Washington", "Los Angeles Metropolitan Area",
            "Austin, Texas", "Boston, Massachusetts",
            "Denver, Colorado", "Chicago, Illinois",
            "Miami, Florida", "Atlanta, Georgia",
        ],
        "usa_tech_hubs": [
            "San Francisco Bay Area", "New York City Metropolitan Area",
            "Seattle, Washington", "Austin, Texas", "Boston, Massachusetts",
        ],
        "sf_nyc_chicago": [
            "San Francisco Bay Area", "New York City Metropolitan Area",
            "Chicago, Illinois",
        ],
        "remote_friendly": [
            "United States", "Canada", "United Kingdom",
        ],
        "global": [],  # No location filter
    }

    # Top 50 US Universities for CS/Engineering (for filtering)
    TOP_50_US_UNIVERSITIES = [
        # Top 20
        "MIT", "Massachusetts Institute of Technology",
        "Stanford", "Stanford University",
        "Carnegie Mellon", "CMU",
        "UC Berkeley", "University of California, Berkeley", "Berkeley",
        "Caltech", "California Institute of Technology",
        "Harvard", "Harvard University",
        "Princeton", "Princeton University",
        "Cornell", "Cornell University",
        "Yale", "Yale University",
        "Columbia", "Columbia University",
        "University of Pennsylvania", "Penn", "UPenn",
        "Duke", "Duke University",
        "Northwestern", "Northwestern University",
        "University of Chicago", "UChicago",
        "Johns Hopkins", "Johns Hopkins University",
        "Rice", "Rice University",
        "Dartmouth", "Dartmouth College",
        "Brown", "Brown University",
        "Vanderbilt", "Vanderbilt University",
        "University of Notre Dame", "Notre Dame",
        # Top 21-35
        "UCLA", "University of California, Los Angeles",
        "University of Michigan", "UMich", "Michigan",
        "USC", "University of Southern California",
        "Georgia Tech", "Georgia Institute of Technology",
        "University of Illinois", "UIUC", "Illinois",
        "University of Texas", "UT Austin", "Texas",
        "University of Washington", "UW", "Washington",
        "University of Wisconsin", "Wisconsin", "UW Madison",
        "Purdue", "Purdue University",
        "University of Maryland", "Maryland", "UMD",
        "NYU", "New York University",
        "Boston University", "BU",
        "University of Virginia", "UVA", "Virginia",
        "University of North Carolina", "UNC", "Chapel Hill",
        "Ohio State", "Ohio State University", "OSU",
        # Top 36-50
        "Penn State", "Pennsylvania State University",
        "University of Florida", "UF", "Florida",
        "University of Minnesota", "Minnesota",
        "Arizona State", "ASU",
        "University of Colorado", "CU Boulder", "Colorado",
        "Virginia Tech",
        "University of Pittsburgh", "Pitt",
        "Northeastern", "Northeastern University",
        "University of Rochester", "Rochester",
        "Case Western", "Case Western Reserve",
        "Rensselaer", "RPI", "Rensselaer Polytechnic",
        "University of California San Diego", "UCSD",
        "University of California Davis", "UC Davis",
        "University of California Irvine", "UC Irvine", "UCI",
        "University of California Santa Barbara", "UCSB",
    ]

    def __init__(self, max_items: int = 50):
        """
        Initialize the query builder.

        Args:
            max_items: Maximum number of candidates to retrieve.
        """
        self.max_items = max_items

    # Experience filter presets mapping to LinkedIn IDs
    EXPERIENCE_PRESETS = {
        "any": [],  # No filter
        "0-2": ["1", "2"],  # Less than 1 year + 1-2 years
        "3-5": ["3"],  # 3-5 years
        "6-10": ["4"],  # 6-10 years
        "10+": ["5"],  # More than 10 years
        "3-10": ["3", "4"],  # 3-5 years + 6-10 years (your requested range)
    }

    def build(
        self,
        requirements: JobRequirements,
        use_company_filters: bool = True,
        use_seniority_filter: bool = True,
        use_school_filter: bool = False,  # Top CS schools filter (only when --top-cs-schools flag is set)
        location_preset: Optional[str] = None,  # "usa", "usa_tech_hubs", etc.
        custom_locations: Optional[list[str]] = None,  # Override with custom locations
        experience_filter: Optional[str] = None,  # "any", "0-2", "3-5", "6-10", "10+", "3-10"
        company_filter: Optional[str] = "auto",  # "auto", "crypto", "fintech", "trading", "big_tech", "all"
    ) -> LinkedInSearchQuery:
        """
        Build a LinkedIn search query from job requirements.

        This method builds an optimized query that targets high-quality candidates
        based on the Tech Evaluation Framework dimensions:
        - Dimension 2 (25%): Employer Entity Verification -> company filters
        - Dimension 3 (25%): Career Trajectory -> seniority filters
        - Dimension 5 (5%): Educational Foundation -> school filters

        Args:
            requirements: Parsed job requirements.
            use_company_filters: Enable past/current company filters for quality (default: True).
            use_seniority_filter: Enable seniority level filter (default: True).
            use_school_filter: Enable top CS schools filter for quality (default: True).
            location_preset: Use a predefined location set ("usa", "usa_tech_hubs",
                           "usa_major_cities", "remote_friendly", "global").
            custom_locations: Override with a custom list of locations.
            experience_filter: Years of experience filter ("any", "0-2", "3-5",
                             "6-10", "10+", "3-10").
            company_filter: Company filter type ("auto", "crypto", "fintech", "trading", "big_tech", "all").

        Returns:
            LinkedInSearchQuery ready for Apify.
        """
        query = LinkedInSearchQuery(max_items=self.max_items)

        # Build free-text search query with improved keyword targeting
        query.search_query = self._build_search_query(requirements)

        # Set job titles based on role and skills (limit to API max)
        query.current_job_titles = self._build_job_titles(requirements)[:self.MAX_ITEMS_PER_FIELD]

        # Set locations - priority: custom_locations > location_preset > auto-determined by location_type
        if custom_locations:
            query.locations = custom_locations[:self.MAX_ITEMS_PER_FIELD]
        elif location_preset and location_preset != "auto" and location_preset in self.LOCATION_PRESETS:
            preset_locations = self.LOCATION_PRESETS[location_preset]
            if preset_locations:  # Empty list means no filter (global)
                query.locations = preset_locations[:self.MAX_ITEMS_PER_FIELD]
        else:
            # Auto-determine locations based on location_type
            if requirements.location_type == "remote":
                # For remote roles, use locations from job description if specified
                if requirements.locations:
                    query.locations = requirements.locations[:self.MAX_ITEMS_PER_FIELD]
                else:
                    # Fallback to major tech hubs if no locations specified for remote
                    query.locations = [
                        "San Francisco Bay Area",
                        "New York City Metropolitan Area",
                        "Chicago, Illinois"
                    ]
            elif requirements.location_type in ["on-site", "hybrid"]:
                # For on-site or hybrid, use the specific location from job description
                if requirements.locations:
                    query.locations = requirements.locations[:self.MAX_ITEMS_PER_FIELD]
            elif requirements.locations:
                # Fallback: if location_type not specified but locations exist
                query.locations = requirements.locations[:self.MAX_ITEMS_PER_FIELD]

        # OPTIMIZATION 1: Company filters for high-quality employer backgrounds
        # Maps to Tech Evaluation Dimension 2: Employer Entity Verification (25% weight)
        if use_company_filters:
            target_companies = self._build_company_filters(requirements, company_filter)
            if target_companies:
                # Use pastCompanies to find candidates who worked at quality companies
                # This is more inclusive than currentCompanies (they may have moved)
                query.past_companies = target_companies[:self.MAX_ITEMS_PER_FIELD]

        # OPTIMIZATION 2: Seniority filter to match role requirements
        # Helps avoid Gate 2 failures (Experience/Title Mismatch)
        if use_seniority_filter and requirements.seniority_levels:
            seniority_ids = self._map_seniority_levels(requirements.seniority_levels)
            if seniority_ids:
                query.seniority_level_ids = seniority_ids

        # OPTIMIZATION 3: Years of experience filter
        # Priority: explicit experience_filter > job requirements
        if experience_filter and experience_filter in self.EXPERIENCE_PRESETS:
            exp_ids = self.EXPERIENCE_PRESETS[experience_filter]
            if exp_ids:  # Empty list means no filter
                query.years_of_experience_ids = exp_ids
        elif requirements.years_experience_min:
            # Fall back to job requirements if no explicit filter
            experience_ids = self._map_years_of_experience(
                requirements.years_experience_min,
                requirements.years_experience_max
            )
            if experience_ids:
                query.years_of_experience_ids = experience_ids

        # OPTIMIZATION 4: School filter for quality candidates
        # Maps to Tech Evaluation Dimension 5: Educational Foundation (5% weight)
        if use_school_filter:
            query.schools = self.TOP_CS_SCHOOLS[:self.MAX_ITEMS_PER_FIELD]

        # OPTIMIZATION 5: Industry filter for domain relevance
        # Skip when using explicit company filter — crypto companies are often
        # classified as "financial services" not "technology", causing false exclusions
        if company_filter in (None, "auto") and requirements.industries:
            industry_ids = self._map_industries(requirements.industries)
            if industry_ids:
                query.industry_ids = industry_ids[:self.MAX_ITEMS_PER_FIELD]

        return query

    def _build_search_query(self, requirements: JobRequirements) -> str:
        """
        Build the free-text search query string.

        Strategy (based on professional recruiter best practices):
        - Keep it SIMPLE: Just core tech skills (e.g., "React TypeScript")
        - Use 1-2 word skill names only
        - The job titles filter already handles role matching (engineer/developer)
        - Too many terms = 0 results on LinkedIn

        IMPORTANT: LinkedIn API limits searchQuery to 300 characters.
        """
        key_terms = []

        # Extract SHORT skill keywords only (1-2 words, common tech terms)
        # Professional recruiters search: "React TypeScript" not long descriptions
        for skill in requirements.required_skills[:10]:
            # Extract just the skill name (before any parenthetical descriptions)
            # e.g., "React (functional components, deep understanding...)" -> "React"
            skill_clean = skill.split('(')[0].strip()
            skill_clean = skill_clean.split(',')[0].strip()  # Also handle comma-separated

            # Only keep SINGLE WORD or 2-WORD skill names (max 15 chars)
            # This filters out descriptions like "High-throughput real-time data handling"
            word_count = len(skill_clean.split())
            if word_count <= 2 and len(skill_clean) <= 15:
                # Skip very generic terms
                skip_terms = ["chrome devtools", "react devtools", "web vitals", "devtools profiler"]
                if skill_clean.lower() not in skip_terms:
                    key_terms.append(skill_clean)

            # Stop at 2 core skills (recruiter best practice: keep it simple)
            if len(key_terms) >= 2:
                break

        # Remove duplicates while preserving order
        seen = set()
        unique_terms = []
        for term in key_terms:
            term_lower = term.lower()
            if term_lower not in seen:
                seen.add(term_lower)
                unique_terms.append(term)

        # Build query with just 2 core tech skills (e.g., "React TypeScript")
        query = " ".join(unique_terms[:2])

        return query if query else None

    def _build_company_filters(self, requirements: JobRequirements, company_filter: str = "auto") -> list[str]:
        """
        Build list of high-quality companies to filter by.

        Maps to Tech Evaluation Dimension 2: Employer Entity Verification (25% weight)
        Targets candidates from TOP SHELF (90-100) and SOLID (70-89) tier companies.

        Args:
            requirements: Job requirements
            company_filter: Filter type ("auto", "crypto", "fintech", "trading", "big_tech", "all")
        """
        companies = set()

        # If explicit filter specified, use only that domain
        if company_filter == "crypto":
            return list(self.TOP_10_CRYPTO_COMPANIES)
        elif company_filter == "fintech":
            companies.update(self.DOMAIN_COMPANIES["fintech"])
            return list(companies)
        elif company_filter == "trading":
            companies.update(self.DOMAIN_COMPANIES["trading"])
            return list(companies)
        elif company_filter == "big_tech":
            companies.update(self.DOMAIN_COMPANIES["big_tech"])
            return list(companies)
        elif company_filter == "all":
            # Include all company domains
            for domain_companies in self.DOMAIN_COMPANIES.values():
                companies.update(domain_companies)
            return list(companies)

        # Auto mode: determine companies based on job description
        # Add companies from job requirements
        if requirements.companies_preferred:
            companies.update(requirements.companies_preferred[:5])

        # Add domain-relevant companies based on industries
        for industry in requirements.industries:
            industry_lower = industry.lower()

            # Crypto/Blockchain/DeFi
            if any(term in industry_lower for term in ["crypto", "blockchain", "defi", "web3"]):
                companies.update(self.DOMAIN_COMPANIES["cryptocurrency"][:8])
                companies.update(self.DOMAIN_COMPANIES["trading"][:5])

            # Trading/Market Making
            if any(term in industry_lower for term in ["trading", "market", "quant"]):
                companies.update(self.DOMAIN_COMPANIES["trading"][:10])

            # Fintech
            if any(term in industry_lower for term in ["fintech", "financial", "payments"]):
                companies.update(self.DOMAIN_COMPANIES["fintech"][:8])

            # Technology
            if "technology" in industry_lower:
                companies.update(self.DOMAIN_COMPANIES["big_tech"][:8])

        # Check for real-time/performance keywords in skills/differentiators
        all_text = " ".join(requirements.required_skills + requirements.differentiators).lower()
        if any(term in all_text for term in ["real-time", "websocket", "streaming", "low-latency"]):
            companies.update(self.DOMAIN_COMPANIES["real_time_systems"][:5])

        # Always include some big tech for strong engineering backgrounds
        # These companies have rigorous hiring bars
        companies.update(self.DOMAIN_COMPANIES["big_tech"][:5])

        return list(companies)

    def _build_job_titles(self, requirements: JobRequirements) -> list[str]:
        """Generate relevant job titles to search for."""
        titles = set()

        # Detect the core role type from job title
        title_lower = (requirements.title or "").lower()
        is_frontend = "frontend" in title_lower or "front-end" in title_lower or "front end" in title_lower
        is_backend = "backend" in title_lower or "back-end" in title_lower or "back end" in title_lower
        is_fullstack = "full stack" in title_lower or "fullstack" in title_lower

        # Start with the job title itself
        if requirements.title:
            titles.add(requirements.title)

        # Add role-specific titles based on job type
        if is_frontend:
            titles.update([
                "Frontend Engineer", "Frontend Developer", "Front End Engineer",
                "UI Engineer", "UI Developer", "Web Developer",
                "React Developer", "React Engineer",
            ])
        elif is_backend:
            titles.update([
                "Backend Engineer", "Backend Developer", "Back End Engineer",
                "Software Engineer", "Platform Engineer",
            ])
        elif is_fullstack:
            titles.update([
                "Full Stack Engineer", "Full Stack Developer", "Fullstack Engineer",
                "Software Engineer", "Web Developer",
            ])
        else:
            # Generic - add both
            titles.update(["Software Engineer", "Software Developer"])

        # Add seniority prefixes to role-specific base titles
        base_role = "Frontend Engineer" if is_frontend else "Backend Engineer" if is_backend else "Software Engineer"
        prefixes = []

        if "senior" in requirements.seniority_levels:
            prefixes.extend(["Senior", "Staff", "Lead", "Principal"])
        if "manager" in requirements.seniority_levels:
            prefixes.extend(["Engineering Manager", "Tech Lead"])
        if "director" in requirements.seniority_levels:
            prefixes.extend(["Director", "Head of"])

        for prefix in prefixes:
            titles.add(f"{prefix} {base_role.split()[0]} Engineer")  # e.g., "Senior Frontend Engineer"

        # Add skill-based titles ONLY if they match the role type
        for skill in requirements.required_skills[:5]:  # Limit to top 5 skills
            skill_lower = skill.lower()
            if skill_lower in self.SKILL_TO_TITLE_MAP:
                for skill_title in self.SKILL_TO_TITLE_MAP[skill_lower]:
                    # Only add if it matches the role type (frontend vs backend)
                    skill_title_lower = skill_title.lower()
                    if is_frontend and ("backend" in skill_title_lower or "devops" in skill_title_lower):
                        continue  # Skip backend titles for frontend roles
                    if is_backend and "frontend" in skill_title_lower:
                        continue  # Skip frontend titles for backend roles
                    titles.add(skill_title)

        # Add domain-specific titles based on industries ONLY if explicitly crypto-focused
        # AND the role type matches (e.g., don't add blockchain for backend mechanical engineers)
        industries_lower = [i.lower() for i in requirements.industries]
        skills_lower = [s.lower() for s in requirements.required_skills]

        if any(term in industries_lower for term in ["cryptocurrency", "defi", "blockchain", "web3"]):
            if is_frontend or is_fullstack:
                titles.update([
                    "Web3 Frontend Developer",
                    "DeFi Frontend Engineer",
                ])
            # Only add these generic blockchain titles if skills mention blockchain/solidity
            if any(s in skills_lower for s in ["solidity", "smart contract", "blockchain", "web3"]):
                titles.update([
                    "Blockchain Engineer",
                    "Web3 Developer",
                    "Smart Contract Developer",
                ])

        return list(titles)[:12]  # Limit to avoid overly broad search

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
        """
        Expand company preferences with known good companies.

        DEPRECATED: Use _build_company_filters() instead for more comprehensive filtering.
        Kept for backwards compatibility.
        """
        return self._build_company_filters(requirements)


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

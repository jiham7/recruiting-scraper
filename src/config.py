"""
Configuration settings for the recruiting scraper.

Environment variables:
    APIFY_API_TOKEN: Your Apify API token
    OPENAI_API_KEY: OpenAI API key for candidate evaluation
    ANTHROPIC_API_KEY: Anthropic API key (alternative to OpenAI)
"""

import os
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ApifyConfig:
    """Configuration for Apify LinkedIn scraper."""
    api_token: str = field(default_factory=lambda: os.getenv("APIFY_API_TOKEN", ""))
    actor_id: str = "M2FMdjRVeF1HPGFcc"  # LinkedIn People Scraper
    default_max_items: int = 50
    profile_scraper_mode: str = "Full"


@dataclass
class AIConfig:
    """Configuration for AI-powered evaluation."""
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    anthropic_api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    model: str = "gpt-5-mini"  # Default model for evaluation
    temperature: float = 0.1  # Low temperature for consistent scoring


@dataclass
class SearchConfig:
    """Default search configuration."""
    max_candidates: int = 50
    start_page: int = 1
    take_pages: Optional[int] = None
    auto_query_segmentation: bool = False


@dataclass
class Config:
    """Main configuration container."""
    apify: ApifyConfig = field(default_factory=ApifyConfig)
    ai: AIConfig = field(default_factory=AIConfig)
    search: SearchConfig = field(default_factory=SearchConfig)

    def validate(self) -> list[str]:
        """Validate configuration and return list of errors."""
        errors = []
        if not self.apify.api_token:
            errors.append("APIFY_API_TOKEN environment variable not set")
        if not self.ai.openai_api_key and not self.ai.anthropic_api_key:
            errors.append("Either OPENAI_API_KEY or ANTHROPIC_API_KEY must be set")
        return errors


# LinkedIn seniority level codes (Apify actor format)
# Allowed values: "100", "110", "120", "130", "200", "210", "220", "300", "310", "320"
SENIORITY_LEVELS = {
    "entry": "100",
    "entry-level": "100",
    "junior": "100",
    "associate": "110",
    "mid-senior": "120",
    "senior": "120",
    "director": "130",
    "executive": "200",
    "vp": "200",
    "vice president": "200",
    "cxo": "210",
    "c-level": "210",
    "partner": "220",
    "manager": "300",
    "owner": "310",
    "training": "320",
    "intern": "320",
}

# LinkedIn years of experience codes
YEARS_OF_EXPERIENCE = {
    "less than 1": "1",
    "1-2": "2",
    "3-5": "3",
    "6-10": "4",
    "more than 10": "5",
}

# Common LinkedIn industry codes (subset - add more as needed)
INDUSTRY_CODES = {
    "technology": "6",
    "software": "4",
    "financial services": "43",
    "banking": "41",
    "cryptocurrency": "43",  # Maps to financial services
    "defi": "43",
    "healthcare": "14",
    "manufacturing": "25",
    "retail": "27",
    "education": "1999",
    "consulting": "1810",
}

# Common LinkedIn function codes
FUNCTION_CODES = {
    "engineering": "8",
    "information technology": "13",
    "product management": "18",
    "design": "7",
    "finance": "10",
    "marketing": "14",
    "sales": "20",
    "operations": "17",
    "human resources": "12",
    "research": "19",
}


def load_config() -> Config:
    """Load configuration from environment variables."""
    return Config()

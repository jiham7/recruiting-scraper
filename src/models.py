"""
Data models for the recruiting scraper.

Defines structured types for job descriptions, candidates, evaluations, and search queries.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class SeniorityLevel(Enum):
    """LinkedIn seniority levels."""
    UNPAID = "1"
    TRAINING = "2"
    ENTRY = "3"
    SENIOR = "4"
    MANAGER = "5"
    DIRECTOR = "6"
    VP = "7"
    CXO = "8"
    PARTNER = "9"
    OWNER = "10"


class CandidateClassification(Enum):
    """Final candidate classification based on score."""
    SOLID = "SOLID"  # 80-100
    MID = "MID"  # 50-79
    HARD_PASS = "HARD_PASS"  # 0-49


class LogicGateResult(Enum):
    """Result of logic gate evaluation."""
    PASS = "PASS"
    FLAG_CRITICAL = "FLAG_CRITICAL"
    AUTO_FAIL = "AUTO_FAIL"
    DEDUCT_POINTS = "DEDUCT_POINTS"


@dataclass
class JobRequirements:
    """Parsed requirements from a job description."""
    title: str
    required_skills: list[str] = field(default_factory=list)
    preferred_skills: list[str] = field(default_factory=list)
    years_experience_min: Optional[int] = None
    years_experience_max: Optional[int] = None
    seniority_levels: list[str] = field(default_factory=list)
    locations: list[str] = field(default_factory=list)
    location_type: Optional[str] = None  # "on-site", "remote", or "hybrid"
    industries: list[str] = field(default_factory=list)
    companies_preferred: list[str] = field(default_factory=list)
    education_requirements: list[str] = field(default_factory=list)
    key_responsibilities: list[str] = field(default_factory=list)
    differentiators: list[str] = field(default_factory=list)  # "What makes you stand out"


@dataclass
class LinkedInSearchQuery:
    """Search query parameters for LinkedIn People Scraper."""
    search_query: Optional[str] = None
    max_items: int = 50
    locations: Optional[list[str]] = None
    current_companies: Optional[list[str]] = None
    past_companies: Optional[list[str]] = None
    schools: Optional[list[str]] = None
    current_job_titles: Optional[list[str]] = None
    past_job_titles: Optional[list[str]] = None
    years_of_experience_ids: Optional[list[str]] = None
    seniority_level_ids: Optional[list[str]] = None
    function_ids: Optional[list[str]] = None
    industry_ids: Optional[list[str]] = None
    start_page: int = 1
    take_pages: Optional[int] = None

    def to_apify_input(self) -> dict:
        """Convert to Apify actor input format, omitting None values."""
        result = {
            "profileScraperMode": "Full",
            "maxItems": self.max_items,
            "startPage": self.start_page,
        }

        # Only include non-None values (Apify API rejects null for array fields)
        if self.search_query:
            result["searchQuery"] = self.search_query
        if self.locations:
            result["locations"] = self.locations
        if self.current_companies:
            result["currentCompanies"] = self.current_companies
        if self.past_companies:
            result["pastCompanies"] = self.past_companies
        if self.schools:
            result["schools"] = self.schools
        if self.current_job_titles:
            result["currentJobTitles"] = self.current_job_titles
        if self.past_job_titles:
            result["pastJobTitles"] = self.past_job_titles
        if self.years_of_experience_ids:
            result["yearsOfExperienceIds"] = self.years_of_experience_ids
        if self.seniority_level_ids:
            result["seniorityLevelIds"] = self.seniority_level_ids
        if self.function_ids:
            result["functionIds"] = self.function_ids
        if self.industry_ids:
            result["industryIds"] = self.industry_ids
        if self.take_pages:
            result["takePages"] = self.take_pages

        return result


@dataclass
class CandidateExperience:
    """A single work experience entry."""
    company: str
    title: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    duration_months: Optional[int] = None
    description: Optional[str] = None
    location: Optional[str] = None


@dataclass
class CandidateEducation:
    """A single education entry."""
    school: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    start_year: Optional[int] = None
    end_year: Optional[int] = None


@dataclass
class CandidateProfile:
    """Raw candidate profile data from LinkedIn scraper."""
    linkedin_url: str
    full_name: str
    headline: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    experiences: list[CandidateExperience] = field(default_factory=list)
    education: list[CandidateEducation] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    current_company: Optional[str] = None
    current_title: Optional[str] = None
    connections_count: Optional[int] = None
    profile_picture_url: Optional[str] = None
    is_open_to_work: bool = False  # Whether candidate has "Open to Work" status
    raw_data: dict = field(default_factory=dict)  # Store original scraped data


@dataclass
class LogicGateEvaluation:
    """Result of a single logic gate check."""
    gate_name: str
    result: LogicGateResult
    reason: str
    points_deducted: int = 0


@dataclass
class DimensionScore:
    """Score for a single evaluation dimension."""
    dimension_name: str
    weight: float
    raw_score: int  # 0-100
    weighted_score: float
    justification: str
    sub_scores: Optional[dict[str, int]] = None  # For composite dimensions like Career Trajectory


@dataclass
class CandidateEvaluation:
    """Complete evaluation of a candidate."""
    candidate: CandidateProfile
    job_requirements: JobRequirements

    # Logic gate results
    logic_gates: list[LogicGateEvaluation] = field(default_factory=list)
    passed_logic_gates: bool = True

    # Dimension scores
    dimension_scores: list[DimensionScore] = field(default_factory=list)

    # Final scores
    raw_total_score: float = 0.0
    gate_deductions: int = 0
    final_score: float = 0.0
    classification: CandidateClassification = CandidateClassification.HARD_PASS

    # AI-generated summary
    summary: str = ""
    strengths: list[str] = field(default_factory=list)
    concerns: list[str] = field(default_factory=list)

    # Metadata
    evaluated_at: datetime = field(default_factory=datetime.now)

    def get_classification(self) -> CandidateClassification:
        """Determine classification based on final score."""
        if self.final_score >= 80:
            return CandidateClassification.SOLID
        elif self.final_score >= 50:
            return CandidateClassification.MID
        else:
            return CandidateClassification.HARD_PASS


@dataclass
class RankedCandidate:
    """A candidate with their ranking."""
    rank: int
    evaluation: CandidateEvaluation

    @property
    def name(self) -> str:
        return self.evaluation.candidate.full_name

    @property
    def score(self) -> float:
        return self.evaluation.final_score

    @property
    def classification(self) -> str:
        return self.evaluation.classification.value


@dataclass
class SearchResults:
    """Results from a LinkedIn search."""
    query: LinkedInSearchQuery
    candidates: list[CandidateProfile]
    total_found: int
    search_timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class RankingResults:
    """Final ranking results."""
    job_requirements: JobRequirements
    ranked_candidates: list[RankedCandidate]
    total_evaluated: int
    solid_count: int = 0
    mid_count: int = 0
    hard_pass_count: int = 0
    generated_at: datetime = field(default_factory=datetime.now)

"""
Job Description Parser.

Uses AI to extract structured requirements from job descriptions.
"""

import json
import re
from typing import Optional

from .models import JobRequirements


EXTRACTION_PROMPT = '''You are an expert technical recruiter. Analyze the following job description and extract structured requirements.

Return a JSON object with these fields:
{{
    "title": "The job title",
    "required_skills": ["List of must-have technical skills"],
    "preferred_skills": ["List of nice-to-have skills"],
    "years_experience_min": <minimum years or null>,
    "years_experience_max": <maximum years or null>,
    "seniority_levels": ["List of appropriate seniority levels: entry, senior, manager, director, vp, cxo"],
    "locations": ["List of locations if specified, or empty"],
    "location_type": "on-site, remote, or hybrid (if not specified, use null)",
    "industries": ["Relevant industries: technology, financial services, cryptocurrency, etc."],
    "companies_preferred": ["Types of companies or specific company names that would be good backgrounds"],
    "education_requirements": ["Education requirements if any"],
    "key_responsibilities": ["Main responsibilities the candidate will have"],
    "differentiators": ["Skills/experience that would make a candidate stand out"]
}}

Be specific and thorough. For technical roles, extract specific technologies, frameworks, and system requirements.

For location_type:
- Use "on-site" if the job requires working from a specific office location
- Use "remote" if the job is fully remote or work-from-home
- Use "hybrid" if the job allows a mix of remote and office work
- If not specified in the job description, use null

IMPORTANT for locations field:
- Only include actual city/state/country names, NOT "Remote" or "Hybrid" or "On-site"
- For remote jobs, extract preferred cities if mentioned (e.g., "Remote (prefer San Francisco, Miami)" -> ["San Francisco", "Miami"])
- If remote with no location preferences, leave locations empty []
- Always extract actual geographic locations, never status words like "Remote"

JOB DESCRIPTION:
{job_description}

Return ONLY the JSON object, no other text.'''


class JobParser:
    """Parses job descriptions to extract structured requirements."""

    def __init__(self, ai_client=None):
        """
        Initialize the parser.

        Args:
            ai_client: An AI client (OpenAI or Anthropic) for extraction.
                       If None, uses rule-based extraction.
        """
        self.ai_client = ai_client

    def parse(self, job_description: str) -> JobRequirements:
        """
        Parse a job description and extract requirements.

        Args:
            job_description: The raw job description text.

        Returns:
            JobRequirements object with extracted data.
        """
        if self.ai_client:
            return self._parse_with_ai(job_description)
        else:
            return self._parse_with_rules(job_description)

    def _parse_with_ai(self, job_description: str) -> JobRequirements:
        """Use AI to extract requirements from job description."""
        prompt = EXTRACTION_PROMPT.format(job_description=job_description)

        try:
            # Try OpenAI format first
            if hasattr(self.ai_client, 'chat'):
                response = self.ai_client.chat.completions.create(
                    model="gpt-5-mini",
                    messages=[{"role": "user", "content": prompt}],
                    # Note: gpt-5-mini only supports temperature=1
                )
                content = response.choices[0].message.content
            # Try Anthropic format
            elif hasattr(self.ai_client, 'messages'):
                response = self.ai_client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}],
                )
                content = response.content[0].text
            else:
                raise ValueError("Unknown AI client type")

            # Parse JSON from response
            data = self._extract_json(content)
            return self._dict_to_requirements(data)

        except Exception as e:
            print(f"AI parsing failed: {e}. Falling back to rule-based parsing.")
            return self._parse_with_rules(job_description)

    def _extract_json(self, text: str) -> dict:
        """Extract JSON from AI response text."""
        # Try to find JSON in the response
        text = text.strip()

        # Remove markdown code blocks if present
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

        # Try direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find JSON object in text
        match = re.search(r'\{[\s\S]*\}', text)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass

        raise ValueError(f"Could not extract JSON from response: {text[:200]}...")

    def _dict_to_requirements(self, data: dict) -> JobRequirements:
        """Convert a dictionary to JobRequirements."""
        return JobRequirements(
            title=data.get("title", "Unknown"),
            required_skills=data.get("required_skills", []),
            preferred_skills=data.get("preferred_skills", []),
            years_experience_min=data.get("years_experience_min"),
            years_experience_max=data.get("years_experience_max"),
            seniority_levels=data.get("seniority_levels", []),
            locations=data.get("locations", []),
            location_type=data.get("location_type"),
            industries=data.get("industries", []),
            companies_preferred=data.get("companies_preferred", []),
            education_requirements=data.get("education_requirements", []),
            key_responsibilities=data.get("key_responsibilities", []),
            differentiators=data.get("differentiators", []),
        )

    def _parse_with_rules(self, job_description: str) -> JobRequirements:
        """
        Rule-based parsing as fallback when AI is unavailable.

        This is less accurate but functional for basic extraction.
        """
        text = job_description.lower()

        # Extract title from first line or heading
        lines = job_description.strip().split("\n")
        title = "Unknown"
        for line in lines:
            line = line.strip().strip("#").strip()
            if line and len(line) < 100:
                title = line
                break

        # Extract skills by looking for common patterns
        skills = self._extract_skills(job_description)

        # Determine seniority from keywords
        seniority = self._detect_seniority(text)

        # Extract years of experience
        years_min, years_max = self._extract_years(text)

        return JobRequirements(
            title=title,
            required_skills=skills[:10],  # Top 10 as required
            preferred_skills=skills[10:],  # Rest as preferred
            years_experience_min=years_min,
            years_experience_max=years_max,
            seniority_levels=seniority,
            locations=[],
            industries=self._detect_industries(text),
            companies_preferred=[],
            education_requirements=[],
            key_responsibilities=[],
            differentiators=[],
        )

    def _extract_skills(self, text: str) -> list[str]:
        """Extract technical skills from text."""
        # Common technical skills to look for
        skill_patterns = [
            r'\b(react|vue|angular|svelte)\b',
            r'\b(typescript|javascript|python|java|go|rust|c\+\+)\b',
            r'\b(node\.?js|next\.?js|express)\b',
            r'\b(aws|gcp|azure|kubernetes|docker)\b',
            r'\b(postgresql|mysql|mongodb|redis)\b',
            r'\b(graphql|rest|grpc|websocket)\b',
            r'\b(d3\.?js|recharts|canvas|svg)\b',
            r'\b(solana|ethereum|web3|defi|blockchain)\b',
            r'\b(webassembly|wasm)\b',
            r'\b(webpack|vite|rollup)\b',
        ]

        found_skills = set()
        text_lower = text.lower()

        for pattern in skill_patterns:
            matches = re.findall(pattern, text_lower)
            found_skills.update(matches)

        return list(found_skills)

    def _detect_seniority(self, text: str) -> list[str]:
        """Detect seniority level from job description."""
        seniority = []

        if any(word in text for word in ["senior", "sr.", "lead", "principal", "staff"]):
            seniority.append("senior")
        if any(word in text for word in ["junior", "entry", "associate"]):
            seniority.append("entry")
        if any(word in text for word in ["manager", "managing"]):
            seniority.append("manager")
        if any(word in text for word in ["director"]):
            seniority.append("director")
        if any(word in text for word in ["vp", "vice president"]):
            seniority.append("vp")

        return seniority if seniority else ["senior"]  # Default to senior for most tech roles

    def _extract_years(self, text: str) -> tuple[Optional[int], Optional[int]]:
        """Extract years of experience requirement."""
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'(\d+)-(\d+)\s*years?\s*(?:of\s*)?experience',
            r'experience:\s*(\d+)\+?\s*years?',
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                if len(groups) == 2 and groups[1]:
                    return int(groups[0]), int(groups[1])
                else:
                    return int(groups[0]), None

        return None, None

    def _detect_industries(self, text: str) -> list[str]:
        """Detect relevant industries from text."""
        industries = []

        industry_keywords = {
            "technology": ["software", "tech", "saas", "platform"],
            "financial services": ["fintech", "trading", "payments", "banking"],
            "cryptocurrency": ["crypto", "blockchain", "defi", "web3", "solana", "ethereum"],
            "healthcare": ["health", "medical", "biotech"],
        }

        for industry, keywords in industry_keywords.items():
            if any(kw in text for kw in keywords):
                industries.append(industry)

        return industries


def parse_job_description(
    job_description: str,
    ai_client=None
) -> JobRequirements:
    """
    Convenience function to parse a job description.

    Args:
        job_description: The raw job description text.
        ai_client: Optional AI client for better extraction.

    Returns:
        JobRequirements object.
    """
    parser = JobParser(ai_client)
    return parser.parse(job_description)

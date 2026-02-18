"""
Candidate Evaluator.

Implements the Technical Candidate Evaluation Framework to score and classify candidates.
Uses AI for nuanced evaluation while maintaining consistent, structured output.
"""

import json
import re
from typing import Optional

from .models import (
    CandidateProfile,
    CandidateEvaluation,
    JobRequirements,
    DimensionScore,
    LogicGateEvaluation,
    LogicGateResult,
    CandidateClassification,
)


# Evaluation prompt for AI-based scoring
EVALUATION_PROMPT = '''You are an expert technical recruiter evaluating a candidate for a specific role.

## JOB REQUIREMENTS:
Title: {job_title}
Required Skills: {required_skills}
Preferred Skills: {preferred_skills}
Years Experience: {years_experience}
Key Responsibilities: {responsibilities}
Differentiators: {differentiators}

## CANDIDATE PROFILE:
Name: {candidate_name}
Headline: {headline}
Location: {location}
Current Role: {current_title} at {current_company}

### Experience:
{experience_text}

### Education:
{education_text}

### Skills:
{skills}

### Summary:
{summary}

## EVALUATION FRAMEWORK

Score this candidate on each dimension (0-100) following these rubrics:

### DIMENSION 1: Technical Verification Density (30% weight)
Score based on specific, falsifiable technical metrics in their experience:
- 0-20: No metrics, vague claims like "built features", "improved systems"
- 21-40: 1-2 metrics, may lack technical context
- 41-60: 3-4 metrics with moderate specificity (percentages, user counts)
- 61-80: 5-6 metrics including latency/throughput, team sizes, system specs
- 81-100: 7+ metrics with before/after comparisons, business impact, benchmarks

### DIMENSION 2: Employer Entity Verification (25% weight)
Based on employer legitimacy and engineering rigor:
- 90-100: Unicorn ($1B+), 200+ employees, Tier-1 (Coinbase, Stripe, FAANG)
- 70-89: Series B/C ($50M-1B), 50-200 employees, recognized tech product
- 50-69: Series A ($10-50M), 10-50 employees, shipped product
- 25-49: Seed stage, 5-10 employees, early product
- 0-24: Unverifiable, 0-1 employees, potential shell entity

### DIMENSION 3: Career Trajectory & Depth (25% weight)
Composite of progression, tenure, specialization, and reputation:
- Technical Progression (0-12): Junior→Senior→Staff = 12, Lateral moves = 6, Regression = 0-4
- Tenure Stability (0-11): >3 years avg = 11, 1.5-3 = 8, 1-1.5 = 4, <1 = 0
- Specialization (0-8): Deep specialist = 8, Strategic pivot = 5, Generalist = 3, Tourist = 0
- Technical Reputation (0-15): OSS maintainer = 15, Popular projects = 10, Clean GitHub = 5, Unknown = 0
Total these (max 46), then normalize to 0-100.

### DIMENSION 4: Code & Contribution Quality (15% weight)
Based on verifiable technical output:
- 0-20: No GitHub/portfolio, zero evidence
- 21-40: Sparse GitHub, tutorial repos, inactive
- 41-60: Active with personal projects showing complexity
- 61-80: Merged PRs to recognized projects, clean architecture
- 81-100: Major OSS maintainer, high Stack Overflow rep

### DIMENSION 5: Educational Foundation (5% weight)
- 0-30: No degree, short bootcamp, unrelated field
- 31-50: Associate's, bootcamp + 2+ years proven experience
- 51-70: Bachelor's in CS/Engineering
- 71-85: Top-50 CS program or Master's
- 86-100: PhD, MIT/Stanford/CMU CS

## LOGIC GATES (Check for auto-fail conditions)

Gate 1 (Entity Failure): CTO/VP title at 1-person company with unverifiable claims
Gate 2 (Title Mismatch): Principal/Staff/Architect with <6 years experience
Gate 3 (Student Executive): Senior+ title while currently enrolled in school
Gate 4 (Tutorial Clone): GitHub repos are mostly tutorials listed as work experience
Gate 5 (Buzzword Stuffing): Claims Kubernetes/Kafka but context is static sites
Gate 6 (Profile Overselling): Headline stuffed with buzzwords like "Name | React | Node.js | MongoDB | AWS | Docker"
  - Strong candidates have simple titles like "Software Engineer at Google" or "Frontend Developer"
  - Red flags: 3+ technologies/buzzwords in headline separated by | or commas
  - Red flags: Excessive self-promotion terms ("Expert", "Guru", "Ninja", "Rockstar", "Passionate")
  - Red flags: Overly verbose job descriptions with marketing-speak vs concrete accomplishments
  - Good signals: Concise headlines, factual job descriptions with specific metrics, sparse but meaningful content

## ROLE FIT ANALYSIS

Evaluate how well the candidate matches THIS SPECIFIC ROLE:
- Do their skills match required skills? (React, TypeScript, WebSocket, etc.)
- Have they worked on similar problems? (real-time dashboards, trading, DeFi)
- Do they have relevant domain experience? (crypto, fintech, high-performance)

## OUTPUT FORMAT

Return a JSON object with this exact structure:
{{
    "dimension_scores": {{
        "technical_verification": {{
            "score": <0-100>,
            "justification": "<one paragraph explaining score>"
        }},
        "employer_verification": {{
            "score": <0-100>,
            "justification": "<one paragraph>"
        }},
        "career_trajectory": {{
            "score": <0-100>,
            "sub_scores": {{
                "progression": <0-12>,
                "tenure": <0-11>,
                "specialization": <0-8>,
                "reputation": <0-15>
            }},
            "justification": "<one paragraph>"
        }},
        "code_quality": {{
            "score": <0-100>,
            "justification": "<one paragraph>"
        }},
        "education": {{
            "score": <0-100>,
            "justification": "<one paragraph>"
        }}
    }},
    "logic_gates": {{
        "entity_failure": {{"triggered": false, "reason": ""}},
        "title_mismatch": {{"triggered": false, "reason": ""}},
        "student_executive": {{"triggered": false, "reason": ""}},
        "tutorial_clone": {{"triggered": false, "reason": ""}},
        "buzzword_stuffing": {{"triggered": false, "reason": ""}},
        "profile_overselling": {{"triggered": false, "reason": "", "severity": "low|medium|high"}}
    }},
    "role_fit": {{
        "skills_match_score": <0-100>,
        "domain_experience_score": <0-100>,
        "problem_space_score": <0-100>
    }},
    "summary": "<2-3 sentence summary of candidate's fit for this role>",
    "strengths": ["<strength 1>", "<strength 2>", "<strength 3>"],
    "concerns": ["<concern 1>", "<concern 2>"]
}}

Return ONLY the JSON object.'''


class CandidateEvaluator:
    """Evaluates candidates against job requirements using the scoring framework."""

    # Dimension weights from the evaluation framework
    DIMENSION_WEIGHTS = {
        "technical_verification": 0.30,
        "employer_verification": 0.25,
        "career_trajectory": 0.25,
        "code_quality": 0.15,
        "education": 0.05,
    }

    # Logic gate point deductions
    GATE_DEDUCTIONS = {
        "entity_failure": 0,  # Requires manual review, no auto-deduction
        "title_mismatch": 100,  # Auto-fail
        "student_executive": 25,
        "tutorial_clone": 30,
        "buzzword_stuffing": 15,
        "profile_overselling": 20,  # Deduct for overselling/keyword stuffing
    }

    # Severity-based deductions for profile_overselling
    OVERSELLING_SEVERITY_DEDUCTIONS = {
        "low": 10,
        "medium": 20,
        "high": 35,
    }

    # Experience range preference (3-12 years is ideal)
    EXPERIENCE_PREFERENCE_BOOST = 8  # Bonus points for candidates in target range
    EXPERIENCE_PREFERENCE_RANGE = (3, 12)  # Years

    def __init__(self, ai_client=None):
        """
        Initialize the evaluator.

        Args:
            ai_client: An AI client (OpenAI or Anthropic) for evaluation.
                       If None, uses rule-based evaluation.
        """
        self.ai_client = ai_client

    def _calculate_years_of_experience(self, candidate: CandidateProfile) -> Optional[float]:
        """
        Calculate total years of work experience from candidate's experience list.

        Args:
            candidate: CandidateProfile object.

        Returns:
            Total years as a float, or None if not calculable.
        """
        if not candidate.experiences:
            return None

        total_months = 0
        for exp in candidate.experiences:
            if exp.duration_months and exp.duration_months > 0:
                total_months += exp.duration_months

        if total_months > 0:
            return total_months / 12
        return None

    def _calculate_experience_adjustment(self, candidate: CandidateProfile) -> tuple[float, str]:
        """
        Calculate score adjustment based on years of experience.

        Candidates with 3-12 years of experience get a boost.
        Others are not penalized, just don't get the boost.

        Args:
            candidate: CandidateProfile object.

        Returns:
            Tuple of (adjustment_points, explanation).
        """
        years = self._calculate_years_of_experience(candidate)
        if years is None:
            return (0, "Experience duration not available")

        min_years, max_years = self.EXPERIENCE_PREFERENCE_RANGE

        if min_years <= years <= max_years:
            return (
                self.EXPERIENCE_PREFERENCE_BOOST,
                f"Candidate has {years:.1f} years experience (within target range {min_years}-{max_years} years)"
            )
        else:
            return (
                0,
                f"Candidate has {years:.1f} years experience (outside target range {min_years}-{max_years} years, no boost)"
            )

    def evaluate(
        self,
        candidate: CandidateProfile,
        requirements: JobRequirements,
    ) -> CandidateEvaluation:
        """
        Evaluate a candidate against job requirements.

        Args:
            candidate: The candidate profile to evaluate.
            requirements: The job requirements to evaluate against.

        Returns:
            CandidateEvaluation with scores and classification.
        """
        if self.ai_client:
            return self._evaluate_with_ai(candidate, requirements)
        else:
            return self._evaluate_with_rules(candidate, requirements)

    def _evaluate_with_ai(
        self,
        candidate: CandidateProfile,
        requirements: JobRequirements,
    ) -> CandidateEvaluation:
        """Use AI to evaluate the candidate."""
        prompt = self._build_prompt(candidate, requirements)

        try:
            # Try OpenAI format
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
                    max_tokens=3000,
                    messages=[{"role": "user", "content": prompt}],
                )
                content = response.content[0].text
            else:
                raise ValueError("Unknown AI client type")

            # Parse the AI response
            data = self._extract_json(content)
            return self._parse_ai_response(data, candidate, requirements)

        except Exception as e:
            print(f"AI evaluation failed for {candidate.full_name}: {e}")
            print("Falling back to rule-based evaluation.")
            return self._evaluate_with_rules(candidate, requirements)

    def _build_prompt(
        self,
        candidate: CandidateProfile,
        requirements: JobRequirements,
    ) -> str:
        """Build the evaluation prompt."""
        # Format experience
        experience_text = ""
        for i, exp in enumerate(candidate.experiences[:5], 1):
            experience_text += f"{i}. {exp.title} at {exp.company}\n"
            if exp.start_date:
                experience_text += f"   Duration: {exp.start_date} - {exp.end_date or 'Present'}"
                if exp.duration_months:
                    experience_text += f" ({exp.duration_months} months)"
                experience_text += "\n"
            if exp.description:
                experience_text += f"   Description: {exp.description[:500]}...\n"
            experience_text += "\n"

        # Format education
        education_text = ""
        for edu in candidate.education[:3]:
            education_text += f"- {edu.degree or 'Degree'} in {edu.field_of_study or 'Unknown'} "
            education_text += f"from {edu.school}"
            if edu.end_year:
                education_text += f" ({edu.end_year})"
            education_text += "\n"

        # Format years experience
        years_exp = "Not specified"
        if requirements.years_experience_min:
            years_exp = f"{requirements.years_experience_min}+"
            if requirements.years_experience_max:
                years_exp = f"{requirements.years_experience_min}-{requirements.years_experience_max}"

        return EVALUATION_PROMPT.format(
            job_title=requirements.title,
            required_skills=", ".join(requirements.required_skills),
            preferred_skills=", ".join(requirements.preferred_skills),
            years_experience=years_exp,
            responsibilities="; ".join(requirements.key_responsibilities[:5]),
            differentiators="; ".join(requirements.differentiators[:5]),
            candidate_name=candidate.full_name,
            headline=candidate.headline or "Not provided",
            location=candidate.location or "Not provided",
            current_title=candidate.current_title or "Unknown",
            current_company=candidate.current_company or "Unknown",
            experience_text=experience_text or "No experience listed",
            education_text=education_text or "No education listed",
            skills=", ".join(candidate.skills[:20]) or "No skills listed",
            summary=candidate.summary or "No summary provided",
        )

    def _extract_json(self, text: str) -> dict:
        """Extract JSON from AI response."""
        text = text.strip()

        # Remove markdown code blocks
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
            text = text.strip()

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

        raise ValueError(f"Could not extract JSON from response")

    def _parse_ai_response(
        self,
        data: dict,
        candidate: CandidateProfile,
        requirements: JobRequirements,
    ) -> CandidateEvaluation:
        """Parse AI response into CandidateEvaluation."""
        evaluation = CandidateEvaluation(
            candidate=candidate,
            job_requirements=requirements,
        )

        # Parse dimension scores
        dim_scores = data.get("dimension_scores", {})
        total_weighted = 0.0

        dimension_map = {
            "technical_verification": "Technical Verification Density",
            "employer_verification": "Employer Entity Verification",
            "career_trajectory": "Career Trajectory & Depth",
            "code_quality": "Code & Contribution Quality",
            "education": "Educational Foundation",
        }

        for key, name in dimension_map.items():
            dim_data = dim_scores.get(key, {})
            raw_score = dim_data.get("score", 50)
            weight = self.DIMENSION_WEIGHTS[key]
            weighted = raw_score * weight

            sub_scores = None
            if key == "career_trajectory" and "sub_scores" in dim_data:
                sub_scores = dim_data["sub_scores"]

            evaluation.dimension_scores.append(DimensionScore(
                dimension_name=name,
                weight=weight,
                raw_score=raw_score,
                weighted_score=weighted,
                justification=dim_data.get("justification", ""),
                sub_scores=sub_scores,
            ))

            total_weighted += weighted

        evaluation.raw_total_score = total_weighted

        # Parse logic gates
        gates = data.get("logic_gates", {})
        gate_map = {
            "entity_failure": "Gate 1: Entity Verification Failure",
            "title_mismatch": "Gate 2: Experience/Title Mismatch",
            "student_executive": "Gate 3: Student-Executive Exclusion",
            "tutorial_clone": "Gate 4: Tutorial Clone Detection",
            "buzzword_stuffing": "Gate 5: Skill-Context Mismatch",
            "profile_overselling": "Gate 6: Profile Overselling",
        }

        total_deductions = 0
        for key, name in gate_map.items():
            gate_data = gates.get(key, {})
            triggered = gate_data.get("triggered", False)

            if triggered:
                # Special handling for profile_overselling severity
                if key == "profile_overselling":
                    severity = gate_data.get("severity", "medium")
                    deduction = self.OVERSELLING_SEVERITY_DEDUCTIONS.get(severity, 20)
                else:
                    deduction = self.GATE_DEDUCTIONS[key]
                total_deductions += deduction
                result = (
                    LogicGateResult.AUTO_FAIL if deduction >= 100
                    else LogicGateResult.FLAG_CRITICAL if key == "entity_failure"
                    else LogicGateResult.DEDUCT_POINTS
                )
            else:
                deduction = 0
                result = LogicGateResult.PASS

            evaluation.logic_gates.append(LogicGateEvaluation(
                gate_name=name,
                result=result,
                reason=gate_data.get("reason", ""),
                points_deducted=deduction if triggered else 0,
            ))

        evaluation.gate_deductions = total_deductions
        evaluation.passed_logic_gates = total_deductions < 100

        # Apply experience range preference boost
        exp_boost, exp_reason = self._calculate_experience_adjustment(candidate)

        # Calculate final score with experience boost
        evaluation.final_score = max(0, evaluation.raw_total_score - total_deductions + exp_boost)

        # Set classification
        evaluation.classification = evaluation.get_classification()

        # Parse summary and insights
        evaluation.summary = data.get("summary", "")
        evaluation.strengths = data.get("strengths", [])
        evaluation.concerns = data.get("concerns", [])

        # Add experience note to concerns or strengths
        if exp_boost > 0:
            evaluation.strengths.insert(0, exp_reason)
        elif "not available" not in exp_reason:
            # Only add to concerns if we have the data but they're outside range
            evaluation.concerns.append(exp_reason)

        return evaluation

    def _evaluate_with_rules(
        self,
        candidate: CandidateProfile,
        requirements: JobRequirements,
    ) -> CandidateEvaluation:
        """
        Rule-based evaluation as fallback.

        Less accurate than AI but functional for basic scoring.
        """
        evaluation = CandidateEvaluation(
            candidate=candidate,
            job_requirements=requirements,
        )

        # Calculate each dimension
        scores = {
            "Technical Verification Density": self._score_technical_verification(candidate),
            "Employer Entity Verification": self._score_employer_verification(candidate),
            "Career Trajectory & Depth": self._score_career_trajectory(candidate),
            "Code & Contribution Quality": self._score_code_quality(candidate),
            "Educational Foundation": self._score_education(candidate),
        }

        weight_map = {
            "Technical Verification Density": 0.30,
            "Employer Entity Verification": 0.25,
            "Career Trajectory & Depth": 0.25,
            "Code & Contribution Quality": 0.15,
            "Educational Foundation": 0.05,
        }

        total_weighted = 0.0
        for name, raw_score in scores.items():
            weight = weight_map[name]
            weighted = raw_score * weight
            total_weighted += weighted

            evaluation.dimension_scores.append(DimensionScore(
                dimension_name=name,
                weight=weight,
                raw_score=raw_score,
                weighted_score=weighted,
                justification="Rule-based scoring",
            ))

        evaluation.raw_total_score = total_weighted

        # Check logic gates
        gates = self._check_logic_gates(candidate)
        evaluation.logic_gates = gates
        evaluation.gate_deductions = sum(g.points_deducted for g in gates)
        evaluation.passed_logic_gates = evaluation.gate_deductions < 100

        # Apply experience range preference boost
        exp_boost, exp_reason = self._calculate_experience_adjustment(candidate)

        # Final score with experience boost
        evaluation.final_score = max(0, evaluation.raw_total_score - evaluation.gate_deductions + exp_boost)
        evaluation.classification = evaluation.get_classification()

        # Generate summary
        evaluation.summary = f"{candidate.full_name} scored {evaluation.final_score:.1f}/100 based on rule-based evaluation."

        # Add experience note to concerns or strengths
        if exp_boost > 0:
            evaluation.strengths = [exp_reason]
        elif "not available" not in exp_reason:
            evaluation.concerns = [exp_reason]

        return evaluation

    def _score_technical_verification(self, candidate: CandidateProfile) -> int:
        """Score based on technical metrics in experience descriptions."""
        score = 30  # Base score

        for exp in candidate.experiences:
            if exp.description:
                desc = exp.description.lower()
                # Look for metrics
                if re.search(r'\d+%', desc):
                    score += 10
                if re.search(r'\d+\s*(users?|customers?)', desc):
                    score += 10
                if re.search(r'\d+\s*(ms|seconds?|minutes?)', desc):
                    score += 10
                if re.search(r'(scaled|reduced|improved|increased)\s+\w+\s+by', desc):
                    score += 5

        return min(100, score)

    def _score_employer_verification(self, candidate: CandidateProfile) -> int:
        """Score based on employer quality."""
        tier1_companies = {
            "google", "meta", "amazon", "apple", "microsoft", "netflix",
            "stripe", "coinbase", "uber", "airbnb", "dropbox", "twitter",
            "square", "robinhood", "plaid", "figma", "notion", "databricks",
            "snowflake", "datadog", "mongodb", "elastic",
        }

        tier2_companies = {
            "alchemy", "fireblocks", "opensea", "consensys", "chainalysis",
            "blockfi", "gemini", "kraken", "binance", "ftx",
            "instacart", "doordash", "lyft", "snap", "pinterest",
        }

        score = 40  # Base for unknown companies

        for exp in candidate.experiences:
            company_lower = exp.company.lower()
            if any(t1 in company_lower for t1 in tier1_companies):
                score = max(score, 90)
            elif any(t2 in company_lower for t2 in tier2_companies):
                score = max(score, 75)

        return score

    def _score_career_trajectory(self, candidate: CandidateProfile) -> int:
        """Score based on career progression."""
        score = 50  # Base

        # Check for progression in titles
        senior_titles = ["senior", "staff", "principal", "lead", "architect"]
        has_senior = any(
            any(st in exp.title.lower() for st in senior_titles)
            for exp in candidate.experiences
        )

        if has_senior:
            score += 20

        # Check tenure
        if candidate.experiences:
            total_months = sum(
                exp.duration_months or 24  # Assume 2 years if unknown
                for exp in candidate.experiences
            )
            if total_months > 60:  # 5+ years
                score += 15

        return min(100, score)

    def _score_code_quality(self, candidate: CandidateProfile) -> int:
        """Score code quality (limited without GitHub access)."""
        # Without GitHub access, estimate from skills and experience
        score = 40

        # More skills = likely more active
        if len(candidate.skills) > 10:
            score += 20
        elif len(candidate.skills) > 5:
            score += 10

        return score

    def _score_education(self, candidate: CandidateProfile) -> int:
        """Score educational background."""
        top_schools = {
            "mit", "stanford", "cmu", "carnegie mellon", "berkeley",
            "harvard", "caltech", "princeton", "cornell", "ucla",
        }

        score = 50  # Base for any degree

        for edu in candidate.education:
            school_lower = edu.school.lower()
            if any(ts in school_lower for ts in top_schools):
                score = 90
                break

            if edu.degree:
                if "phd" in edu.degree.lower() or "doctorate" in edu.degree.lower():
                    score = max(score, 85)
                elif "master" in edu.degree.lower() or "ms" in edu.degree.lower():
                    score = max(score, 75)
                elif "bachelor" in edu.degree.lower() or "bs" in edu.degree.lower():
                    score = max(score, 60)

        return score

    def _check_logic_gates(self, candidate: CandidateProfile) -> list[LogicGateEvaluation]:
        """Check logic gates for auto-fail conditions."""
        gates = []

        # Gate 2: Title mismatch
        total_months = sum(
            exp.duration_months or 24
            for exp in candidate.experiences
        )
        senior_titles = ["principal", "staff", "architect", "vp", "cto", "head of"]
        has_very_senior = any(
            any(st in (candidate.current_title or "").lower() for st in senior_titles)
            for exp in candidate.experiences[:1]
        )

        if has_very_senior and total_months < 72:  # Less than 6 years
            gates.append(LogicGateEvaluation(
                gate_name="Gate 2: Experience/Title Mismatch",
                result=LogicGateResult.AUTO_FAIL,
                reason=f"Senior title with only {total_months // 12} years experience",
                points_deducted=100,
            ))
        else:
            gates.append(LogicGateEvaluation(
                gate_name="Gate 2: Experience/Title Mismatch",
                result=LogicGateResult.PASS,
                reason="Title appropriate for experience level",
            ))

        # Gate 6: Profile Overselling Detection
        overselling_result = self._detect_profile_overselling(candidate)
        gates.append(overselling_result)

        return gates

    def _detect_profile_overselling(self, candidate: CandidateProfile) -> LogicGateEvaluation:
        """
        Detect profile overselling patterns that indicate a weaker candidate.

        Red flags (from expert recruiter insight):
        - Headline stuffed with technologies: "Name | React | Node.js | MongoDB | AWS"
        - Excessive self-promotion terms: Expert, Guru, Ninja, Rockstar, Passionate
        - Overly verbose descriptions with marketing-speak

        Good signals:
        - Simple titles: "Software Engineer at Google"
        - Concise, factual job descriptions with specific metrics
        - Sparse but meaningful content
        """
        red_flags = []
        severity = "low"

        headline = candidate.headline or ""
        summary = candidate.summary or ""

        # Pattern 1: Headline keyword stuffing (technologies separated by | or ,)
        # e.g., "John | React | Node.js | MongoDB | AWS | Docker | Kubernetes"
        pipe_count = headline.count("|")
        if pipe_count >= 3:
            red_flags.append(f"Headline contains {pipe_count} pipe-separated items (keyword stuffing)")
            severity = "high" if pipe_count >= 5 else "medium"

        # Pattern 2: Excessive tech keywords in headline (comma-separated list)
        tech_keywords = [
            "react", "node", "nodejs", "python", "java", "javascript", "typescript",
            "aws", "azure", "gcp", "docker", "kubernetes", "k8s", "mongodb", "postgresql",
            "redis", "kafka", "graphql", "rest", "api", "microservices", "devops",
            "ci/cd", "agile", "scrum", "machine learning", "ml", "ai", "blockchain",
            "web3", "solidity", "rust", "go", "golang", "c++", "scala", "ruby",
        ]
        headline_lower = headline.lower()
        tech_in_headline = sum(1 for tech in tech_keywords if tech in headline_lower)
        if tech_in_headline >= 4:
            red_flags.append(f"Headline mentions {tech_in_headline} technologies (overselling skills)")
            severity = "high" if tech_in_headline >= 6 else max(severity, "medium")

        # Pattern 3: Self-promotion buzzwords
        promotion_terms = [
            "expert", "guru", "ninja", "rockstar", "wizard", "passionate",
            "enthusiast", "evangelist", "thought leader", "visionary",
            "world-class", "top-notch", "best-in-class", "cutting-edge",
            "innovative", "dynamic", "results-driven", "self-starter",
        ]
        promo_in_headline = sum(1 for term in promotion_terms if term in headline_lower)
        promo_in_summary = sum(1 for term in promotion_terms if term in summary.lower())
        total_promo = promo_in_headline + promo_in_summary

        if promo_in_headline >= 2:
            red_flags.append(f"Headline contains self-promotion terms ({promo_in_headline} found)")
            severity = max(severity, "medium")
        if total_promo >= 4:
            red_flags.append(f"Profile heavy on self-promotion ({total_promo} buzzwords)")
            severity = "high"

        # Pattern 4: Headline length (overly long = trying too hard)
        if len(headline) > 150:
            red_flags.append(f"Headline is {len(headline)} chars (overly verbose, trying to list everything)")
            severity = max(severity, "medium")

        # Pattern 5: Check job descriptions for marketing-speak vs specifics
        marketing_phrases = [
            "drove results", "leveraged", "synergy", "paradigm", "holistic",
            "spearheaded", "revolutionized", "transformed", "disrupted",
            "cutting-edge", "best practices", "game-changer", "move the needle",
        ]
        marketing_count = 0
        for exp in candidate.experiences[:3]:
            if exp.description:
                desc_lower = exp.description.lower()
                marketing_count += sum(1 for phrase in marketing_phrases if phrase in desc_lower)

        if marketing_count >= 5:
            red_flags.append(f"Job descriptions use excessive marketing-speak ({marketing_count} phrases)")
            severity = max(severity, "medium")

        # Determine result
        if red_flags:
            deduction = self.OVERSELLING_SEVERITY_DEDUCTIONS.get(severity, 20)
            return LogicGateEvaluation(
                gate_name="Gate 6: Profile Overselling",
                result=LogicGateResult.DEDUCT_POINTS,
                reason="; ".join(red_flags),
                points_deducted=deduction,
            )
        else:
            return LogicGateEvaluation(
                gate_name="Gate 6: Profile Overselling",
                result=LogicGateResult.PASS,
                reason="Profile appears authentic with appropriate level of detail",
                points_deducted=0,
            )


def evaluate_candidate(
    candidate: CandidateProfile,
    requirements: JobRequirements,
    ai_client=None,
) -> CandidateEvaluation:
    """
    Convenience function to evaluate a candidate.

    Args:
        candidate: Candidate profile to evaluate.
        requirements: Job requirements.
        ai_client: Optional AI client for better evaluation.

    Returns:
        CandidateEvaluation object.
    """
    evaluator = CandidateEvaluator(ai_client)
    return evaluator.evaluate(candidate, requirements)

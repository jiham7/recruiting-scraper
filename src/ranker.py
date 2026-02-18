"""
Candidate Ranker and Output Formatter.

Ranks evaluated candidates and formats output in consistent formats.
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import (
    CandidateEvaluation,
    RankedCandidate,
    RankingResults,
    JobRequirements,
    CandidateClassification,
)


class CandidateRanker:
    """Ranks candidates based on evaluation scores."""

    def __init__(self, top_n: int = 10):
        """
        Initialize the ranker.

        Args:
            top_n: Number of top candidates to return.
        """
        self.top_n = top_n

    def rank(
        self,
        evaluations: list[CandidateEvaluation],
        requirements: JobRequirements,
    ) -> RankingResults:
        """
        Rank candidates based on their evaluation scores.

        Args:
            evaluations: List of candidate evaluations.
            requirements: The job requirements.

        Returns:
            RankingResults with ranked candidates.
        """
        # Sort by final score descending
        sorted_evals = sorted(
            evaluations,
            key=lambda e: (
                # Primary: classification (SOLID > MID > HARD_PASS)
                0 if e.classification == CandidateClassification.SOLID
                else 1 if e.classification == CandidateClassification.MID
                else 2,
                # Secondary: final score (descending, so negate)
                -e.final_score,
            )
        )

        # Create ranked list
        ranked = []
        for i, evaluation in enumerate(sorted_evals, 1):
            ranked.append(RankedCandidate(
                rank=i,
                evaluation=evaluation,
            ))

        # Count by classification
        solid_count = sum(1 for r in ranked if r.classification == "SOLID")
        mid_count = sum(1 for r in ranked if r.classification == "MID")
        hard_pass_count = sum(1 for r in ranked if r.classification == "HARD_PASS")

        return RankingResults(
            job_requirements=requirements,
            ranked_candidates=ranked,
            total_evaluated=len(ranked),
            solid_count=solid_count,
            mid_count=mid_count,
            hard_pass_count=hard_pass_count,
        )

    def get_top_candidates(
        self,
        results: RankingResults,
        n: Optional[int] = None,
    ) -> list[RankedCandidate]:
        """
        Get the top N candidates.

        Args:
            results: Ranking results.
            n: Number of candidates. Uses self.top_n if not specified.

        Returns:
            List of top ranked candidates.
        """
        n = n or self.top_n
        return results.ranked_candidates[:n]


class OutputFormatter:
    """Formats ranking results for various output formats."""

    @staticmethod
    def _calculate_years_of_experience(candidate) -> Optional[float]:
        """
        Calculate total years of work experience from candidate's experience list.

        Sums up duration_months from all work experiences. This is the most reliable
        method as LinkedIn provides pre-calculated durations.

        Args:
            candidate: CandidateProfile object.

        Returns:
            Total years as a float (e.g., 5.3), or None if not calculable.
        """
        if not candidate.experiences:
            return None

        total_months = 0
        for exp in candidate.experiences:
            if exp.duration_months and exp.duration_months > 0:
                total_months += exp.duration_months

        if total_months > 0:
            return round(total_months / 12, 1)
        return None

    @staticmethod
    def to_json(results: RankingResults, top_n: Optional[int] = None) -> str:
        """
        Format results as JSON.

        Args:
            results: Ranking results.
            top_n: Limit to top N candidates. None for all.

        Returns:
            JSON string.
        """
        candidates = results.ranked_candidates
        if top_n:
            candidates = candidates[:top_n]

        output = {
            "metadata": {
                "job_title": results.job_requirements.title,
                "generated_at": results.generated_at.isoformat(),
                "total_evaluated": results.total_evaluated,
                "solid_count": results.solid_count,
                "mid_count": results.mid_count,
                "hard_pass_count": results.hard_pass_count,
            },
            "candidates": [
                OutputFormatter._candidate_to_dict(rc) for rc in candidates
            ],
        }

        return json.dumps(output, indent=2, default=str)

    @staticmethod
    def _candidate_to_dict(ranked: RankedCandidate) -> dict:
        """Convert a ranked candidate to dictionary."""
        eval = ranked.evaluation
        candidate = eval.candidate

        # Build past companies list for auditability
        past_companies = []
        if candidate.experiences:
            for exp in candidate.experiences:
                company = exp.company or "Unknown"
                title = exp.title or "Unknown"
                past_companies.append(f"{title} @ {company}")

        # Get graduation year
        grad_year = None
        if candidate.education:
            for edu in candidate.education:
                if edu.end_year:
                    if grad_year is None or edu.end_year < grad_year:
                        grad_year = edu.end_year

        # Get matched company (set by strict company filter)
        matched_company = getattr(candidate, '_matched_company', None)

        return {
            "rank": ranked.rank,
            "name": candidate.full_name,
            "linkedin_url": candidate.linkedin_url,
            "headline": candidate.headline,
            "current_role": f"{candidate.current_title} at {candidate.current_company}",
            "location": candidate.location,
            "years_of_experience": OutputFormatter._calculate_years_of_experience(candidate),
            "grad_year": grad_year,
            "matched_company_filter": matched_company,
            "experience_history": past_companies,
            "is_open_to_work": candidate.is_open_to_work,
            "classification": ranked.classification,
            "final_score": round(eval.final_score, 1),
            "dimension_scores": {
                ds.dimension_name: {
                    "score": ds.raw_score,
                    "weighted": round(ds.weighted_score, 1),
                }
                for ds in eval.dimension_scores
            },
            "logic_gates": {
                gate.gate_name: {
                    "result": gate.result.value,
                    "reason": gate.reason,
                }
                for gate in eval.logic_gates
            },
            "summary": eval.summary,
            "strengths": eval.strengths,
            "concerns": eval.concerns,
        }

    @staticmethod
    def to_csv(results: RankingResults, top_n: Optional[int] = None) -> str:
        """
        Format results as CSV.

        Args:
            results: Ranking results.
            top_n: Limit to top N candidates. None for all.

        Returns:
            CSV string.
        """
        import io

        candidates = results.ranked_candidates
        if top_n:
            candidates = candidates[:top_n]

        output = io.StringIO()
        writer = csv.writer(output)

        # Header
        writer.writerow([
            "Rank",
            "Name",
            "LinkedIn URL",
            "Headline",
            "Current Role",
            "Location",
            "Years of Experience",
            "Grad Year",
            "Matched Company Filter",
            "Experience History",
            "Open to Work",
            "Classification",
            "Final Score",
            "Technical Verification",
            "Employer Verification",
            "Career Trajectory",
            "Code Quality",
            "Education",
            "Summary",
            "Strengths",
            "Concerns",
        ])

        # Data rows
        for rc in candidates:
            eval = rc.evaluation
            c = eval.candidate

            # Get dimension scores
            dim_scores = {ds.dimension_name: ds.raw_score for ds in eval.dimension_scores}

            # Calculate years of experience
            years_exp = OutputFormatter._calculate_years_of_experience(c)

            # Build experience history
            exp_history = []
            if c.experiences:
                for exp in c.experiences:
                    exp_history.append(f"{exp.title or 'Unknown'} @ {exp.company or 'Unknown'}")

            # Get grad year
            grad_year = None
            if c.education:
                for edu in c.education:
                    if edu.end_year:
                        if grad_year is None or edu.end_year < grad_year:
                            grad_year = edu.end_year

            matched_company = getattr(c, '_matched_company', None)

            writer.writerow([
                rc.rank,
                c.full_name,
                c.linkedin_url,
                c.headline or "",
                f"{c.current_title} at {c.current_company}",
                c.location or "",
                years_exp if years_exp is not None else "",
                grad_year or "",
                matched_company or "",
                "; ".join(exp_history),
                "Yes" if c.is_open_to_work else "No",
                rc.classification,
                round(eval.final_score, 1),
                dim_scores.get("Technical Verification Density", ""),
                dim_scores.get("Employer Entity Verification", ""),
                dim_scores.get("Career Trajectory & Depth", ""),
                dim_scores.get("Code & Contribution Quality", ""),
                dim_scores.get("Educational Foundation", ""),
                eval.summary,
                "; ".join(eval.strengths),
                "; ".join(eval.concerns),
            ])

        return output.getvalue()

    @staticmethod
    def to_markdown(results: RankingResults, top_n: Optional[int] = None) -> str:
        """
        Format results as Markdown.

        Args:
            results: Ranking results.
            top_n: Limit to top N candidates. None for all.

        Returns:
            Markdown string.
        """
        candidates = results.ranked_candidates
        if top_n:
            candidates = candidates[:top_n]

        lines = [
            f"# Candidate Ranking Report",
            f"",
            f"**Job Title:** {results.job_requirements.title}",
            f"**Generated:** {results.generated_at.strftime('%Y-%m-%d %H:%M')}",
            f"",
            f"## Summary",
            f"",
            f"- **Total Evaluated:** {results.total_evaluated}",
            f"- **SOLID (80-100):** {results.solid_count}",
            f"- **MID (50-79):** {results.mid_count}",
            f"- **HARD PASS (0-49):** {results.hard_pass_count}",
            f"",
            f"---",
            f"",
            f"## Top Candidates",
            f"",
        ]

        for rc in candidates:
            eval = rc.evaluation
            c = eval.candidate
            years_exp = OutputFormatter._calculate_years_of_experience(c)

            lines.extend([
                f"### #{rc.rank}: {c.full_name}",
                f"",
                f"**Score:** {eval.final_score:.1f}/100 ({rc.classification})",
                f"",
                f"**Current Role:** {c.current_title} at {c.current_company}",
                f"",
                f"**Location:** {c.location or 'Not specified'}",
                f"",
                f"**Years of Experience:** {years_exp if years_exp is not None else 'Not available'}",
                f"",
                f"**LinkedIn:** [{c.linkedin_url}]({c.linkedin_url})",
                f"",
                f"#### Dimension Scores",
                f"",
                f"| Dimension | Score | Weighted |",
                f"|-----------|-------|----------|",
            ])

            for ds in eval.dimension_scores:
                lines.append(f"| {ds.dimension_name} | {ds.raw_score} | {ds.weighted_score:.1f} |")

            lines.extend([
                f"",
                f"#### Assessment",
                f"",
                f"{eval.summary}",
                f"",
            ])

            if eval.strengths:
                lines.append(f"**Strengths:**")
                for s in eval.strengths:
                    lines.append(f"- {s}")
                lines.append("")

            if eval.concerns:
                lines.append(f"**Concerns:**")
                for c in eval.concerns:
                    lines.append(f"- {c}")
                lines.append("")

            # Logic gates that triggered
            triggered_gates = [g for g in eval.logic_gates if g.result.value != "PASS"]
            if triggered_gates:
                lines.append("**Flags:**")
                for g in triggered_gates:
                    lines.append(f"- {g.gate_name}: {g.reason}")
                lines.append("")

            lines.extend(["---", ""])

        return "\n".join(lines)

    @staticmethod
    def to_console(results: RankingResults, top_n: Optional[int] = None) -> str:
        """
        Format results for console output.

        Args:
            results: Ranking results.
            top_n: Limit to top N candidates. None for all.

        Returns:
            Formatted string for console.
        """
        candidates = results.ranked_candidates
        if top_n:
            candidates = candidates[:top_n]

        lines = [
            "=" * 60,
            f"CANDIDATE RANKING: {results.job_requirements.title}",
            "=" * 60,
            f"Total Evaluated: {results.total_evaluated}",
            f"SOLID: {results.solid_count} | MID: {results.mid_count} | HARD PASS: {results.hard_pass_count}",
            "=" * 60,
            "",
        ]

        for rc in candidates:
            eval = rc.evaluation
            c = eval.candidate

            classification_marker = {
                "SOLID": "[***]",
                "MID": "[**]",
                "HARD_PASS": "[X]",
            }

            lines.extend([
                f"#{rc.rank} {classification_marker.get(rc.classification, '')} {c.full_name}",
                f"    Score: {eval.final_score:.1f}/100 ({rc.classification})",
                f"    Role:  {c.current_title} at {c.current_company}",
                f"    URL:   {c.linkedin_url}",
            ])

            if eval.summary:
                # Wrap summary to 70 chars
                summary = eval.summary[:150] + "..." if len(eval.summary) > 150 else eval.summary
                lines.append(f"    {summary}")

            lines.append("")

        return "\n".join(lines)


def save_results(
    results: RankingResults,
    output_dir: str = "output",
    top_n: Optional[int] = None,
    formats: Optional[list[str]] = None,
) -> dict[str, str]:
    """
    Save ranking results to files.

    Args:
        results: Ranking results to save.
        output_dir: Directory to save files in.
        top_n: Limit to top N candidates.
        formats: List of formats to save ("json", "csv", "markdown").
                 Defaults to all formats.

    Returns:
        Dictionary mapping format to file path.
    """
    formats = formats or ["json", "csv", "markdown"]
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    saved_files = {}

    formatter = OutputFormatter()

    if "json" in formats:
        filepath = output_path / f"candidates_{timestamp}.json"
        filepath.write_text(formatter.to_json(results, top_n))
        saved_files["json"] = str(filepath)

    if "csv" in formats:
        filepath = output_path / f"candidates_{timestamp}.csv"
        filepath.write_text(formatter.to_csv(results, top_n))
        saved_files["csv"] = str(filepath)

    if "markdown" in formats:
        filepath = output_path / f"candidates_{timestamp}.md"
        filepath.write_text(formatter.to_markdown(results, top_n))
        saved_files["markdown"] = str(filepath)

    return saved_files

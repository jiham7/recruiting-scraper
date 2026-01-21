# Recruiting Scraper

Automated LinkedIn candidate discovery and ranking system. Given a job description and evaluation rubric, this system:

1. **Parses** the job description to extract requirements
2. **Searches** LinkedIn for matching candidates via Apify
3. **Evaluates** each candidate using the Technical Candidate Evaluation Framework
4. **Ranks** and outputs the top candidates in multiple formats

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables

```bash
export APIFY_API_TOKEN="your-apify-token"
export OPENAI_API_KEY="your-openai-key"  # or ANTHROPIC_API_KEY
```

### 3. Run the Pipeline

```bash
# Full pipeline with live API calls
python main.py --job example_job.md --max-candidates 50 --top 10

# Test mode (no API calls, uses mock data)
python main.py --job example_job.md --mock
```

## Project Structure

```
recruiting-scraper/
├── main.py                 # CLI entry point
├── requirements.txt        # Python dependencies
├── example_job.md          # Sample job description
├── Tech_Evaluation_doc.md  # Evaluation framework reference
├── src/
│   ├── __init__.py
│   ├── config.py          # Configuration and constants
│   ├── models.py          # Data models (dataclasses)
│   ├── job_parser.py      # Job description parser
│   ├── query_builder.py   # LinkedIn search query generator
│   ├── linkedin_scraper.py # Apify LinkedIn scraper client
│   ├── evaluator.py       # Candidate evaluation engine
│   ├── ranker.py          # Ranking and output formatting
│   └── pipeline.py        # Full pipeline orchestration
└── output/                # Generated reports (created on run)
```

## Modules

### Job Parser (`src/job_parser.py`)

Extracts structured requirements from job descriptions:
- Required/preferred skills
- Years of experience
- Seniority levels
- Industries and locations
- Key differentiators

Uses AI (GPT-4 or Claude) for accurate extraction, with rule-based fallback.

### Query Builder (`src/query_builder.py`)

Converts job requirements into optimized LinkedIn search queries:
- Maps skills to job titles
- Translates seniority levels to LinkedIn IDs
- Includes relevant companies by domain
- Generates free-text search queries

### LinkedIn Scraper (`src/linkedin_scraper.py`)

Interfaces with Apify's LinkedIn People Scraper:
- Executes searches with full profile scraping
- Parses raw data into structured `CandidateProfile` objects
- Handles experience, education, and skills extraction

### Evaluator (`src/evaluator.py`)

Implements the Technical Candidate Evaluation Framework:

**Dimensions (weighted scoring):**
1. Technical Verification Density (30%) - Specific, falsifiable metrics
2. Employer Entity Verification (25%) - Company legitimacy
3. Career Trajectory & Depth (25%) - Progression, tenure, specialization
4. Code & Contribution Quality (15%) - GitHub, OSS, technical output
5. Educational Foundation (5%) - Formal credentials

**Logic Gates (auto-fail conditions):**
- Gate 1: Entity Verification Failure
- Gate 2: Experience/Title Mismatch
- Gate 3: Student-Executive Exclusion
- Gate 4: Tutorial Clone Detection
- Gate 5: Skill-Context Mismatch

### Ranker (`src/ranker.py`)

Ranks candidates and formats output:
- Sorts by classification (SOLID > MID > HARD_PASS) then score
- Outputs to JSON, CSV, and Markdown formats
- Console summary for quick review

### Pipeline (`src/pipeline.py`)

Orchestrates the full flow:
```python
from src.pipeline import run_pipeline

results = run_pipeline(
    job_description="...",
    api_keys={"apify": "...", "openai": "..."},
    max_candidates=50,
    top_n=10,
)

for candidate in results.ranked_candidates[:10]:
    print(f"{candidate.rank}. {candidate.name}: {candidate.score}")
```

## Output Formats

### JSON
Complete structured data with all scores, justifications, and metadata.

### CSV
Spreadsheet-friendly format with key metrics per candidate.

### Markdown
Human-readable report with detailed breakdowns per candidate.

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `APIFY_API_TOKEN` | Yes | Apify API token for LinkedIn scraping |
| `OPENAI_API_KEY` | One of these | OpenAI API key for AI evaluation |
| `ANTHROPIC_API_KEY` | One of these | Anthropic API key for AI evaluation |

### LinkedIn Filter Codes

The system uses LinkedIn's internal codes for filtering:

**Seniority Levels:**
- 1: Unpaid, 2: Training, 3: Entry, 4: Senior
- 5: Manager, 6: Director, 7: VP, 8: CxO
- 9: Partner, 10: Owner

**Years of Experience:**
- 1: <1 year, 2: 1-2 years, 3: 3-5 years
- 4: 6-10 years, 5: >10 years

## Example Usage

### Programmatic Usage

```python
from src.config import load_config
from src.pipeline import CandidateDiscoveryPipeline
from openai import OpenAI

# Initialize with AI client
config = load_config()
ai_client = OpenAI()

pipeline = CandidateDiscoveryPipeline(
    config=config,
    ai_client=ai_client,
)

# Run from file
results = pipeline.run_from_file(
    "example_job.md",
    max_candidates=50,
    top_n=10,
)

# Access results
for rc in results.ranked_candidates[:10]:
    print(f"#{rc.rank} {rc.name}")
    print(f"   Score: {rc.score:.1f} ({rc.classification})")
    print(f"   {rc.evaluation.summary}")
```

### CLI Usage

```bash
# Basic usage
python main.py --job example_job.md

# Custom options
python main.py \
    --job example_job.md \
    --max-candidates 100 \
    --top 20 \
    --output-dir reports \
    --format json markdown

# Quiet mode (no progress output)
python main.py --job example_job.md --quiet

# Test mode (mock data, no API calls)
python main.py --job example_job.md --mock
```

## Evaluation Framework

The system implements the Technical Candidate Evaluation Framework v3.0:

### Scoring (0-100 scale)

| Classification | Score Range | Action |
|---------------|-------------|--------|
| SOLID | 80-100 | Priority outreach, fast-track to interviews |
| MID | 50-79 | Hold for appropriate roles, may need verification |
| HARD PASS | 0-49 | Auto-reject, high risk of synthetic credentials |

### Synthetic Profile Detection

The system detects common patterns:
- **Tutorial Clone Developer**: GitHub with only tutorial repos
- **Agency Shell CTO**: Self-appointed exec at 1-person company
- **Metric Hallucinator**: Claims scale at unverifiable entity
- **Buzzword Stuffer**: Enterprise tech claims for simple projects
- **Student Executive**: Senior title while enrolled full-time

## License

Internal use only.

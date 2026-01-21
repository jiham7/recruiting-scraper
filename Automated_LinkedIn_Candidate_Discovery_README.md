# Automated LinkedIn Candidate Discovery  
**MVP – Research & Architecture README**

## 1. Objective

The objective of this system is to **automatically discover LinkedIn candidate profiles through deep searches** when given a job description, using a programmatic API.

This system is **not responsible for determining the “best” candidates**.  
It is responsible for:
- Executing deep LinkedIn-style searches
- Returning a large, relevant pool of candidate profiles
- Providing consistent, automated inputs to a downstream ranking/matching system

---

## 2. Scope

### In Scope
- Automated LinkedIn people search
- Filtering by:
  - Job titles (current / past)
  - Companies (current / past)
  - Locations
  - Schools
  - Seniority levels
  - Years of experience
  - Industries and functions
- Pagination and large result set extraction
- Full LinkedIn profile scraping
- Deduplication and basic post-filtering

### Out of Scope
- Candidate scoring or ranking
- Determining “best fit”
- Outreach or ATS workflows
- Cross-platform identity resolution (GitHub, X, etc.)

---

## 3. Selected Search API

### Apify – LinkedIn People Scraper Actor

- **Actor ID:** `M2FMdjRVeF1HPGFcc`
- **Documentation:**  
  https://console.apify.com/actors/M2FMdjRVeF1HPGFcc/information/latest/readme

This API is used **only for candidate discovery and data extraction**.

---

## 4. Why Apify Meets Our Requirements

### 4.1 Automated Deep Search

The Apify LinkedIn Scraper supports:
- Keyword-based searches via `searchQuery`
- Structured filters similar to LinkedIn Recruiter:
  - current / past job titles
  - current / past companies
  - locations
  - schools
  - seniority levels
  - years of experience
  - industries and functions

This allows fully automated, repeatable deep searches.

---

### 4.2 Large Result Set Extraction

- Supports pagination across search results
- Configurable parameters:
  - `startPage`
  - `takePages`
  - `maxItems`
- Optional **automatic query segmentation** to exceed LinkedIn’s typical ~2,500-result limit by splitting searches across:
  - regions
  - experience levels
  - countries
  - industries

This enables extraction of **thousands to tens of thousands of candidate profiles per role**, when needed.

---

### 4.3 Full Profile Scraping

Using:

```json
"profileScraperMode": "Full"
```

The Actor:
- Opens each discovered profile
- Scrapes full profile details (experience, roles, education, skills, summary)
- Produces richer raw data for downstream evaluation

This is required because headline-only data is insufficient for quality matching.

---

### 4.4 Deduplication and Post-Filtering

The Actor supports:
- Deduplication across runs via MongoDB
- Post-filtering using MongoDB queries or aggregations

This allows:
- Preventing duplicate candidates across jobs
- Enforcing hard requirements after data collection

---

## 5. Current Usage Pattern

### Python Example

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_API_TOKEN>")

run_input = {
    "profileScraperMode": "Full",
    "searchQuery": None,
    "maxItems": 20,
    "locations": None,
    "currentCompanies": None,
    "pastCompanies": None,
    "schools": None,
    "currentJobTitles": None,
    "pastJobTitles": None,
    "yearsOfExperienceIds": None,
    "yearsAtCurrentCompanyIds": None,
    "seniorityLevelIds": None,
    "functionIds": None,
    "industryIds": None,
    "startPage": 1
}

run = client.actor("M2FMdjRVeF1HPGFcc").call(run_input=run_input)

for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item)
```

---

## 6. Intended System Flow (High Level)

1. Job Description Intake  
2. Search Configuration  
3. Automated LinkedIn Search  
4. Full Profile Extraction  
5. Downstream Handoff to Ranking System

---

## 7. Guarantees

- Automated, repeatable LinkedIn candidate discovery  
- Large and diverse candidate pools  
- Rich raw profile data  
- Clear separation between search and ranking logic  

---

## 8. Known Limitations

- Data quality depends on LinkedIn public profile completeness  
- Search relevance depends on JD → query translation  
- Scraping-based API (research/educational use)  
- No built-in ranking logic  

---

## 9. Decision Summary

Apify LinkedIn Scraper is sufficient for automated deep LinkedIn searches and candidate discovery.  
No additional LinkedIn search APIs are required for the MVP.

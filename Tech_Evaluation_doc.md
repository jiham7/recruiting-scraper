# ***TECHNICAL CANDIDATE EVALUATION FRAMEWORK***

---

## **WHAT'S NEW IN VERSION 3.0:**

- Forensic Entity Resolution (FER) integration for employer verification
- GitHub/Code contribution analysis replacing social footprint requirements
- "Tutorial Clone" detection for repository fabrication
- Agency Shell / Consultancy masking identification
- Revenue-to-Footprint Logic Gates for metric validation
- Technical stack depth scoring (not just tool mentions)
- Open Source contribution weighting system
- **REMOVED:** Social/digital footprint penalties (technical candidates exempt)

---

## **PREREQUISITE: CONTEXTUAL VERIFICATION SEARCH**

⚠️ **CRITICAL STEP:** BEFORE ASSIGNING SCORES, PERFORM TARGETED VERIFICATION TO DISTINGUISH BETWEEN AUTHENTIC TECHNICAL ACHIEVEMENT AND SYNTHETIC CREDENTIALS.

**SEARCH FOR:**

1. **ENTITY VERIFICATION:**
    - Does the employer exist as a legal entity or just a GitHub organization?
    - LinkedIn Company Insights: Employee count, funding, actual team members
    - Crunchbase/PitchBook: Funding history, valuation, investor quality
    - Domain age (Whois): Was the company website created AFTER the candidate's claimed start date?
2. **TECHNICAL FOOTPRINT:**
    - GitHub profile: Commit history patterns, contribution graphs, repository ownership vs. forks
    - Stack Overflow: Reputation score, answer quality, domain expertise
    - Open source contributions: Merged PRs to recognized projects
    - Technical blog posts, conference talks (recorded), published papers
3. **METRIC PLAUSIBILITY:**
    - IF claimed scale (users, transactions, revenue) exceeds what's verifiable for the entity → Flag
    - Cross-reference "scaled to 10M users" against SimilarWeb, app store rankings, or press coverage

**WHY:** To detect the "Tutorial Clone" developer who lists a Netflix clone as "Lead Engineer at StreamFlix Inc." or the "Agency Shell" engineer who self-appoints as "CTO" of their freelance LLC.

---

# **SECTION 1: LOGIC GATES (AUTO-DISQUALIFY RULES)**

These rules override the weighted scoring system and create immediate rejections or score penalties. They protect against the highest-risk synthetic candidate profiles.

---

## **GATE 1: ENTITY VERIFICATION FAILURE**

```
IF (Employer_Website_Creation_Date > Candidate_Claimed_Start_Date)
   OR (LinkedIn_Employee_Count == 1 AND Title IN ["CTO", "VP Engineering", "Head of Engineering"])
   OR (Crunchbase_Listing == FALSE AND Claimed_Scale > $10M revenue OR >1M users)
→ FLAG_CRITICAL_ANOMALY (Manual Review Required)
```

**Rationale:** The "Agency Shell" pattern (Samarits variant) applies equally to technical candidates. A developer who forms "Quantum Code Labs LLC" to bill Upwork hours but claims "CTO leading a team of 10 engineers" is fabricating corporate structure. If claimed metrics exceed what's verifiable for a 1-person entity, the candidate is hallucinating scale.

---

## **GATE 2: EXPERIENCE/TITLE MISMATCH**

```
IF (Title IN ["Principal", "Staff", "Architect", "VP Eng", "CTO"])
   AND (Total_Technical_Experience < 6 years)
→ AUTO-FAIL
```

**Rationale:** Senior technical titles (Principal, Staff, Architect) require 8-12+ years of progressive experience. A candidate claiming "Chief Architect" with 4 years experience is either at a company with extreme title inflation or misrepresenting their level.

**Exception:** If candidate has verifiable contributions to major open-source projects (Kubernetes, React, PostgreSQL core) OR founded a venture-backed company, flag for human review rather than auto-fail.

---

## **GATE 3: STUDENT-EXECUTIVE EXCLUSION**

```
IF (Education_Status == 'Currently Enrolled' OR Graduation_Date < 18_months_ago)
   AND (Title IN ["Senior", "Lead", "Principal", "Staff", "Architect", "Head", "VP", "CTO"])
→ DOWNGRADE_TITLE_TO_JUNIOR and DEDUCT 25 POINTS
```

**Rationale:** The "Student Executive" pattern (Guerra variant). A full-time student cannot legitimately function as a "Senior Engineer" or "Lead Developer" at a funded, operating company. These titles imply 50-60 hour weeks and technical leadership that's incompatible with coursework. Reclassify as intern/junior contributor.

---

## **GATE 4: TUTORIAL CLONE DETECTION**

```
IF (GitHub_Repo MATCHES common_tutorial_patterns)
   AND (Commit_History == Single_Large_Commit OR Fork_Without_Modification)
   AND (Listed_As_Professional_Experience)
→ DEDUCT 30 POINTS and FLAG_FABRICATION
```

**Common Tutorial Patterns:**
- "Netflix Clone," "Spotify Clone," "Uber Clone," "Twitter Clone"
- Repository name matches popular YouTube tutorial titles
- README contains tutorial attribution but resume omits it
- Single massive initial commit (copy-paste from tutorial)

**Rationale:** The "Project as Company" pattern (Beaty variant, technical). A developer lists a tutorial-following exercise as professional experience at a fictional company. The TFA must verify if "StreamFlix Inc." exists as a legal entity or just a GitHub repo.

---

## **GATE 5: SKILL-CONTEXT MISMATCH**

```
IF (Resume_Skills INCLUDE ["Kubernetes", "Terraform", "Kafka", "Distributed Systems"])
   AND (Employer_Context == "Static Website" OR "Landing Page" OR "WordPress Site")
→ FLAG_BUZZWORD_STUFFING
```

**Rationale:** The "Buzzword Stuffer" pattern (Rugely variant, technical). A candidate lists "Kubernetes" and "microservices" but their only verifiable project is a static marketing site for a local bakery. The complexity of claimed tools must match the complexity of the actual work context.

---

# **SECTION 2: WEIGHTED SCORING SYSTEM (0-100 SCALE)**

Each candidate receives a LEVEL score from 0-100 based on five weighted dimensions specifically calibrated for technical roles.

## **2.1 DIMENSION WEIGHTS OVERVIEW**

| **DIMENSION** | **WEIGHT** | **RATIONALE** |
| --- | --- | --- |
| 1. Technical Verification Density | **30%** | Primary differentiator; specific technical achievements are falsifiable high-cost signals |
| 2. Employer Entity Verification | **25%** | Company legitimacy as proxy for actual engineering rigor and team environment |
| 3. Career Trajectory & Depth | **25%** | Technical progression, specialization depth, tenure stability |
| 4. Code & Contribution Quality | **15%** | GitHub, open source, Stack Overflow — verifiable technical output |
| 5. Educational Foundation | **5%** | Formal credentials matter less for technical roles with strong portfolios |

**Note:** Social/Digital Footprint is **NOT** a scoring dimension for technical candidates. Engineers are not penalized for lack of Twitter presence, LinkedIn activity, or conference speaking. Technical output speaks for itself.

---

## **DIMENSION 1: TECHNICAL VERIFICATION DENSITY (30%)**

**Definition:** Frequency and quality of specific, falsifiable technical metrics per role description. Count all scale indicators, performance improvements, system specifications, and quantifiable outcomes.

**High-Cost Signals (Difficult to Fake):**
- Specific scale: "Reduced latency from 800ms to 120ms" (can be reference-checked)
- System specifications: "Managed 50TB Postgres cluster across 12 nodes"
- Team metrics: "Led team of 6 engineers shipping bi-weekly releases"
- Business impact: "Feature increased conversion by 23%, generating $2.1M ARR"
- Comparative rankings: "Top 1% contributor to internal codebase by commit volume"

**Low-Cost Signals (Easy to Fake):**
- Vague improvements: "Improved performance," "enhanced scalability"
- Buzzword lists: "Worked with AI, ML, blockchain, cloud"
- Undefined scale: "Large-scale systems," "enterprise applications"
- Self-assessed expertise: "Expert in," "Mastered"

**Scoring Rubric (0-100):**

| **SCORE** | **CRITERIA** |
| --- | --- |
| 0-20 | No metrics. Vague claims: "built features," "improved systems," "worked on infrastructure" |
| 21-40 | 1-2 metrics across entire resume, may lack technical context |
| 41-60 | 3-4 metrics with moderate specificity (percentages, user counts, basic scale) |
| 61-80 | 5-6 metrics including latency/throughput numbers, team sizes, system specifications |
| 81-100 | 7+ metrics with before/after comparisons, business impact correlation, specific technical benchmarks |

**Advanced: Technical Plausibility Check**

High-quality candidates provide enough data to verify plausibility:
- *"Reduced API response time from 2s to 200ms"* — 10x improvement is aggressive but achievable
- *"Scaled to handle 1M requests/second"* — Verify if employer's traffic supports this claim
- *"99.99% uptime SLA"* — Four 9s requires sophisticated infrastructure; verify employer capability

**Red Flag:** If a candidate at a 5-person startup claims "scaled to 100M users" but the company has no press coverage, app store presence, or SimilarWeb traffic, the metric is fabricated.

---

## **DIMENSION 2: EMPLOYER ENTITY VERIFICATION (25%)**

**Definition:** Verification that claimed employers are legitimate entities with actual engineering teams, not shell companies, freelance LLCs, or student projects.

**Verification Checklist:**

| **CHECK** | **PASS** | **FAIL** |
| --- | --- | --- |
| Legal Entity | Registered LLC/Corp in OpenCorporates | No registration found |
| LinkedIn Presence | 10+ employees, engineering team visible | 0-1 employees (self only) |
| Funding/Revenue | Crunchbase profile, Series A+, or profitable | No funding data, no revenue evidence |
| Domain Age | Website predates candidate start date | Domain created after claimed tenure |
| Engineering Team | Multiple engineers on LinkedIn with same employer | Candidate is only engineer listed |
| Press/Product | Verifiable product in market, press mentions | No product evidence, no coverage |

| Check | Pass | Fail |
| --- | --- | --- |
| Legal Entity | Registered LLC/Corp in OpenCorporates | No registration found |
| LinkedIn Presence | 10+ employees, engineering team visible | 0-1 employees (self only) |
| Funding/Revenue | Crunchbase profile, Series A+, or profitable | No funding data, no revenue evidence |
| Domain Age | Website predates candidate start date | Domain created after claimed tenure |
| Engineering Team | Multiple engineers on LinkedIn with same employer | Candidate is only engineer listed |
| Press/Product | Verifiable product in market, press mentions | No product evidence, no coverage |

**Entity Classification & Scoring:**

| **TIER** | **CHARACTERISTICS** | **SCORE RANGE** |
| --- | --- | --- |
| **TOP SHELF (90-100)** | Unicorn ($1B+), 200+ employees, Tier-1 investors, established engineering brand (Coinbase, Fireblocks, Stripe, Meta, Google) | 90-100 |
| **SOLID (70-89)** | Series B/C ($50M-1B), 50-200 employees, recognized technical product, engineering blog/OSS contributions | 70-89 |
| **MID (50-69)** | Series A ($10-50M), 10-50 employees, shipped product with users, verifiable engineering team | 50-69 |
| **PASS (25-49)** | Seed stage (<$10M), 5-10 employees, early product, limited verification available | 25-49 |
| **HARD PASS (0-24)** | Unverifiable: No Crunchbase, 0-1 employees, no product evidence, potential shell entity | 0-24 |

**Shell Entity Detection (Auto-Penalty):**

```
IF (Title == "CTO" OR "Founder" OR "Head of Engineering")
   AND (LinkedIn_Employees == 1)
   AND (No_External_Engineers_Verifiable)
→ CLASSIFY_AS_FREELANCE_SOLE_PROPRIETOR
→ SCORE_CAP: 30/100 for this dimension
```

**Rationale:** The "Agency Shell" pattern. A developer forms "Quantum Code Labs" to invoice freelance work but lists "CTO of Quantum Code Labs" with fabricated team references.

---

## **DIMENSION 3: CAREER TRAJECTORY & DEPTH (25%)**

**Definition:** Composite assessment of technical career progression, specialization depth, and tenure stability. Calculated as sum of 4 sub-dimensions (max 46 points), normalized to 0-100.

### *SUB-DIMENSION 3A: TECHNICAL PROGRESSION (MAX 12 POINTS)*

*Analyze the progression of technical scope and complexity over time.*

| **CLASSIFICATION** | **POINTS** | **PATTERN** |
| --- | --- | --- |
| **TOP SHELF** | 12 | Junior → Mid → Senior → Staff → Principal/Architect. Increasing system scope. |
| ON POINT | 12 | IC → Tech Lead → Engineering Manager → Director. Clear management transition. |
| **SOLID** | 10 | Deep expertise progression within single domain (Security, ML, Infrastructure) |
| MID | 6 | Lateral moves at same level (Senior at Co. A → Senior at Co. B) |
| HUSTLING BACKWARDS | 0-4 | Moving to smaller scope without founding rationale (Staff → Mid-level) |

### *SUB-DIMENSION 3B: TENURE STABILITY (MAX 11 POINTS)*

*Risk assessment based on average tenure in last 3 technical roles.*

| **CLASSIFICATION** | **AVG TENURE** | **POINTS** |
| --- | --- | --- |
| TOP SHELF | >3 years | 11 |
| **SOLID** | 1.5-3 years | 8 |
| MID | 1-1.5 years | 4 |
| PASS | <1 year | 0 |

**Conditional Override:** If tenure <1.5 years but Technical Verification Density ≥81/100, upgrade to 4 pts minimum (fast shippers acceptable for project work).

### *SUB-DIMENSION 3C: TECHNICAL SPECIALIZATION (MAX 8 POINTS)*

*Measures depth of mastery vs. technology tourism.*

| **CLASSIFICATION** | **POINTS** | **PATTERN** |
| --- | --- | --- |
| **Deep Specialist** | 8 | 5+ years in consistent technical domain (backend systems, ML/AI, security, infrastructure) |
| **Strategic Pivot** | 5 | One coherent transition (frontend → fullstack, or TradFi systems → crypto infrastructure) |
| **Generalist** | 3 | Broad exposure, jack-of-all-trades, competent but not deep |
| **Tourist** | 0 | Erratic jumps: iOS → DevOps → ML → Blockchain, <18 months each |

### *SUB-DIMENSION 3D: TECHNICAL REPUTATION (MAX 15 POINTS)*

*Verifiable technical standing in the engineering community.*

**Note:** This measures *technical* reputation, not social media presence. Engineers are NOT penalized for lack of Twitter/LinkedIn activity.

| **CLASSIFICATION** | **POINTS** | **CRITERIA** |
| --- | --- | --- |
| **Core Contributor** | 15 | Maintainer/significant contributor to major OSS projects; published papers; invited technical talks at top conferences (StrangeLoop, QCon, KubeCon) |
| **Recognized Builder** | 10 | Popular OSS projects (1000+ stars), technical blog with engineering depth, Stack Overflow 10k+ rep |
| **Solid Operator** | 5 | Clean GitHub with consistent contributions, some OSS involvement, peer recommendations |
| **Unknown** | 0 | No verifiable technical footprint (acceptable if other dimensions strong) |

**IMPORTANT:** Score of 0 here is NOT a penalty. Many excellent engineers operate in private codebases and don't maintain public profiles. Only assign 0 if expecting a "technical thought leader" role and none exists.

### *COMPOSITE CALCULATION:*

```
Career Vector:      ___ / 12
Tenure Stability:   ___ / 11
Specialization:     ___ / 8
Technical Reputation: ___ / 15
TOTAL:              ___ / 46

DIMENSION 3 SCORE = (TOTAL / 46) × 100
```

---

## **DIMENSION 4: CODE & CONTRIBUTION QUALITY (15%)**

**Definition:** Direct assessment of verifiable technical output through code repositories, open source contributions, and technical community participation.

**Scoring Rubric (0-100):**

| **SCORE** | **CRITERIA** |
| --- | --- |
| 0-20 | No GitHub/GitLab profile; no verifiable code samples; claims technical skills with zero evidence |
| 21-40 | GitHub exists but sparse: tutorial repos, forks without modification, inactive >12 months |
| 41-60 | Active GitHub with personal projects showing real complexity; some original work; Stack Overflow participation |
| 61-80 | Consistent contributions; merged PRs to recognized projects; technical writing; clean code architecture visible |
| 81-100 | Major OSS maintainer; significant contributions to well-known projects; high Stack Overflow reputation; published technical work |

**Tutorial Clone Penalty:**
If >50% of GitHub repos are tutorial clones, bootcamp projects, or unmodified forks → Cap score at 30/100

**Contribution Quality Signals:**

| **HIGH SIGNAL** | **LOW SIGNAL** |
| --- | --- |
| Merged PRs to established projects | Forked repos with zero commits |
| Original architecture decisions visible | Copy-paste from tutorials |
| Meaningful code review participation | Empty commit histories |
| Documentation contributions | "Star farming" (starring 1000s of repos) |
| Issue triage on popular projects | Only personal toy projects |

---

## **DIMENSION 5: EDUCATIONAL FOUNDATION (5%)**

**Definition:** Formal educational credentials, weighted lower for technical roles where portfolio and experience dominate.

**Scoring Rubric (0-100):**

| **SCORE** | **CRITERIA** |
| --- | --- |
| 0-30 | No degree; bootcamp only (<6 months); unrelated field |
| 31-50 | Associate's degree; bootcamp + 2+ years proven experience; self-taught with strong portfolio |
| 51-70 | Bachelor's in CS/Engineering from accredited university |
| 71-85 | Bachelor's from top-50 CS program; or Master's in relevant field |
| 86-100 | PhD in relevant field; MIT/Stanford/CMU CS; or Bachelor's + significant research publications |

**Override Conditions:**
- If candidate has 8+ years at Tier-1 companies with strong verification density → Education weight drops to 2%
- If candidate maintains major OSS project or has significant research contributions → Can substitute for formal degree

---

# **SECTION 3: SCORING CALCULATOR**

Calculate the LEVEL score by scoring each dimension 0-100, then multiplying by weight and summing.

| **DIMENSION** | **WEIGHT** | **SCORE (0-100)** | **WEIGHTED SCORE** |
| --- | --- | --- | --- |
| 1. Technical Verification Density | 30% | ___ |  ***× 0.30 =***  |
| 2. Employer Entity Verification | 25% | ___ |  ***× 0.25 =***  |
| 3. Career Trajectory & Depth | 25% | ___ |  ***× 0.25 =***  |
| 4. Code & Contribution Quality | 15% | ___ |  ***× 0.15 =***  |
| 5. Educational Foundation | 5% | ___ |  ***× 0.05 =***  |
| **LEVEL** | **100%** |  | **= ___/100** |

**Apply Logic Gates:**
- Gate 1 (Entity Failure) triggered? → FLAG_CRITICAL, require manual review
- Gate 2 (Title Mismatch) triggered? → AUTO-FAIL
- Gate 3 (Student-Executive) triggered? → DEDUCT 25 points, downgrade title
- Gate 4 (Tutorial Clone) triggered? → DEDUCT 30 points, flag fabrication
- Gate 5 (Skill Mismatch) triggered? → FLAG_BUZZWORD_STUFFING, deduct 15 points

---

## **3.1 CLASSIFICATION SYSTEM**

| **LEVEL RANGE** | **CLASSIFICATION** | **ACTION** |
| --- | --- | --- |
| **80-100** | **SOLID** | Immediate priority outreach. Fast-track to technical interviews. High placement probability. |
| **50-79** | **MID** | Hold for appropriate roles. May need additional verification. Consider for mid-level positions. |
| **0-49** | **HARD PASS** | auto-reject or archive. High risk of synthetic credentials. Do not present to clients. |

---

# **SECTION 4: DETAILED EXAMPLE SCORING**

## **EXAMPLE A: SOLID TECHNICAL CANDIDATE**

**Profile:** Senior Backend Engineer, 7 years experience. Stripe (3 years) → Coinbase (2.5 years) → Current: Staff Engineer at Alchemy. UC Berkeley CS.

| **DIMENSION** | **SCORE** | **JUSTIFICATION** |
| --- | --- | --- |
| Technical Verification (30%) | **92** | "Reduced payment processing latency from 450ms to 85ms"; "Scaled API to handle 50K req/sec"; "Led team of 4 engineers, shipped 12 features in 18 months"; "99.95% uptime on critical payment rails" |
| Entity Verification (25%) | **98** | All Tier-1 employers. Stripe ($95B), Coinbase ($15B), Alchemy ($10B). Verified on LinkedIn with engineering teams. |
| Career Trajectory (25%) | **87** | Career Vector: 12/12 (Mid → Senior → Staff track). Stability: 11/11 (avg 2.75 years). Specialization: 8/8 (consistent backend/payments). Reputation: 9/15 (some OSS contributions, no major projects). Total: 40/46 = 87 |
| Code Quality (15%) | **75** | Active GitHub with infrastructure projects. Merged PRs to golang/go. Clean architecture. No major OSS maintainership. |
| Education (5%) | **80** | UC Berkeley CS (top-10 program) |

**LEVEL:** (92×0.30) + (98×0.25) + (87×0.25) + (75×0.15) + (80×0.05) = **89.1**

**Logic Gates:** All PASS

**Classification: SOLID — Fast-track to client interviews**

---

## **EXAMPLE B: MID TECHNICAL CANDIDATE (SYNTHETIC PROFILE)**

**Profile:** "CTO & Co-Founder" at "NexGen AI Labs" (2 years). Claims "scaled platform to 5M users" and "managed team of 15 engineers." 3 years total experience. Bootcamp graduate.

**LEVEL:** (15×0.30) + (8×0.25) + (13×0.25) + (18×0.15) + (25×0.05) = **13.7**

**Logic Gates:**
- Gate 1: **TRIGGERED** — Entity verification failure (domain age, LinkedIn employee count)
- Gate 2: **TRIGGERED** — CTO title with 3 years experience
- Gate 4: **TRIGGERED** — Tutorial clone detection (>50% repos are tutorials)

**Classification: MID — AUTO-REJECT**

**Detected Patterns:**
1. ✗ Agency Shell (self-appointed CTO of 1-person "company")
2. ✗ Metric Hallucination ("5M users" at unverifiable entity)
3. ✗ Tutorial Clone Fabrication (bootcamp repos listed as professional work)
4. ✗ Title Inflation (CTO with 3 years experience)

---

# **SECTION 5: IMPLEMENTATION NOTES**

## **5.1 TECHNICAL ROLES VS. NON-TECHNICAL EVALUATION**

This rubric is specifically calibrated for technical candidates:
- **NO PENALTY** for lack of social media presence (Twitter, LinkedIn activity)
- **NO PENALTY** for lack of conference speaking or podcast appearances
- **EMPHASIS** on code quality, technical metrics, and verifiable system achievements
- **ENTITY VERIFICATION** focuses on engineering team legitimacy, not marketing presence

## **5.2 THE "SYNTHETIC ENGINEER" TAXONOMY**

Based on forensic research, technical synthetic candidates manifest in these patterns:

| **PATTERN** | **DETECTION METHOD** |
| --- | --- |
| **Tutorial Clone Developer** | GitHub analysis: single commits, tutorial naming, fork-only activity |
| **Agency Shell CTO** | Entity verification: LinkedIn 1 employee, self-appointed executive title |
| **Metric Hallucinator** | Revenue-to-footprint analysis: claims $10M+ at unverifiable entity |
| **Buzzword Stuffer** | Skill-context mismatch: "Kubernetes" for static WordPress site |
| **Student Executive** | Timeline analysis: "Lead Engineer" while enrolled full-time |

## **5.3 VERIFICATION RESOURCES**

| **RESOURCE** | **USE CASE** |
| --- | --- |
| LinkedIn Company Insights | Employee count, engineering team visibility |
| Crunchbase / PitchBook | Funding, valuation, investor quality |
| OpenCorporates | Legal entity registration verification |
| Whois Domain Lookup | Website creation date vs. claimed tenure |
| GitHub / GitLab | Code quality, contribution patterns, repo authenticity |
| Stack Overflow | Technical reputation, answer quality |
| SimilarWeb / App Annie | Traffic verification for scale claims |

---
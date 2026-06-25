# Spec Sheet 1: Product Requirements Document (PRD)
## Biotech & SWE Entry-Level Job Tracker

---

## 1. Overview

**Product Name:** BioTech & SWE Job Feed Tracker  
**Type:** Automated cloud-hosted job aggregation pipeline  
**Primary Output:** Auto-updating Google Sheet of entry-level job postings  
**Target User:** Early-career candidates seeking SWE, Data Engineering, Backend, Full Stack, and Biotech/Pharma software roles

---

## 2. Problem Statement

Entry-level job seekers targeting the biotech/pharma software space must manually check dozens of company career pages daily. ATS platforms like Greenhouse and Lever expose public APIs that make this trackable at scale — but no lightweight, free, continuously-updating tool exists to aggregate these into one organized spreadsheet.

---

## 3. Goals

- Aggregate new entry-level postings automatically from public ATS APIs
- Cover companies with SWE AND biotech/pharma/health software roles
- Keep a live, deduplicated Google Sheet updated on each run
- Run entirely on free-tier cloud infrastructure
- Require minimal maintenance once deployed

---

## 4. Non-Goals

- No keyword filtering or alerting (log everything)
- No job application tracking or status management
- No auth-gated ATS APIs (Workday, iCIMS) in v1
- No UI/dashboard — spreadsheet is the interface
- No resume or profile features

---

## 5. Target Job Categories

| Category | Example Titles to Match |
|---|---|
| Software Engineering | SWE, Software Engineer, Software Developer |
| Data Engineering | Data Engineer, Analytics Engineer, Data Platform |
| Backend | Backend Engineer, API Engineer, Infrastructure |
| Full Stack | Full Stack Engineer, Web Engineer |
| Biotech/Pharma SWE | Computational Biology Engineer, Bioinformatics SWE, Scientific Software Engineer |

**Seniority Filter:** Entry-level only. Flag postings with titles or descriptions containing: `entry`, `junior`, `associate`, `new grad`, `early career`, `0-2 years`, `I` (as level). Postings that do not indicate seniority should still be logged (do not exclude).

---

## 6. ATS Platforms — Priority Order

| Priority | ATS | Public API | Biotech Coverage |
|---|---|---|---|
| 1 | **Greenhouse** | Yes — `boards.greenhouse.io/v1/boards/{company}/jobs` | Strong (Genentech, Moderna, Recursion, etc.) |
| 2 | **Lever** | Yes — `api.lever.co/v0/postings/{company}?mode=json` | Moderate (Benchling, Color Health, etc.) |
| 3 | **Ashby** | Yes — `api.ashbyhq.com/posting-api/job-board/{company}` | Growing (newer biotech startups) |

**Out of Scope for v1:** Workday, iCIMS, SmartRecruiters, BambooHR (no public unauthenticated APIs)

---

## 7. Company List Strategy

- Maintain a config file (`companies.yaml`) with a list of `{company_slug, ats_platform}` pairs
- Seed the initial list with ~100–200 companies known to use Greenhouse/Lever/Ashby and have biotech or SWE hiring
- Allow manual additions to config without code changes
- Focus on: biotech unicorns, pharma tech arms, health-tech, research software firms, and pure SWE companies hiring new grads

---

## 8. Google Sheets Schema

| Column | Field | Notes |
|---|---|---|
| A | Job ID | Unique ID from ATS (used for dedup) |
| B | Company | Company name |
| C | Title | Job title |
| D | Category | SWE / DE / Backend / Full Stack / Biotech SWE |
| E | Location | City, State or Remote |
| F | Remote? | Yes / No / Hybrid |
| G | Posted Date | Date first seen |
| H | Last Updated | Date row was last refreshed |
| I | ATS Platform | Greenhouse / Lever / Ashby |
| J | Apply URL | Direct link to job posting |
| K | Status | Active / Closed |

---

## 9. Update Behavior

- **New posting:** Insert new row
- **Changed posting** (title, location, status): Update existing row, refresh "Last Updated" timestamp
- **Closed/removed posting:** Mark Status = "Closed" (do not delete row)
- **Deduplication key:** Job ID + ATS Platform

---

## 10. Run Schedule

- **Frequency:** Every 6 hours (4x daily)
- **Trigger:** Scheduled cloud cron (e.g., GitHub Actions cron or Google Cloud Scheduler)
- **Expected runtime per run:** < 5 minutes for ~150 companies

---

## 11. Free Tier Infrastructure

| Component | Tool | Free Tier Limit |
|---|---|---|
| Scheduler + Runner | GitHub Actions | 2,000 min/month (ample) |
| Secrets management | GitHub Secrets | Free |
| Google Sheets output | Google Sheets API | Free |
| Auth | Google Service Account | Free |
| Code hosting | GitHub repo | Free |

---

## 12. Success Metrics

- New postings appear in Google Sheet within 6 hours of being posted to ATS
- Zero duplicate rows for the same job ID
- Closed jobs correctly marked rather than orphaned
- System runs without intervention for 30+ days

---

*Version 1.0 — Entry-Level Biotech & SWE Job Tracker PRD*
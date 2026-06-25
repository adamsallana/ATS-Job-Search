# Spec Sheet 3: Implementation & Launch Plan
## Biotech & SWE Job Tracker — Build Roadmap

---

## 1. Overview

This document covers the phased build plan, setup checklist, seed company list, known limitations, and future expansion options for the Job Tracker system.

---

## 2. Phased Build Plan

### Phase 0 — Setup (Day 1, ~2 hours)
- [ ] Create GitHub repository (private)
- [ ] Create Google Cloud project, enable Sheets API
- [ ] Create Google Service Account, download JSON credentials
- [ ] Create target Google Sheet, add header row, share with service account
- [ ] Add `GOOGLE_SERVICE_ACCOUNT_JSON` and `GOOGLE_SHEET_ID` to GitHub Secrets
- [ ] Create initial `companies.yaml` with ~20 seed companies to test

---

### Phase 1 — Core Pipeline (Days 2–4, ~8 hours dev)

**Milestone:** Script runs locally and populates the Google Sheet from Greenhouse

Tasks:
- [ ] Build `greenhouse.py` fetcher — fetch + parse jobs for a given slug
- [ ] Build `normalizer.py` — map raw responses to `JobRecord` dataclass
- [ ] Build `categorizer.py` — title → category classifier
- [ ] Build `sheets.py` — auth, load existing rows, upsert logic
- [ ] Build `main.py` — orchestrate fetchers → normalize → upsert loop
- [ ] Test end-to-end with 5 Greenhouse companies

**Acceptance criteria:**
- New jobs appear in Google Sheet within 1 run
- Re-running does not create duplicates
- Closed job rows reflect `Status = Closed`

---

### Phase 2 — Add Lever + Ashby (Days 5–6, ~4 hours dev)

Tasks:
- [ ] Build `lever.py` fetcher
- [ ] Build `ashby.py` fetcher
- [ ] Extend `companies.yaml` to include Lever and Ashby companies
- [ ] Test all 3 ATS platforms in a single run
- [ ] Validate dedup across platforms (same company on two platforms shouldn't collide)

---

### Phase 3 — Cloud Deployment (Day 7, ~2 hours)

Tasks:
- [ ] Add `.github/workflows/run_tracker.yml` with 6-hour cron
- [ ] Push to GitHub, trigger first manual run via `workflow_dispatch`
- [ ] Verify run completes without errors in Actions log
- [ ] Confirm Google Sheet updates post-run
- [ ] Schedule is live — no further action needed

---

### Phase 4 — Company List Expansion (Week 2, ongoing)

Tasks:
- [ ] Expand `companies.yaml` to 100–200 companies
- [ ] Prioritize biotech/pharma companies known to use Greenhouse/Lever
- [ ] Add general SWE companies with strong new grad pipelines
- [ ] Validate each slug against the ATS API before adding to config

---

## 3. Seed Company List — Starters

### Greenhouse Companies (Biotech / Pharma SWE Focus)

| Company | Slug | Notes |
|---|---|---|
| Genentech | `genentech` | Roche subsidiary, heavy SWE |
| Moderna | `modernatx` | mRNA, strong tech org |
| Recursion Pharmaceuticals | `recursion` | AI-driven drug discovery |
| Sana Biotechnology | `sanabio` | Gene therapy |
| Relay Therapeutics | `relaytx` | Computational biology |
| Insitro | `insitro` | ML + drug discovery |
| Tempus | `tempus` | Genomic data / oncology |
| Flatiron Health | `flatiron` | Oncology SaaS |
| Devoted Health | `devoted` | Health-tech |
| Nuna | `nuna` | Healthcare data |

### Lever Companies (Biotech / Health Tech)

| Company | Slug | Notes |
|---|---|---|
| Benchling | `benchling` | Lab data platform |
| Color Health | `color` | Genomics + preventive care |
| Omada Health | `omada` | Digital health |
| Cityblock Health | `cityblock` | Community health |
| Quartet Health | `quartethealth` | Mental health platform |

### Ashby Companies (Emerging Biotech)

| Company | Slug | Notes |
|---|---|---|
| Notable Health | `notablehealth` | AI healthcare automation |
| Vial | `vial` | Clinical trials SaaS |

### General SWE / New Grad Pipelines (Greenhouse)

| Company | Slug | Notes |
|---|---|---|
| Notion | `notion` | Productivity SaaS |
| Figma | `figma` | Design platform |
| Asana | `asana` | Project management |
| Airtable | `airtable` | No-code platform |
| Brex | `brex` | Fintech |

> **Tip:** To find a company's ATS slug, visit their careers page. If URL contains `greenhouse.io/boards/{slug}` or `jobs.lever.co/{slug}`, that's the slug to use.

---

## 4. Google Sheet Setup Instructions

1. Create a new Google Sheet named: `Entry-Level Job Tracker`
2. On Row 1, create these exact headers (column A through K):

```
Job ID | Company | Title | Category | Location | Remote? | Posted Date | Last Updated | ATS Platform | Apply URL | Status
```

3. Format suggestions:
   - Freeze Row 1 (header)
   - Add filter on Row 1 (Data → Create a filter)
   - Color-code Column K: green = Active, gray = Closed (can be done via conditional formatting)
   - Column J (Apply URL): format as hyperlinks

4. Share the sheet with the service account email (Editor access)
   - Service account email format: `job-tracker@your-project.iam.gserviceaccount.com`

---

## 5. Known Limitations

| Limitation | Impact | Workaround |
|---|---|---|
| Only covers companies in `companies.yaml` | New companies won't auto-appear | Manually add new slugs to config |
| Public ATS APIs only | Misses companies on Workday, iCIMS, etc. (~40% of large employers) | v2 could add scraping for those |
| No seniority guarantee | Some non-entry postings may appear | Filter Google Sheet by title keyword |
| Ashby API coverage is newer | Fewer companies documented | Growing rapidly; expand list over time |
| Lever slug sometimes differs from company name | 404s on unknown slugs | Validate slugs manually before adding |
| Google Sheets has 10M cell limit | Won't be hit for years at this scale | Non-issue for v1 |
| GitHub Actions free tier = 2,000 min/month | ~4 runs/day × ~3 min/run = ~360 min/month | Well within free tier |

---

## 6. Maintenance Guide

### Adding a new company
1. Open `config/companies.yaml`
2. Find the company's ATS slug from their careers page URL
3. Add entry:
   ```yaml
   - slug: newcompany
     name: New Company Inc.
     ats: greenhouse
   ```
4. Push to GitHub — picked up on next cron run

### A company changed ATS platforms
1. Update the `ats` field in `companies.yaml`
2. Old rows will be marked `Closed` on next run (job IDs won't match new platform)
3. New rows will be added from the new platform

### Debugging a failed run
1. Go to GitHub → Actions tab → find failed run
2. Expand logs to see which company/ATS caused the error
3. If it's a bad slug: remove or fix in `companies.yaml`
4. If it's a Sheets auth error: re-download service account key and re-add GitHub Secret

---

## 7. Future Expansion (v2 Ideas)

| Feature | Complexity | Value |
|---|---|---|
| Add Workday scraping (no public API) | High | Unlocks 100s more companies |
| Slack/email digest of new postings since last check | Low | Nice daily summary |
| Keyword filtering (e.g., only Python/Rust roles) | Low | Reduce noise |
| Seniority confidence score | Medium | Better entry-level filtering |
| Track application status per row | Low | Turns sheet into full tracker |
| Auto-discover companies via LinkedIn or Crunchbase | High | Expand beyond known list |
| Dashboard (Streamlit or Retool) | Medium | Richer search/filter UI |

---

## 8. Time & Cost Summary

| Item | Estimate |
|---|---|
| Total dev time to v1 launch | ~14–16 hours |
| Ongoing maintenance | < 1 hour/month |
| Monthly cloud cost | **$0** (all free tier) |
| API costs | **$0** (all public, unauthenticated) |

---

*Version 1.0 — Implementation & Launch Plan*
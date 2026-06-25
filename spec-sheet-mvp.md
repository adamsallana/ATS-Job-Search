# Spec Sheet — MVP: Biotech & SWE Job Tracker
## Minimum Viable Product for Demo & Initial Launch

---

## 1. MVP Scope — What's Included

### Core Feature
- **One-shot Python script** that fetches entry-level jobs from Greenhouse API
- **Writes results to a local CSV** (easy to share, no Google Sheets API setup needed)
- **Supports ~15 seed companies** (biotech + SWE focus)
- **Manual trigger** — runs locally via `python main.py` or GitHub Actions button

### Supported ATS
- **Greenhouse only** (largest biotech + SWE coverage)
- Lever and Ashby deferred to Phase 2

### Job Record Fields (Minimal)
| Field | Required? | Notes |
|---|---|---|
| Job ID | Yes | Unique ID from Greenhouse |
| Company | Yes | Company name |
| Title | Yes | Job title |
| Location | Yes | City, State or Remote |
| Posted Date | Yes | When posted to ATS |
| Apply URL | Yes | Direct link to job |
| Category | No | SWE / DE / Biotech SWE (manual classification) |

---

## 2. MVP Non-Goals

- **No Google Sheets API integration** — too much auth setup for MVP
- **No scheduled runs (cron)** — manual trigger only; GitHub Actions optional
- **No deduplication logic** — accept duplicates across runs for now
- **No status tracking (Active/Closed)** — static snapshots only
- **No update detection** — re-run = re-fetch everything
- **No web UI/dashboard** — CSV is the interface

---

## 3. MVP Tech Stack

| Component | Choice | Why |
|---|---|---|
| Language | Python 3.9+ | Simple, fast to write |
| HTTP Client | `requests` | Lightweight, no dependencies |
| Config | `companies.yaml` | Human-readable, easy to edit |
| Output | CSV (local) | No auth, no API, spreadsheet-ready |
| Scheduler | Manual / GitHub Actions button | No cron complexity |

**Total dependencies:** `requests`, `pyyaml` (that's it)

---

## 4. MVP Demo Walkthrough

### Setup (5 min)
```bash
# Clone repo
git clone <your-repo>
cd job-tracker

# Install deps
pip install -r requirements.txt

# Create config with 5 test companies
# config/companies.yaml:
# companies:
#   - slug: genentech
#     ats: greenhouse
#   - slug: modernatx
#     ats: greenhouse
#   (+ 3 more)
```

### Run (2 min)
```bash
python main.py
```

### Output
File: `jobs_output.csv`

```csv
job_id,company,title,location,posted_date,apply_url
gh_job_123456,Genentech,Software Engineer - Computational Biology,San Francisco CA,2024-06-20,https://genentech.greenhouse.io/jobs/...
gh_job_123457,Moderna,Backend Engineer - Platform,Cambridge MA,2024-06-19,https://modernatx.greenhouse.io/jobs/...
gh_job_123458,Genentech,Data Engineer - ML Pipeline,South San Francisco CA,2024-06-18,https://genentech.greenhouse.io/jobs/...
...
```

### In Spreadsheet App (2 min)
1. Open CSV in Google Sheets, Excel, or Numbers
2. **Optional:** Copy-paste into permanent Google Sheet
3. Review newly discovered jobs
4. Manually mark interesting ones

---

## 5. MVP File Structure

```
job-tracker/
├── main.py                 # Orchestrator
├── ats/
│   └── greenhouse.py       # Greenhouse API client
├── config/
│   └── companies.yaml      # Seed company list
├── requirements.txt        # Python dependencies
├── jobs_output.csv         # Generated on each run
└── README.md               # How to run
```

---

## 6. MVP Code Skeleton

### `main.py`
```python
import yaml
import csv
from ats.greenhouse import fetch_greenhouse_jobs

def main():
    # 1. Load companies.yaml
    with open("config/companies.yaml") as f:
        config = yaml.safe_load(f)
    
    # 2. Fetch jobs from each company
    all_jobs = []
    for company in config['companies']:
        jobs = fetch_greenhouse_jobs(company['slug'])
        all_jobs.extend(jobs)
    
    # 3. Write to CSV
    with open("jobs_output.csv", "w", newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['job_id', 'company', 'title', 'location', 'posted_date', 'apply_url'])
        writer.writeheader()
        writer.writerows(all_jobs)
    
    print(f"✓ Wrote {len(all_jobs)} jobs to jobs_output.csv")

if __name__ == '__main__':
    main()
```

### `ats/greenhouse.py`
```python
import requests

def fetch_greenhouse_jobs(company_slug):
    """Fetch all jobs for a company from Greenhouse public API."""
    url = f"https://boards.greenhouse.io/v1/boards/{company_slug}/jobs"
    resp = requests.get(url, params={'content': 'true'})
    resp.raise_for_status()
    
    jobs = []
    for job in resp.json()['jobs']:
        jobs.append({
            'job_id': f"gh_{job['id']}",
            'company': job['offices'][0]['name'] if job['offices'] else 'Unknown',  # Extract company from office
            'title': job['title'],
            'location': ', '.join([o['name'] for o in job['offices']]) if job['offices'] else 'Remote',
            'posted_date': job['published_at'][:10],
            'apply_url': job['absolute_url']
        })
    return jobs
```

### `config/companies.yaml`
```yaml
companies:
  - slug: genentech
    ats: greenhouse
  - slug: modernatx
    ats: greenhouse
  - slug: recursion
    ats: greenhouse
  - slug: sana
    ats: greenhouse
  - slug: flatiron
    ats: greenhouse
  # + 10 more biotech/SWE companies
```

---

## 7. MVP Acceptance Criteria

- [ ] Script runs end-to-end without errors
- [ ] CSV contains ≥30 jobs from 5 test companies
- [ ] Each job has all 6 required fields populated
- [ ] Apply URLs are clickable in spreadsheet app
- [ ] Can be run repeatedly (no auth failures)
- [ ] README provides clear "How to Run" instructions
- [ ] Takes < 30 seconds to complete for 15 companies

---

## 8. MVP Launch Checklist

### Pre-Launch (Dev)
- [ ] Create GitHub repo (public or private)
- [ ] Write code per skeleton above
- [ ] Test locally with 5 Greenhouse companies
- [ ] Generate sample CSV output
- [ ] Document in README.md

### Demo Day
- [ ] Run script live in terminal
- [ ] Show CSV output in Google Sheets
- [ ] Explain "Next: Add Lever, Schedule, Scale"
- [ ] Show `companies.yaml` for easy expansion

### Post-MVP (Phase 2)
- [ ] Add Lever + Ashby support
- [ ] Implement Google Sheets API integration
- [ ] Add GitHub Actions cron scheduler
- [ ] Expand company list to 50–100

---

## 9. MVP Timeline

| Phase | Tasks | Estimate |
|---|---|---|
| **Day 1** | Skeleton code, test 1 company | 2 hours |
| **Day 2** | Add 15 companies, polish CSV output | 2 hours |
| **Day 3** | README, demo, launch | 1 hour |
| **Total** | MVP complete | **5 hours** |

---

## 10. Why This MVP Works

| Reason | Benefit |
|---|---|
| **No external auth** | No Google Sheets API key headaches |
| **CSV output** | Works in any spreadsheet app, easy to share |
| **Single ATS (Greenhouse)** | Largest biotech coverage, simplest API |
| **Manual trigger** | No GitHub Actions expertise needed |
| **Expandable config** | Add companies without code changes |
| **Clear Phase 2 path** | Upgrade to Sheets, schedule, scale—proven design |

---

*MVP Spec Sheet — Ready to build!*

# Job Tracker — MVP

Automated aggregator of entry-level Biotech & SWE job postings from public ATS APIs.

**Current scope:** Greenhouse only | 5 seed companies | CSV output | Manual trigger

---

## Setup (First Time Only)

### 1. Clone & Install

```bash
# Clone the repo (or unzip if downloaded)
git clone <your-repo-url>
cd lab-job-search

# Create Python virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify Setup

```bash
python -c "import requests; import yaml; print('✅ All dependencies installed')"
```

---

## Run

```bash
python main.py
```

**Output:**
- `jobs_output.csv` — new file created in repo root with all jobs fetched

---

## Next Steps

### View Results
1. Open `jobs_output.csv` in:
   - Google Sheets (File → Open → Upload `jobs_output.csv`)
   - Excel / Numbers
   - Any spreadsheet app

2. Copy columns and paste into a permanent Google Sheet for tracking

### Add More Companies
1. Open `config/companies.yaml`
2. Find company's Greenhouse slug from their careers page URL
   - Example: `https://boards.greenhouse.io/genentech/jobs` → slug is `genentech`
3. Add new line:
   ```yaml
   - slug: newcompany
     name: New Company Inc.
     ats: greenhouse
   ```
4. Re-run: `python main.py`

### Troubleshooting

| Problem | Solution |
|---|---|
| `ModuleNotFoundError: No module named 'requests'` | Activate venv: `source venv/bin/activate` (macOS/Linux) or `venv\Scripts\activate` (Windows), then `pip install -r requirements.txt` |
| `FileNotFoundError: config/companies.yaml` | Ensure you're in repo root when running `python main.py` |
| `✗ Error: Failed to fetch genentech` | Company slug may be incorrect; verify in their Greenhouse URL, or company may not use Greenhouse |
| CSV has 0 jobs | Check that company slugs are correct; try running with just `genentech` to verify API works |

---

## Architecture

```
main.py                    # Entry point — load config, orchestrate fetchers
├── config/companies.yaml  # List of companies to check
├── ats/greenhouse.py      # Greenhouse API client
└── jobs_output.csv        # Generated output (created on each run)
```

---

## File Structure

```
job-tracker/
├── main.py                 # Orchestrator script
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── config/
│   └── companies.yaml     # Company list
├── ats/
│   ├── __init__.py
│   └── greenhouse.py      # Greenhouse API client
└── jobs_output.csv        # Generated on each run (ignore in git)
```

---

## Next Phase (Not MVP)

- [ ] Add Lever + Ashby API support
- [ ] Google Sheets API integration (live updates instead of CSV)
- [ ] GitHub Actions scheduler (automatic 6-hour runs)
- [ ] Deduplication logic
- [ ] Status tracking (Active/Closed)

---

## Requirements

- Python 3.9+
- `requests` (HTTP client)
- `pyyaml` (YAML config parsing)

---

**Ready to test!** Run `python main.py` and check `jobs_output.csv`.

# Job Tracker

Automated aggregator of entry-level Biotech & SWE job postings from public ATS APIs.

**Current scope:** Greenhouse first | CSV output plus optional Google Sheets sync | Manual trigger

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

### 3. Configure Google Sheets sync

Set these environment variables before running the spreadsheet workflow:

- `GOOGLE_SERVICE_ACCOUNT_JSON` - either the raw service account JSON or a path to a JSON file
- `GOOGLE_SHEET_ID` - the target Google Sheet ID
- `GOOGLE_SHEET_NAME` - optional; defaults to the first tab in the sheet

In Google Sheets, create a tab with this header row in row 1:

`Job ID | Company | Title | Category | Location | Remote? | Posted Date | Last Updated | ATS Platform | Apply URL | Status`

---

## Run

```bash
python main.py
```

**Output:**
- `jobs_output.csv` — new file created in repo root with all jobs fetched
- If Google Sheets env vars are present, the same run also overwrites the target sheet with the latest rows

## How To Test The Spreadsheet Workflow

### Local test
1. Create a Google Sheet and copy its sheet ID from the URL.
2. Share the sheet with the service account email.
3. Set `GOOGLE_SERVICE_ACCOUNT_JSON` and `GOOGLE_SHEET_ID` in your terminal.
4. Optionally set `MAX_JOBS=50` for a quick smoke test.
5. Run `python main.py`.
6. Open the sheet and confirm the header row plus job rows were written.

### GitHub Actions test
1. Push the repo to GitHub.
2. Go to the `Actions` tab.
3. Run the `Run Job Tracker` workflow with `workflow_dispatch`.
4. Confirm the job finishes successfully and the sheet updates.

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
| Google Sheets sync fails with auth error | Re-check the service account JSON secret and confirm the sheet is shared with the service account email |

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
- [x] Google Sheets API integration for spreadsheet sync
- [ ] GitHub Actions scheduler (automatic 6-hour runs)
- [ ] Deduplication logic
- [ ] Status tracking (Active/Closed)

---

## Requirements

- Python 3.9+
- `requests` (HTTP client)
- `pyyaml` (YAML config parsing)
- `google-api-python-client` and `google-auth` for spreadsheet sync

---

**Ready to test!** Run `python main.py` and check `jobs_output.csv`.

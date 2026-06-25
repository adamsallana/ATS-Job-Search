┌─────────────────────────────────────────────────────────────┐
│                     GitHub Actions (Cron)                   │
│              Runs every 6 hours — free tier                 │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                     Python Runner Script                    │
│  1. Load companies.yaml                                     │
│  2. For each company → call ATS API                         │
│  3. Parse & normalize job records                           │
│  4. Compare against existing Sheet rows                     │
│  5. Write new / update changed rows                         │
└──────────┬────────────────────────────────────┬─────────────┘
           │                                    │
           ▼                                    ▼
┌──────────────────────┐            ┌────────────────────────┐
│   ATS Public APIs    │            │    Google Sheets API   │
│  - Greenhouse        │            │  (Service Account auth)│
│  - Lever             │            │  Live updating sheet   │
│  - Ashby             │            └────────────────────────┘
└──────────────────────┘
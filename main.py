import csv
import os

import yaml
from ats.greenhouse import fetch_greenhouse_jobs
from sheets import build_sheet_row, should_use_google_sheets, write_jobs_to_google_sheet

CSV_FIELDNAMES = ['job_id', 'company', 'title', 'location', 'posted_date', 'apply_url']


def build_csv_row(job):
    return {field: job.get(field, '') for field in CSV_FIELDNAMES}


def limit_jobs(jobs):
    max_jobs_raw = os.getenv('MAX_JOBS', '').strip()
    if not max_jobs_raw:
        return jobs

    try:
        max_jobs = int(max_jobs_raw)
    except ValueError:
        print(f"⚠️  Ignoring invalid MAX_JOBS value: {max_jobs_raw}")
        return jobs

    if max_jobs < 0:
        return jobs

    limited_jobs = jobs[:max_jobs]
    print(f"✂️  Capped output to {len(limited_jobs)} jobs via MAX_JOBS")
    return limited_jobs

def main():
    """Main entry point for job tracker."""
    print("🔍 Starting job tracker...")
    
    # 1. Load companies.yaml
    try:
        with open("config/companies.yaml") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print("❌ Error: config/companies.yaml not found")
        return
    
    companies = config.get('companies', [])
    print(f"📋 Loaded {len(companies)} companies")
    
    # 2. Fetch jobs from each company
    all_jobs = []
    for idx, company in enumerate(companies, 1):
        slug = company.get('slug')
        name = company.get('name', slug or 'Unknown')
        ats = company.get('ats', 'greenhouse')
        
        try:
            print(f"  [{idx}/{len(companies)}] Fetching {slug}...")
            if ats == 'greenhouse':
                jobs = fetch_greenhouse_jobs(slug, name)
                all_jobs.extend(jobs)
                print(f"    ✓ Found {len(jobs)} jobs")
            else:
                print(f"    - Skipping unsupported ATS: {ats}")
        except Exception as e:
            print(f"    ✗ Error: {e}")

    all_jobs = limit_jobs(all_jobs)
    
    # 3. Write to CSV
    if all_jobs:
        with open("jobs_output.csv", "w", newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            writer.writeheader()
            writer.writerows(build_csv_row(job) for job in all_jobs)
        print(f"\n✅ Wrote {len(all_jobs)} jobs to jobs_output.csv")

        if should_use_google_sheets():
            sheet_rows = [build_sheet_row(job) for job in all_jobs]
            write_jobs_to_google_sheet(sheet_rows)
            print("✅ Updated Google Sheet")
        else:
            print("ℹ️  Google Sheets not configured; skipped spreadsheet sync")
    else:
        print("\n⚠️  No jobs found")

if __name__ == '__main__':
    main()

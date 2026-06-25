import csv
import os
import re

import yaml
from ats.greenhouse import fetch_greenhouse_jobs
from sheets import build_sheet_row, should_use_google_sheets, write_jobs_to_google_sheet

CSV_FIELDNAMES = ['job_id', 'company', 'title', 'location', 'posted_date', 'apply_url']
TITLE_KEYWORDS = [
    'backend',
    'full stack',
    'full-stack',
    'developer',
    'software',
    'data',
    'engineer',
    'platform',
    'infrastructure',
    'api',
    'web',
    'frontend',
    'front end',
    'mobile',
    'cloud',
    'ml',
    'machine learning',
    'ai',
    'devops',
    'systems',
]


def build_csv_row(job):
    return {field: job.get(field, '') for field in CSV_FIELDNAMES}


def title_matches_keywords(title):
    normalized_title = title.lower()
    return any(re.search(rf'\b{re.escape(keyword)}\b', normalized_title) for keyword in TITLE_KEYWORDS)


def filter_jobs_by_title(jobs):
    matched_jobs = []
    skipped_jobs = 0

    for job in jobs:
        title = job.get('title', '')
        if title_matches_keywords(title):
            matched_jobs.append(job)
        else:
            skipped_jobs += 1

    print(f"🔎 Title filter kept {len(matched_jobs)} jobs and skipped {skipped_jobs} jobs")
    return matched_jobs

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

    all_jobs = filter_jobs_by_title(all_jobs)
    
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

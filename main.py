import yaml
import csv
from ats.greenhouse import fetch_greenhouse_jobs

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
        ats = company.get('ats', 'greenhouse')
        
        try:
            print(f"  [{idx}/{len(companies)}] Fetching {slug}...")
            if ats == 'greenhouse':
                jobs = fetch_greenhouse_jobs(slug)
                all_jobs.extend(jobs)
                print(f"    ✓ Found {len(jobs)} jobs")
        except Exception as e:
            print(f"    ✗ Error: {e}")
    
    # 3. Write to CSV
    if all_jobs:
        fieldnames = ['job_id', 'company', 'title', 'location', 'posted_date', 'apply_url']
        with open("jobs_output.csv", "w", newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(all_jobs)
        print(f"\n✅ Wrote {len(all_jobs)} jobs to jobs_output.csv")
    else:
        print("\n⚠️  No jobs found")

if __name__ == '__main__':
    main()

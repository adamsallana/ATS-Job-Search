"""Greenhouse API client for fetching public job postings."""

import requests
from typing import Dict, List, Optional

GREENHOUSE_BASE_URL = "https://boards.greenhouse.io/v1/boards"

def fetch_greenhouse_jobs(company_slug: str, company_name: Optional[str] = None) -> List[Dict]:
    """
    Fetch all jobs for a company from Greenhouse public API.
    
    Args:
        company_slug: Company identifier from Greenhouse careers URL (e.g., 'genentech')
        company_name: Optional display name for the company
    
    Returns:
        List of job records with fields: job_id, company, title, location, posted_date, apply_url
    
    Raises:
        requests.HTTPError: If API request fails
    """
    url = f"{GREENHOUSE_BASE_URL}/{company_slug}/jobs"
    params = {'content': 'true'}
    
    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to fetch {company_slug}: {e}")
    
    jobs = []
    try:
        data = resp.json()
        for job in data.get('jobs', []):
            # Extract location from offices
            locations = []
            if job.get('offices'):
                locations = [o.get('name', 'Remote') for o in job['offices']]
            location = ', '.join(locations) if locations else 'Remote'
            
            # Build job record
            job_record = {
                'job_id': f"gh_{job['id']}",
                'company': company_name or company_slug.replace('-', ' ').title(),
                'title': job.get('title', 'Unknown'),
                'location': location,
                'posted_date': job.get('published_at', '')[:10] if job.get('published_at') else 'Unknown',
                'apply_url': job.get('absolute_url', '')
            }
            jobs.append(job_record)
    except (ValueError, KeyError) as e:
        raise Exception(f"Failed to parse {company_slug} response: {e}")
    
    return jobs

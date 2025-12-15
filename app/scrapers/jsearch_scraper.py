# app/scrapers/jsearch_scraper.py
import requests
import os
from datetime import datetime, timedelta

def scrape_jobs_recent(keyword="Field Service", days=1, visa_required=False):
    """
    Fetch recent jobs using JSearch API.
    
    Args:
        keyword (str): Search query.
        days (int): Only return jobs posted in the last X days.
        visa_required (bool): If True, return only jobs that mention visa support.
        
    Returns:
        list of dict: Filtered job listings.
    """

    url = "https://jsearch.p.rapidapi.com/search"

    params = {
        "query": keyword,
        "num_pages": 2,     # ~40–60 jobs
    }

    API_KEY = os.getenv("JSEARCH_API_KEY")
    if not API_KEY:
        raise ValueError("❌ Missing JSEARCH_API_KEY environment variable!")

    headers = {
        "X-RapidAPI-Key": API_KEY,
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    response = requests.get(url, headers=headers, params=params)

    # Handle unexpected responses
    if response.status_code != 200:
        raise RuntimeError(f"API Error: {response.status_code} - {response.text}")

    data = response.json().get("data", [])
    results = []

    cutoff_date = datetime.utcnow() - timedelta(days=days)
    visa_keywords = ["visa", "h1b", "h-1b", "sponsorship", "opt", "cpt"]

    for job in data:
        ts = job.get("job_posted_at_timestamp")
        if not ts:
            continue

        posted_date = datetime.fromtimestamp(ts)

        # Filter by posting date
        if posted_date < cutoff_date:
            continue

        description = job.get("job_description", "").lower()

        # Visa sponsorship filter
        if visa_required and not any(v in description for v in visa_keywords):
            continue

        results.append({
            "title": job.get("job_title"),
            "company": job.get("employer_name"),
            "location": job.get("job_city") or job.get("job_country") or "Remote",
            "url": job.get("job_apply_link"),
            "description": job.get("job_description"),
            "posted_date": posted_date.isoformat(),
            "source": "jsearch"
        })

    return results
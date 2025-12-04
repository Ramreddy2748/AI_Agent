import requests
import os
from datetime import datetime, timedelta

def scrape_jobs_recent(field="Field Service", days=1, visa_required=False):
    """
    Scrape jobs from JSearch API with filters:
    - keyword search
    - posted within X days
    - visa sponsorship filter
    """

    url = "https://jsearch.p.rapidapi.com/search"
    query = {
        "query": field,
        "page": "1",
        "num_pages": "2"
    }

    headers = {
        "X-RapidAPI-Key": os.getenv("JSEARCH_API_KEY"),
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }

    res = requests.get(url, headers=headers, params=query)
    data = res.json().get("data", [])

    filtered_jobs = []

    for item in data:
        posted_ts = item.get("job_posted_at_timestamp")
        if not posted_ts:
            continue

        posted_date = datetime.fromtimestamp(posted_ts)

        # filter by days
        if posted_date < datetime.utcnow() - timedelta(days=days):
            continue

        description = item.get("job_description", "").lower()

        # visa filter
        if visa_required:
            if not any(v in description for v in ["visa", "h1b", "sponsorship", "h-1b", "opt", "cpt"]):
                continue

        filtered_jobs.append({
            "title": item.get("job_title"),
            "company": item.get("employer_name"),
            "location": item.get("job_city", "N/A"),
            "url": item.get("job_apply_link"),
            "description": description,
            "posted_timestamp": posted_ts,
            "source": "jsearch"
        })

    return filtered_jobs
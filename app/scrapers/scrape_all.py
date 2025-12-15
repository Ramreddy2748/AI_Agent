import json
from .company_scraper import scrape_company_careers

def scrape_all_us_careers():
    """Scrapes ALL career pages listed in JSON file (sync version)."""

    with open("app/data/carrers.json", "r") as f:
        urls = json.load(f)

    all_jobs = []

    for url in urls:
        print(f"[SYNC] Scraping {url}")
        try:
            jobs = scrape_company_careers(url)
            all_jobs.extend(jobs)
        except Exception as e:
            print("[ERROR]", e)

    unique = {job["title"] + job["url"]: job for job in all_jobs}
    return list(unique.values())
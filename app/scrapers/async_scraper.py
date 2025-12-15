import aiohttp
import asyncio
import json
from .discover import discover_career_page
from .company_scraper import scrape_company_careers

HEADERS = {"User-Agent": "Mozilla/5.0"}

async def scrape_company_async(domain):
    """Async discover + sync scrape (thread offload)."""

    career_url = discover_career_page(domain)
    if not career_url:
        return []

    print(f"[ASYNC] Scraping: {career_url}")

    # run sync scraper in thread pool
    loop = asyncio.get_event_loop()
    jobs = await loop.run_in_executor(None, scrape_company_careers, career_url)
    return jobs


async def scrape_all_us_async():
    """Scrape all companies concurrently."""

    with open("app/data/carrers.json") as f:
        urls = json.load(f)

    domains = [
        u.replace("https://", "").replace("http://", "").split("/")[0]
        for u in urls
    ]

    tasks = [scrape_company_async(domain) for domain in domains]
    results = await asyncio.gather(*tasks)

    # flatten
    all_jobs = []
    for job_list in results:
        all_jobs.extend(job_list)

    unique = {job["title"] + job["url"]: job for job in all_jobs}
    return list(unique.values())
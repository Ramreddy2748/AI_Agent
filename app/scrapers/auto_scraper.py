from .discover import discover_career_page
from .company_scraper import scrape_company_careers

def scrape_company_auto(domain: str):
    """Automatically discovers and scrapes a company's career page."""
    
    career_url = discover_career_page(domain)

    if not career_url:
        return {
            "career_url": None,
            "count": 0,
            "jobs": []
        }

    jobs = scrape_company_careers(career_url)

    return {
        "career_url": career_url,
        "count": len(jobs),
        "jobs": jobs
    }
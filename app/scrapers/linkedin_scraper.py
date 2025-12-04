import requests
from bs4 import BeautifulSoup

def scrape_linkedin_jobs():
    url = "https://www.linkedin.com/jobs/search/?keywords=Field%20Service"
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(response.text, "html.parser")

    jobs = []
    for item in soup.select(".base-card"):
        title = item.select_one(".base-search-card__title")
        company = item.select_one(".base-search-card__subtitle")
        location = item.select_one(".job-search-card__location")
        link = item.select_one("a")["href"]

        jobs.append({
            "title": title.text.strip() if title else "",
            "company": company.text.strip() if company else "",
            "location": location.text.strip() if location else "",
            "url": link,
            "source": "linkedin"
        })
    return jobs
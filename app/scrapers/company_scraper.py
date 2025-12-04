import requests
from bs4 import BeautifulSoup

def scrape_company(url):
    res = requests.get(url, headers={"User-Agent": "Mozilla/5.0"})
    soup = BeautifulSoup(res.text, "html.parser")

    jobs = []
    for job in soup.find_all("a"):
        link = job.get("href", "")
        if "job" in link.lower() or "careers" in link.lower():
            jobs.append({
                "title": job.text.strip(),
                "url": link if link.startswith("http") else url + link,
                "source": url
            })
    return jobs
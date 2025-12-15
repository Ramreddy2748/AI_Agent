# app/scrapers/company_scraper.py
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import time

HEADERS = {"User-Agent": "Mozilla/5.0"}


# ----------------------------------------------------
# Extract company name from URL
# ----------------------------------------------------
def extract_company_name(url):
    domain = url.split("//")[-1].split("/")[0]
    clean = domain.replace("www.", "").split(".")[0]
    return clean.capitalize()


# ----------------------------------------------------
# Deep Scrape Job Details (job URL)
# ----------------------------------------------------
def extract_job_details(job_url):
    """
    Extracts deeper info from each job page.
    Returns:
      - description
      - location
    """
    try:
        res = requests.get(job_url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        text = soup.get_text(" ", strip=True)

        # Description (trimmed)
        description = text[:1200] if text else ""

        # Location pattern (improved)
        location = "Unknown"
        loc_match = re.search(
            r"(Remote|United States|USA|U\.S\.A\.|[A-Z][a-z]+,\s?[A-Z]{2})",
            text,
        )
        if loc_match:
            location = loc_match.group(1)

        return {
            "description": description,
            "location": location,
        }

    except Exception as e:
        print(f"[WARN] Error reading job page: {job_url} -> {e}")
        return {"description": "", "location": "Unknown"}


# ----------------------------------------------------
# MAIN SCRAPER — Jobright-Level Universal Scraper
# ----------------------------------------------------
def scrape_company_careers(url):
    """
    Universal career page scraper (static HTML-based).
    Looks for job titles inside <a> tags and deep-scrapes job pages.
    """

    company = extract_company_name(url)
    jobs = []

    print(f"\n[INFO] Scraping career page: {url}")

    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")

        all_links = soup.find_all("a", href=True)

        for a in all_links:
            raw_title = a.get_text(strip=True)
            href = a["href"]

            # Filter out empty titles or junk text
            if not raw_title or len(raw_title.split()) < 2:
                continue

            # More accurate job title detection
            JOB_KEYWORDS = [
                "engineer", "developer", "intern", "scientist",
                "manager", "lead", "analyst", "specialist",
                "technician", "designer", "architect", "research"
            ]

            if not any(k in raw_title.lower() for k in JOB_KEYWORDS):
                continue

            # Build correct job URL
            job_url = href if href.startswith("http") else urljoin(url, href)

            # Avoid scraping navigation links
            if any(skip in job_url.lower() for skip in ["#","javascript","mailto", "linkedin.com", "indeed.com"]):
                continue

            # Deep scrape job details
            details = extract_job_details(job_url)

            # Create job object
            jobs.append({
                "title": raw_title,
                "company": company,
                "location": details["location"],
                "url": job_url,
                "description": details["description"],
                "source": "company"
            })

            time.sleep(0.2)  # polite delay

        # Deduplicate by title+url
        unique_jobs = {job["title"] + job["url"]: job for job in jobs}

        print(f"[SUCCESS] Found {len(unique_jobs)} jobs for {company}")
        return list(unique_jobs.values())

    except Exception as e:
        print(f"[ERROR] Could not scrape {url} -> {e}")
        return []
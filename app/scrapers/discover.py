import requests
import json
from urllib.parse import urljoin

HEADERS = {"User-Agent": "Mozilla/5.0"}

def discover_career_page(domain: str):
    """
    Automatically discovers the most likely career page
    for a given company domain.
    """
    
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    base_url = f"https://{domain}"

    with open("/Users/ramreddy/Documents/AI_AGENT/app/data/pattern.json") as f:
        patterns = json.load(f)

    candidate_urls = [urljoin(base_url, pattern) for pattern in patterns]
    best_pages = []

    for url in candidate_urls:
        try:
            res = requests.get(url, headers=HEADERS, timeout=6)
            html = res.text.lower()

            # Heuristic improvements:
            if res.status_code == 200:
                if "job" in html or "career" in html or "openings" in html:
                    best_pages.append(url)

        except Exception:
            continue

    if best_pages:
        return best_pages[0]  # best guess

    return None
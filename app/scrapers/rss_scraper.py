import feedparser

def scrape_rss(url):
    feed = feedparser.parse(url)
    jobs = []
    for entry in feed.entries:
        jobs.append({
            "title": entry.title,
            "url": entry.link,
            "description": getattr(entry, "summary", ""),
            "source": url
        })
    return jobs
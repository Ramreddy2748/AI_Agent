from apscheduler.schedulers.background import BackgroundScheduler
from app.database.db import SessionLocal
from app.database.models import Source, Job
from datetime import datetime
from app.scrapers.linkedin_scraper import scrape_linkedin_jobs
from app.scrapers.rss_scraper import scrape_rss
from app.scrapers.company_scraper import scrape_company
from app.utils.normalizer import normalize

last_refresh_time = None

def refresh():
    global last_refresh_time
    print("🔄 Running REFRESH job...")

    db = SessionLocal()
    sources = db.query(Source).all()

    all_jobs = []

    for src in sources:
        if src.type == "rss":
            all_jobs += scrape_rss(src.url)
        elif src.type == "company":
            all_jobs += scrape_company(src.url)
        elif src.type == "linkedin":
            all_jobs += scrape_linkedin_jobs()

    for job_data in all_jobs:
        job_data = normalize(job_data)
        job = Job(**job_data, timestamp=datetime.utcnow())
        db.add(job)

    db.commit()
    db.close()

    last_refresh_time = datetime.utcnow()
    print(f"✅ Refresh completed at: {last_refresh_time}")

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(refresh, "interval", minutes=10)   # 10-minute refresh
    scheduler.start()
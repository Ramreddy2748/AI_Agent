from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime
from app.database.db import SessionLocal
from app.database.models import Job, Source

from app.scrapers.company_scraper import scrape_company_careers
from app.scrapers.jsearch_scraper import scrape_jobs_recent
from app.scrapers.auto_scraper import scrape_company_auto

from app.utils.normalizer import normalize

last_refresh_time = None

def refresh():
    """Refresh job database by scraping all configured sources."""
    global last_refresh_time
    print("🔄 Running REFRESH job...")

    db = SessionLocal()
    all_jobs = []

    sources = db.query(Source).all()

    for src in sources:
        try:
            if src.type == "jsearch":
                # Use JSearch API
                jobs = scrape_jobs_recent(keyword="Software Engineer", days=3, visa_required=False)
                all_jobs.extend(jobs)

            elif src.type == "company":
                jobs = scrape_company_careers(src.url)
                all_jobs.extend(jobs)

            elif src.type == "auto":
                result = scrape_company_auto(src.url)
                all_jobs.extend(result["jobs"])

            else:
                print(f"⚠️ Unknown source type: {src.type}")

        except Exception as e:
            print(f"❌ Error scraping {src.url}: {e}")

    # -------------------------------
    # Store jobs in database
    # -------------------------------
    for job_data in all_jobs:

        # Normalize seniority field
        job_data = normalize(job_data)

        # Deduplication: Check if job already exists
        if db.query(Job).filter(Job.url == job_data["url"]).first():
            continue  # Skip duplicate

        job = Job(
            title=job_data.get("title"),
            company=job_data.get("company"),
            location=job_data.get("location"),
            url=job_data.get("url"),
            source=job_data.get("source"),
            description=job_data.get("description", ""),
            timestamp=datetime.utcnow()
        )

        db.add(job)

    db.commit()
    db.close()

    last_refresh_time = datetime.utcnow()
    print(f"✅ Refresh completed at {last_refresh_time}")


# ---------------------------------------------------------
# START BACKGROUND SCHEDULER
# ---------------------------------------------------------
def start_scheduler():
    scheduler = BackgroundScheduler()

    # Every 60 minutes
    scheduler.add_job(refresh, "interval", hours=1)

    scheduler.start()
    print("⏱️ Background scheduler started.")
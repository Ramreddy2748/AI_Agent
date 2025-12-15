from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse,StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from app.database.db import Base, engine, SessionLocal
from app.database.models import Job, Source
from app.utils.refresh_scheduler import start_scheduler, refresh, last_refresh_time
from app.scrapers.jsearch_scraper import scrape_jobs_recent
from app.scrapers.company_scraper import scrape_company_careers
from app.scrapers.scrape_all import scrape_all_us_careers
from app.scrapers.auto_scraper import scrape_company_auto
from app.scrapers.async_scraper import scrape_all_us_async, scrape_company_async
import json
import asyncio
import os

# -------------------------
# Database init
# -------------------------
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ascendo AI Community Jobs Agent")

# CORS support (important!)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# DB session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Start hourly refresh scheduler
start_scheduler()

# -------------------------
# Routes
# -------------------------

@app.get("/")
def root():
    """Serve the UI homepage"""
    return FileResponse("app/static/index.html")

@app.get("/health")
def health():
    return {"status": "running"}


@app.get("/last-refresh")
def last_refresh():
    if last_refresh_time is None:
        return {"last_refresh": None}
    return {"last_refresh": last_refresh_time.strftime("%Y-%m-%d %H:%M:%S UTC")}


@app.post("/refresh-now")
def refresh_now():
    refresh()
    return {"message": "Manual refresh completed!"}


@app.post("/sources")
def add_source(url: str, type: str, db: Session = Depends(get_db)):
    src = Source(url=url, type=type)
    db.add(src)
    db.commit()
    return {"message": "Source added successfully!", "source": url}


@app.get("/jobs")
def get_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).all()
    jobs_json = [j.as_dict() for j in jobs]   # <-- Convert SQLAlchemy objs
    return {
        "last_refresh": last_refresh_time.strftime("%Y-%m-%d %H:%M:%S UTC") if last_refresh_time else None,
        "jobs": jobs_json
    }

@app.get("/search-jobs")
def search_jobs(keyword: str, days: int = 1, visa: bool = False):
    jobs = scrape_jobs_recent(keyword, days, visa)
    return {"count": len(jobs), "jobs": jobs}


@app.post("/extract-career-url")
def extract_career_url(url: str = Query(...)):
    jobs = scrape_company_careers(url)
    return {"count": len(jobs), "jobs": jobs}


@app.get("/extract-all-us-jobs")
def extract_all_us_jobs():
    jobs = scrape_all_us_careers()
    return {"count": len(jobs), "jobs": jobs}


@app.get("/discover-and-scrape")
def discover_and_scrape(domain: str):
    """Input: tesla.com → Output: discovered career page + jobs"""
    domain = domain.replace("https://", "").replace("http://", "").split("/")[0]
    return scrape_company_auto(domain)


@app.get("/extract-all-us-jobs-async")
async def async_all():
    jobs = await scrape_all_us_async()
    return {"count": len(jobs), "jobs": jobs}

@app.get("/stream-scrape-us")
async def stream_scrape_us():
    async def extract_company_from_domain(domain):
        domain = domain.replace("www.", "")
        parts = domain.split(".")
        return parts[0].capitalize()

    async def event_stream():
        # Load list of career page URLs
        with open("app/data/carrers.json") as f:
            urls = json.load(f)

        for url in urls:
            # Extract domain
            domain = url.replace("https://", "").replace("http://", "").split("/")[0]
            company = await extract_company_from_domain(domain)

            # Scrape (async)
            jobs = await scrape_company_async(domain)

            # Prepare event data
            event = {
                "company": company,
                "career_url": url,
                "count": len(jobs),
                "jobs": jobs
            }

            # Send event to UI
            yield f"data: {json.dumps(event)}\n\n"

            await asyncio.sleep(0.2)

    return StreamingResponse(event_stream(), media_type="text/event-stream")

# -------------------------
# Serve static UI
# -------------------------
app.mount("/ui", StaticFiles(directory="app/static"), name="static")
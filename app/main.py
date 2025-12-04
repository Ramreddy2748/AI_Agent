from fastapi import FastAPI, Depends, Query
from sqlalchemy.orm import Session
from app.database.db import Base, engine, SessionLocal
from app.database.models import Job, Source
from app.utils.refresh_scheduler import start_scheduler, last_refresh_time, refresh
from fastapi.staticfiles import StaticFiles
from app.scrapers.jserach_scraper import scrape_jobs_recent

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ascendo AI Community Jobs Agent")

# DB session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

start_scheduler()

# -----------------------
#   API ENDPOINTS
# -----------------------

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
    return {
        "last_refresh": last_refresh_time.strftime("%Y-%m-%d %H:%M:%S UTC") if last_refresh_time else None,
        "jobs": jobs
    }

# 🔥 NEW FEATURE — SEARCH JOBS ENDPOINT
@app.get("/search-jobs")
def search_jobs(
    keyword: str = Query(...),
    days: int = 1,
    visa: bool = False
):
    jobs = scrape_jobs_recent(field=keyword, days=days, visa_required=visa)
    return {"count": len(jobs), "jobs": jobs}


# -----------------------
# Serve the UI
# -----------------------
app.mount("/ui", StaticFiles(directory="app/static", html=True), name="static")
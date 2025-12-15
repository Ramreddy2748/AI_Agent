# app/utils/normalizer.py
def normalize(job):
    title = job.get("title", "").lower()

    if "vice president" in title or "vp" in title:
        seniority = "VP"
    elif "director" in title:
        seniority = "Director"
    elif "manager" in title:
        seniority = "Manager"
    elif "senior" in title:
        seniority = "Senior IC"
    else:
        seniority = "IC"

    job["seniority"] = seniority
    return job
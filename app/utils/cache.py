# app/utils/cache.py
import time

CACHE = {}
TTL = 3600  # cache for 1 hour

def get_cache(key):
    data = CACHE.get(key)
    if data and (time.time() - data["time"]) < TTL:
        return data["value"]
    return None

def set_cache(key, value):
    CACHE[key] = {
        "value": value,
        "time": time.time()
    }
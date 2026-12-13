import threading
import time
from datetime import datetime, timezone
from fetch_projects import fetch_projects_by_status

CACHE_TTL=300  # cache for 5 minutes 
queue_cache={"data": None, "expires_at": 0}
cache_lock=threading.Lock()

def fetch_unique_people(pending_projects=None):
    unique_people=set()
    for project in pending_projects:
        if "user" in project and "id" in project["user"]:
            unique_people.add(project["user"]["id"])
    return len(unique_people)

def fetch_oldest_days(pending_projects=None):
    current_date=datetime.now(timezone.utc)
    oldest_date=None

    for project in pending_projects:
        ts=project["updated_at"]

        date=datetime.fromisoformat(ts.replace("Z", "+00:00"))
        if oldest_date is None or date < oldest_date:
            oldest_date=date

    return (current_date - oldest_date).days

def get_data(reply_fn, logger, endpoint):

    with cache_lock:
        now=time.time()
        if now < queue_cache["expires_at"]:
            age=int(now - (queue_cache["expires_at"] - CACHE_TTL))//60
            if age==0:
                queue_cache["data"]["age"]="< 1 min ago"
            else:
                queue_cache["data"]["age"]=f"{age} mins ago"

            logger.info(f"Serving queue status from cache ({age}): {queue_cache['data']['pending']} pending projects")

            return queue_cache["data"]
        else:
            try:
                print(f"Fetching queue status from API: {endpoint}")
                pending=fetch_projects_by_status("pending", reply_fn, logger, endpoint)
                pending_pitches=fetch_projects_by_status("pitch_pending", reply_fn, logger, endpoint)
                unique_people=fetch_unique_people(pending)
                oldest_days=fetch_oldest_days(pending)
                logger.info(f"Fetched queue status from API: {len(pending)} pending projects")
                queue_cache["data"]={
                    "pending": len(pending),
                    "unique_people": unique_people,
                    "pending_pitches": len(pending_pitches),
                    "oldest_days": oldest_days,
                    }
                queue_cache["data"]["age"]="Just now(Live)"
                queue_cache["expires_at"]=time.time() + CACHE_TTL
            except Exception as e:
                logger.exception(f"Failed to fetch queue status: {e}")
                reply_fn(f"Failed to fetch queue status: {e}")

            return queue_cache["data"]
import requests
import time

def fetch_projects_by_status(status, reply_fn, logger, endpoint):
    print(f"Fetching queue status from API: {endpoint}")

    projects = []
    page = 1
    max_attempts = 3

    while page is not None:
        response = None
        for attempt in range(max_attempts):
            try:
                response=requests.get(
                    endpoint,
                    params={"status": status, "per_page": 100, "page": page},
                    timeout=10
                )
                if response.status_code == 429:
                    logger.warning(f"Rate limited (429) on {status} page {page}. Attempt {attempt + 1}/{max_attempts}.")
                    retry_after = int(response.headers.get("Retry-After", 1))
                    reply_fn(f"Rate limited by API, retrying in {retry_after} seconds...")
                    time.sleep(retry_after)
                    continue
                else:
                    break
            except requests.exceptions.RequestException as e:
                logger.exception(f"Request failed on attempt {attempt + 1}: {e}.")

                if attempt < max_attempts - 1:
                    time.sleep(1)
                    continue
                else:
                    reply_fn(f"Request failed: {e}, try again later.")
                    return

        if response.status_code==200:
            data=response.json()
            if not data or "data" not in data:
                logger.error(f"Invalid JSON: {response.text[:200]}")
                raise RuntimeError("Server returned invalid JSON.")

        elif response.status_code==400:
            reply_fn(f"Bad request: {response.json()}")
        else:
            reply_fn(f"Unexpected error: {response.status_code}, {response.json()}")

        projects.extend(data["data"])
        page=data["pagination"]["next"]

    return projects
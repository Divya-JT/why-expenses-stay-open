# Small helper for the official YouTube Data API v3 (not an AI API).
# Reads YOUTUBE_API_KEY from .env. Never prints the key; errors are shown without the URL.
import json, urllib.parse, urllib.request, urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.googleapis.com/youtube/v3/"
UNITS_USED = 0   # quota units spent in this run (search = 100, others = 1)

def _key():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("YOUTUBE_API_KEY"):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise SystemExit("YOUTUBE_API_KEY not found in .env")

class ApiError(Exception):
    pass

def call(endpoint, cost=1, **params):
    global UNITS_USED
    params["key"] = _key()
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    UNITS_USED += cost
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        try:
            reason = json.load(e)["error"]["errors"][0].get("reason", "")
        except Exception:
            reason = ""
        raise ApiError(f"HTTP {e.code} {reason}") from None
    except urllib.error.URLError as e:
        raise ApiError(f"network error: {type(e.reason).__name__}") from None

if __name__ == "__main__":
    # one small test request (costs 1 unit)
    try:
        r = call("i18nRegions", part="snippet", hl="en")
        names = [i["snippet"]["name"] for i in r.get("items", [])]
        print("Key works. Regions returned:", len(names), "| India listed:", "India" in names)
    except ApiError as e:
        print("Key test failed:", e)

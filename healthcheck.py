import sys
import requests

try:
    r = requests.get("http://localhost:8000/healthcheck", timeout=5)
    sys.exit(0 if r.status_code == 200 else 1)
except Exception:
    sys.exit(1)

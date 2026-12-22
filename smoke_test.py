"""Run against the local Compose service."""
import json
import os
from urllib.request import Request, urlopen

from dotenv import load_dotenv

load_dotenv()
port = os.getenv("APP_PORT", "8000")


def request(path, method="GET"):
    req = Request(f"http://127.0.0.1:{port}{path}", method=method)
    with urlopen(req, timeout=5) as response:
        return json.load(response)


assert request("/health")["status"] == "ok"
page = Request(f"http://127.0.0.1:{port}/", headers={"Accept": "text/html"})
with urlopen(page, timeout=5) as response:
    assert response.headers.get_content_type() == "text/html"
    assert "Ещё одно посещение" in response.read().decode()
first = request("/")["visits"]
assert first >= 1
request("/health")
assert request("/")["visits"] == first + 1
print("OK: Visit Counter")

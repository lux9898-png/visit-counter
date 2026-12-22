import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from redis import Redis, RedisError

load_dotenv()
app = FastAPI(title="Visit Counter")
db = Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"),
                    socket_connect_timeout=1, socket_timeout=1)


@app.exception_handler(RedisError)
async def unavailable(request: Request, error: RedisError):
    return JSONResponse(status_code=503, content={"detail": "Redis unavailable"})


@app.get("/health")
def health():
    db.ping()
    return {"status": "ok", "redis": "connected"}


@app.get("/")
def visit(request: Request):
    headers = {"Vary": "Accept", "Cache-Control": "no-store"}
    if "text/html" in request.headers.get("accept", ""):
        return FileResponse(Path(__file__).with_name("index.html"), headers=headers)

    visits = db.incr("visits")
    return JSONResponse({"message": "Welcome!", "visits": visits}, headers=headers)

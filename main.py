import os
from datetime import datetime, timezone
from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import Response

app = FastAPI()
TOKEN = os.getenv("INGEST_TOKEN", "test-secret-123")
latest_frames: dict[str, dict] = {}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ingest/{camera_id}")
async def ingest_frame(
    camera_id: str,
    request: Request,
    authorization: str | None = Header(default=None),
):
    if authorization != f"Bearer {TOKEN}":
        raise HTTPException(status_code=401, detail="Unauthorized")

    body = await request.body()
    if not body:
        raise HTTPException(status_code=400, detail="Empty payload")

    ts = datetime.now(timezone.utc).isoformat()
    latest_frames[camera_id] = {"data": body, "ts": ts, "bytes": len(body)}
    print(f"[{ts}] Received frame for {camera_id} ({len(body)} bytes)", flush=True)
    return {"status": "received", "camera_id": camera_id, "bytes": len(body), "ts": ts}

@app.get("/latest/{camera_id}")
def get_latest(camera_id: str):
    frame = latest_frames.get(camera_id)
    if not frame:
        raise HTTPException(status_code=404, detail="No frame yet")
    return Response(content=frame["data"], media_type="image/jpeg")

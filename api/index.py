import os
from urllib.parse import unquote
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, Request

load_dotenv()

app = FastAPI(title="경영·상권 통합진단 Pro API")

SBIZ_UPSTREAM = os.getenv("SBIZ_API_BASE", "https://sbiz-tau.vercel.app").rstrip("/")
RAW_KEY = os.getenv("DATA_GO_KR_KEY", "").strip()
SERVICE_KEY = unquote(RAW_KEY) if "%" in RAW_KEY else RAW_KEY


@app.get("/{full_path:path}")
async def proxy_or_health(full_path: str, request: Request):
    """상권레이더 Pro 백엔드 API와 연동하여 상권·공정위 매출·인구 데이터를 제공합니다."""
    params = dict(request.query_params)
    if not params:
        return {
            "ok": True,
            "service": "biz-diagnosis-pro",
            "upstream": SBIZ_UPSTREAM,
            "hasLocalKey": bool(SERVICE_KEY),
        }

    target_url = f"{SBIZ_UPSTREAM}/api/{full_path or 'data'}"
    async with httpx.AsyncClient(timeout=20.0) as client:
        res = await client.get(target_url, params=params)
        return res.json()

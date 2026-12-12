from __future__ import annotations

import os
import time
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field, field_validator

from mcpilot.parse import parse_lenient, parse_with_status
from mcpilot.prompts import render_messages
from mcpilot.schema import Tool

ROOT = Path(__file__).resolve().parents[1]
STATIC_INDEX = Path(__file__).resolve().parent / "static" / "index.html"
LLAMA_BASE_URL = os.environ.get("LLAMA_BASE_URL", "http://127.0.0.1:8080").rstrip("/")
LLAMA_MODEL = os.environ.get("LLAMA_MODEL", "mcpilot")
REQUEST_TIMEOUT_SECONDS = float(os.environ.get("LLAMA_TIMEOUT_SECONDS", "120"))
RATE_LIMIT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "30"))

app = FastAPI(title="MCPilot demo")
request_log: dict[str, deque[float]] = defaultdict(deque)


class PredictRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    tools: list[Tool] = Field(min_length=1, max_length=12)

    @field_validator("tools")
    @classmethod
    def validate_tools(cls, value: list[Tool]) -> list[Tool]:
        names = [tool.name for tool in value]
        if len(set(names)) != len(names):
            raise ValueError("tool names must be unique")
        encoded_size = sum(len(tool.model_dump_json(by_alias=True)) for tool in value)
        if encoded_size > 30_000:
            raise ValueError("tool definitions are too large")
        return value


def check_rate_limit(client_host: str) -> None:
    now = time.monotonic()
    timestamps = request_log[client_host]
    while timestamps and now - timestamps[0] > 60:
        timestamps.popleft()
    if len(timestamps) >= RATE_LIMIT_PER_MINUTE:
        raise HTTPException(status_code=429, detail="rate limit exceeded")
    timestamps.append(now)


@app.middleware("http")
async def security_headers(request: Request, call_next):  # type: ignore[no-untyped-def]
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": LLAMA_MODEL}


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_INDEX, media_type="text/html")


@app.post("/predict")
async def predict(payload: PredictRequest, request: Request) -> JSONResponse:
    client_host = request.client.host if request.client else "unknown"
    check_rate_limit(client_host)

    try:
        import httpx
    except ImportError as exc:
        raise HTTPException(status_code=503, detail="httpx is not installed") from exc

    request_body = {
        "model": LLAMA_MODEL,
        "messages": render_messages(payload.query, payload.tools),
        "temperature": 0,
        "max_tokens": 128,
    }
    started = time.perf_counter()
    try:
        async with httpx.AsyncClient(
            base_url=LLAMA_BASE_URL, timeout=REQUEST_TIMEOUT_SECONDS
        ) as client:
            response = await client.post("/v1/chat/completions", json=request_body)
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"llama-server unavailable: {exc}") from exc
    latency_ms = (time.perf_counter() - started) * 1000

    try:
        raw = response.json()["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="invalid llama-server response") from exc

    status = parse_with_status(raw)
    parsed = status.parsed or parse_lenient(raw)
    return JSONResponse(
        {
            "prediction": parsed.model_dump(mode="json") if parsed else None,
            "raw": None if parsed else raw[:2000],
            "valid": parsed is not None,
            "latency_ms": round(latency_ms, 2),
            "model": LLAMA_MODEL,
        }
    )

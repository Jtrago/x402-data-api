"""FastAPI app: free catalog and health routes, x402-gated sample feeds."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from x402_data_api import __version__
from x402_data_api.payments import payment_requirements, settlement_header, verify_stub
from x402_data_api.samples import FEEDS

app = FastAPI(
    title="x402 Data API (Preview Edition)",
    version=__version__,
    description="Pay-per-request sample data for AI agents using the x402 HTTP payment standard.",
)

NO_STORE = {"Cache-Control": "private, no-store"}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "edition": "preview"}


@app.get("/v1/catalog")
def catalog() -> dict[str, object]:
    return {
        "edition": "preview",
        "payment": {"protocol": "x402", "version": 1},
        "feeds": [
            {"name": name, "path": feed["path"], "description": feed["description"]}
            for name, feed in FEEDS.items()
        ],
    }


def _payment_required(resource: str, description: str, error: str) -> JSONResponse:
    body = payment_requirements(resource, description)
    body["error"] = error
    return JSONResponse(body, status_code=402, headers=NO_STORE)


def _serve_paid(feed_name: str, request: Request) -> JSONResponse:
    feed = FEEDS[feed_name]
    resource = str(feed["path"])
    description = str(feed["description"])
    header = request.headers.get("x-payment")
    if not header:
        return _payment_required(resource, description, "X-PAYMENT header is required")
    accepted, reason = verify_stub(header, resource)
    if not accepted:
        return _payment_required(resource, description, reason)
    return JSONResponse(
        feed["data"],
        headers={**NO_STORE, "X-PAYMENT-RESPONSE": settlement_header(resource)},
    )


@app.get("/v1/feeds/weather")
def weather(request: Request) -> JSONResponse:
    return _serve_paid("weather", request)


@app.get("/v1/feeds/news")
def news(request: Request) -> JSONResponse:
    return _serve_paid("news", request)

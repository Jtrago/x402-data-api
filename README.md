# x402 Data API (Preview Edition)

![Terminal capture of the preview payment flow: curl without a payment header gets 402 Payment Required with the mock payment requirements, and retrying with the mock X-PAYMENT header gets 200 OK with fictional sample weather data](docs/images/payment-flow-terminal.png)

> **Preview edition — stub payment verification, fictional sample data; production features not included.**

A small FastAPI service that shows the pay-per-request pattern of the open [x402](https://www.x402.org/) HTTP payment standard. An AI agent (or any HTTP client) asks for a data endpoint, receives `402 Payment Required` with the payment requirements, and retries with a payment header. Once the payment is accepted, the endpoint returns the data.

In this preview, payment verification is a local stub. No wallet, payment facilitator, or blockchain is contacted, and no real payment is made. All data served is fictional sample data: a weather feed and a news-style feed.

## How the flow works

```mermaid
sequenceDiagram
    participant C as Client (AI agent)
    participant S as x402 Data API
    C->>S: GET /v1/feeds/weather
    S-->>C: 402 Payment Required + payment requirements
    C->>S: GET /v1/feeds/weather + X-PAYMENT header
    Note over S: Stub verification (preview only)
    S-->>C: 200 OK + sample data + X-PAYMENT-RESPONSE
```

1. A request without a payment header gets `402 Payment Required`. The JSON body lists the accepted payment options (`accepts`), including the scheme, network, asset, amount, and recipient.
2. The client retries the same request with an `X-PAYMENT` header containing a base64-encoded payment payload.
3. The server checks the payload. If it is accepted, the server returns `200 OK` with the data and an `X-PAYMENT-RESPONSE` header. If it is rejected, the server returns `402` again with a reason.

## Endpoints

| Method | Path | Payment | Description |
|--------|------|---------|-------------|
| GET | `/health` | free | Liveness check |
| GET | `/v1/catalog` | free | Lists the available feeds and their paths |
| GET | `/v1/feeds/weather` | x402 | Fictional sample weather readings |
| GET | `/v1/feeds/news` | x402 | Fictional sample news-style headlines |

## Quick start

Requires Python 3.11 or later.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e .

# Run the tests (offline)
pytest

# Start the server on localhost
uvicorn x402_data_api.app:app --host localhost --port 8000
```

Try the flow with curl:

```sh
# 1. No payment: 402 with the payment requirements
curl -i http://localhost:8000/v1/feeds/weather

# 2. Build the preview's mock payment header
PAYMENT=$(python -m x402_data_api.mock_client)

# 3. Retry with the payment header: 200 with sample data
curl -i -H "X-PAYMENT: $PAYMENT" http://localhost:8000/v1/feeds/weather
```

Example `402` body (values are placeholders for the preview):

```json
{
  "x402Version": 1,
  "error": "X-PAYMENT header is required",
  "accepts": [
    {
      "scheme": "exact",
      "network": "preview-mock-network",
      "maxAmountRequired": "10000",
      "resource": "/v1/feeds/weather",
      "description": "Sample weather feed (fictional data)",
      "mimeType": "application/json",
      "payTo": "preview-placeholder-recipient",
      "maxTimeoutSeconds": 60,
      "asset": "USDC",
      "extra": {"name": "USDC", "version": "2"}
    }
  ]
}
```

## About x402

x402 uses the HTTP `402 Payment Required` status code so that a client can pay for a resource in the same request flow, without accounts or API keys. The typical settlement option is USDC on the Base network. This preview only describes that option in the payment requirements; it does not hold or reference any wallet.

## What this preview does not include

- Real payment verification or settlement (the verifier here accepts a fixed mock payload only)
- Data ingestion, feed sources, or content processing
- Deployment configuration

## Project layout

```
src/x402_data_api/
  app.py           FastAPI routes and the 402 payment gate
  payments.py      Payment requirements and the stub verifier
  samples.py       Fictional sample weather and news data
  mock_client.py   Builds the preview's mock X-PAYMENT header
tests/
  test_api.py      Offline tests for the free and paid routes
```

## License

MIT, see [LICENSE](LICENSE).

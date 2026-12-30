"""x402 payment requirements and a stub verifier for the preview edition.

The stub accepts one fixed mock payload. It does not verify signatures,
contact a payment facilitator, or settle anything on a blockchain.
"""

from __future__ import annotations

import base64
import binascii
import json
from typing import Any

X402_VERSION = 1

# Placeholder recipient. This preview has no wallet.
PREVIEW_RECIPIENT = "preview-placeholder-recipient"

# Illustrative amount in the asset's smallest unit (10000 = 0.01 USDC).
PREVIEW_AMOUNT = "10000"

# The only token the stub verifier accepts.
MOCK_PAYMENT_TOKEN = "preview-mock-payment"

# Fictional network label so nothing here looks like a real settlement.
PREVIEW_NETWORK = "preview-mock-network"

# Reject oversized payment headers before decoding.
MAX_HEADER_BYTES = 4096


def payment_requirements(resource: str, description: str) -> dict[str, Any]:
    """Build the body of a 402 Payment Required response."""
    return {
        "x402Version": X402_VERSION,
        "accepts": [
            {
                "scheme": "exact",
                "network": PREVIEW_NETWORK,
                "maxAmountRequired": PREVIEW_AMOUNT,
                "resource": resource,
                "description": description,
                "mimeType": "application/json",
                "payTo": PREVIEW_RECIPIENT,
                "maxTimeoutSeconds": 60,
                "asset": "USDC",
                "extra": {"name": "USDC", "version": "2", "mock": True},
            }
        ],
    }


def encode_header(payload: dict[str, Any]) -> str:
    return base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")


def _decode_header(header: str) -> dict[str, Any] | None:
    if len(header) > MAX_HEADER_BYTES:
        return None
    try:
        raw = base64.b64decode(header, validate=True)
        data = json.loads(raw)
    except (binascii.Error, ValueError, UnicodeDecodeError, RecursionError):
        return None
    return data if isinstance(data, dict) else None


def verify_stub(header: str, resource: str) -> tuple[bool, str]:
    """Check a mock payment header. Returns (accepted, reason)."""
    payload = _decode_header(header)
    if payload is None:
        return False, "X-PAYMENT header is not valid base64 JSON"
    if payload.get("x402Version") != X402_VERSION:
        return False, "Unsupported x402 version"
    if payload.get("scheme") != "exact" or payload.get("network") != PREVIEW_NETWORK:
        return False, "Unsupported payment scheme or network"
    inner = payload.get("payload")
    if not isinstance(inner, dict) or inner.get("mockToken") != MOCK_PAYMENT_TOKEN:
        return False, "Payment could not be verified"
    if inner.get("resource") != resource:
        return False, "Payment was issued for a different resource"
    return True, "ok"


def settlement_header(resource: str) -> str:
    """Build the X-PAYMENT-RESPONSE header for an accepted mock payment."""
    return encode_header(
        {
            "success": True,
            "mock": True,
            "network": PREVIEW_NETWORK,
            "resource": resource,
            "transaction": "preview-no-settlement",
        }
    )

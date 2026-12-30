"""Print a mock X-PAYMENT header for trying the preview with curl.

Usage: python -m x402_data_api.mock_client [resource]
"""

from __future__ import annotations

import sys

from x402_data_api.payments import MOCK_PAYMENT_TOKEN, X402_VERSION, encode_header


def mock_payment_header(resource: str = "/v1/feeds/weather") -> str:
    return encode_header(
        {
            "x402Version": X402_VERSION,
            "scheme": "exact",
            "network": "preview-mock-network",
            "payload": {"mockToken": MOCK_PAYMENT_TOKEN, "resource": resource},
        }
    )


if __name__ == "__main__":
    print(mock_payment_header(sys.argv[1] if len(sys.argv) > 1 else "/v1/feeds/weather"))

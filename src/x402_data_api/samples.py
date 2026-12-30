"""Fictional sample data for the preview edition.

Every place, headline, and value below is made up for demonstration.
"""

from __future__ import annotations

WEATHER_SAMPLE = {
    "feed": "weather",
    "sample": True,
    "generated_for": "2026-01-01",
    "items": [
        {"location": "Example City", "condition": "Partly cloudy", "temperature_c": 18, "wind_kph": 12},
        {"location": "Sampleton", "condition": "Light rain", "temperature_c": 14, "wind_kph": 20},
        {"location": "Placeholder Bay", "condition": "Clear", "temperature_c": 23, "wind_kph": 7},
    ],
}

NEWS_SAMPLE = {
    "feed": "news",
    "sample": True,
    "generated_for": "2026-01-01",
    "items": [
        {"headline": "City library opens new reading room", "category": "local"},
        {"headline": "Community garden reports record harvest", "category": "local"},
        {"headline": "Regional rail line adds weekend service", "category": "transport"},
    ],
}

FEEDS = {
    "weather": {
        "path": "/v1/feeds/weather",
        "description": "Sample weather feed (fictional data)",
        "data": WEATHER_SAMPLE,
    },
    "news": {
        "path": "/v1/feeds/news",
        "description": "Sample news feed (fictional data)",
        "data": NEWS_SAMPLE,
    },
}

import os
import requests

from dotenv import load_dotenv

load_dotenv()

PAGESPEED_API_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
REQUEST_TIMEOUT = 90


def get_pagespeed_data(website_url, strategy):
    api_key = os.getenv("PAGESPEED_API_KEY")

    if not api_key:
        raise RuntimeError("PAGESPEED_API_KEY is missing from the .env file")

    params = {
        "url": website_url,
        "strategy": strategy,
        "category": "performance",
        "key": api_key
    }

    response = requests.get(
        PAGESPEED_API_URL,
        params=params,
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    data = response.json()

    if "error" in data:
        raise RuntimeError(data["error"].get("message", "PageSpeed API error"))

    return data


def extract_lighthouse_metrics(data):
    lighthouse = data.get("lighthouseResult", {})
    audits = lighthouse.get("audits", {})
    categories = lighthouse.get("categories", {})

    performance = categories.get("performance", {})
    score = performance.get("score")

    lcp = audits.get("largest-contentful-paint", {}).get("numericValue")
    cls = audits.get("cumulative-layout-shift", {}).get("numericValue")

    return {
        "performance_score": round(score * 100, 2) if score is not None else None,
        "lcp_ms": round(lcp, 2) if lcp is not None else None,
        "cls": round(cls, 3) if cls is not None else None,
        "inp_ms": None,
        "inp_note": "INP is a real-user field metric and is not measured by this Lighthouse lab analysis."
    }


def classify_lcp(lcp_ms):
    if lcp_ms is None:
        return "not_available"

    if lcp_ms <= 2500:
        return "good"

    if lcp_ms <= 4000:
        return "needs_improvement"

    return "poor"


def classify_cls(cls):
    if cls is None:
        return "not_available"

    if cls <= 0.1:
        return "good"

    if cls <= 0.25:
        return "needs_improvement"

    return "poor"


def analyze_pagespeed(website_url, strategy):
    data = get_pagespeed_data(website_url, strategy)

    measurements = extract_lighthouse_metrics(data)

    return {
        "strategy": strategy,
        "performance_score": measurements["performance_score"],
        "lcp": {
            "value_ms": measurements["lcp_ms"],
            "status": classify_lcp(measurements["lcp_ms"])
        },
        "inp": {
            "value_ms": measurements["inp_ms"],
            "status": "not_available",
            "details": measurements["inp_note"]
        },
        "cls": {
            "value": measurements["cls"],
            "status": classify_cls(measurements["cls"])
        }
    }

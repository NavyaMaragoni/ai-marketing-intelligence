
import logging
import socket
import requests

from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl

from app.crawler import crawl_website
from app.seo_metrics import calculate_seo_score, check_robots_txt
from app.llm_recommendations import generate_recommendations
from app.pagespeed import analyze_pagespeed
from app.validation import UnsafeURLError, check_public_host

logger = logging.getLogger(__name__)

class AuditRequest(BaseModel):
    url: HttpUrl


app = FastAPI()
FRONTEND_DIR = "frontend"
app.mount("/static", StaticFiles(directory=f"{FRONTEND_DIR}/static"), name="static")


@app.get("/")
def home():
    return FileResponse(f"{FRONTEND_DIR}/index.html")


# -------------------------------
# Technical SEO Checks
# -------------------------------

def check_https_availability(website_url):
    parsed_url = urlparse(website_url)
    https_url = f"https://{parsed_url.netloc}/"

    try:
        response = requests.get(
            https_url,
            timeout=10,
            allow_redirects=True,
            stream=True
        )

        is_https = response.url.startswith("https://")

        result = {
            "available": is_https,
            "status_code": response.status_code,
            "final_url": response.url
        }

        response.close()
        return result

    except requests.RequestException:
        return {
            "available": False,
            "status_code": None,
            "final_url": None
        }


def check_sitemap_availability(website_url):
    parsed_url = urlparse(website_url)

    sitemap_url = (
        f"{parsed_url.scheme}://{parsed_url.netloc}/sitemap.xml"
    )

    try:
        response = requests.get(sitemap_url, timeout=10)

        return {
            "available": response.status_code == 200,
            "url": sitemap_url,
            "status_code": response.status_code
        }

    except requests.RequestException:
        return {
            "available": False,
            "url": sitemap_url,
            "status_code": None
        }


def check_server_availability(website_url):
    try:
        response = requests.get(
            website_url,
            timeout=10,
            stream=True
        )

        result = {
            "available": response.status_code < 500,
            "status_code": response.status_code
        }

        response.close()
        return result

    except requests.RequestException:
        return {
            "available": False,
            "status_code": None
        }


def check_dns_accessibility(website_url):
    parsed_url = urlparse(website_url)
    domain = parsed_url.hostname

    try:
        ip_address = socket.gethostbyname(domain)

        return {
            "accessible": True,
            "domain": domain,
            "ip_address": ip_address
        }

    except socket.gaierror:
        return {
            "accessible": False,
            "domain": domain,
            "ip_address": None
        }


def analyze_robots_configuration(website_url):
    parsed_url = urlparse(website_url)

    robots_url = (
        f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"
    )

    try:
        response = requests.get(robots_url, timeout=10)

        if response.status_code == 404:
            return {
                "available": False,
                "status_code": 404,
                "disallow_rules": 0,
                "sitemap_declared": False
            }

        response.raise_for_status()

        lines = response.text.splitlines()

        disallow_rules = sum(
            1 for line in lines
            if line.strip().lower().startswith("disallow:")
            and line.split(":", 1)[1].strip()
        )

        sitemap_declared = any(
            line.strip().lower().startswith("sitemap:")
            for line in lines
        )

        return {
            "available": True,
            "status_code": response.status_code,
            "disallow_rules": disallow_rules,
            "sitemap_declared": sitemap_declared
        }

    except requests.RequestException:
        return {
            "available": False,
            "status_code": None,
            "disallow_rules": None,
            "sitemap_declared": None
        }


def build_technical_metrics(website_url):
    https_result = check_https_availability(website_url)
    sitemap_result = check_sitemap_availability(website_url)
    server_result = check_server_availability(website_url)
    dns_result = check_dns_accessibility(website_url)
    robots_result = analyze_robots_configuration(website_url)

    return {
        "https": {
            "status": "passed" if https_result["available"] else "failed",
            "details": https_result
        },
        "sitemap": {
            "status": "passed" if sitemap_result["available"] else "failed",
            "details": sitemap_result
        },
        "server": {
            "status": "passed" if server_result["available"] else "failed",
            "details": server_result
        },
        "dns": {
            "status": "passed" if dns_result["accessible"] else "failed",
            "details": dns_result
        },
        "robots_txt": {
            "status": "passed" if robots_result["available"] else "failed",
            "details": robots_result
        }
    }


# -------------------------------
# SEO Metrics
# -------------------------------

def percent(part, total):
    return round(100 * part / total, 1) if total else 0.0


def page_is_indexable(page):
    return (
        not page["noindex"]
        and page["canonical_url"] is not None
        and urlparse(page["canonical_url"]).netloc
        == urlparse(page["url"]).netloc
    )


def build_website_metrics(pages):
    crawled_pages = [
        page for page in pages
        if not page.get("crawl_skipped")
    ]

    if not crawled_pages:
        return {
            "title_and_description": {"status": "not_evaluated"},
            "broken_internal_links": {"status": "not_evaluated"},
            "indexability": {"status": "not_evaluated"},
            "heading_structure": {"status": "not_evaluated"},
            "structured_data": {"status": "not_evaluated"}
        }

    total_pages = len(crawled_pages)

    # Status = pass only if EVERY page passes (strict).
    # Score = % of pages that pass (so one bad page is not the same as all bad).

    # 1. Title and meta description
    title_pass_count = sum(
        1 for page in crawled_pages
        if page["seo_analysis"]["title"]["passed"]
        and page["seo_analysis"]["meta_description"]["passed"]
    )

    # 2. Broken internal links
    broken_links = [
        link
        for page in crawled_pages
        for link in page["broken_links"]
    ]
    unique_links = {
        link
        for page in crawled_pages
        for link in page.get("internal_links", [])
    }
    unique_broken = {link["url"] for link in broken_links}
    broken_score = (
        max(0.0, round(100 * (1 - len(unique_broken) / len(unique_links)), 1))
        if unique_links else 100.0
    )

    # 3. Indexability
    indexable_count = sum(1 for page in crawled_pages if page_is_indexable(page))

    # 4. Heading structure
    headings_count = sum(
        1 for page in crawled_pages
        if page["heading_analysis"]["passed"]
    )

    # 5. Structured data
    structured_count = sum(
        1 for page in crawled_pages
        if page["structured_data_analysis"]["passed"]
    )

    return {
        "title_and_description": {
            "status": "passed" if title_pass_count == total_pages else "failed",
            "score": percent(title_pass_count, total_pages),
            "pages_passed": title_pass_count,
            "pages_checked": total_pages
        },
        "broken_internal_links": {
            "status": "failed" if broken_links else "passed",
            "score": broken_score,
            "unique_links_checked": len(unique_links),
            "unique_broken_links": len(unique_broken),
            "issues": broken_links
        },
        "indexability": {
            "status": "passed" if indexable_count == total_pages else "failed",
            "score": percent(indexable_count, total_pages),
            "pages_passed": indexable_count,
            "pages_checked": total_pages
        },
        "heading_structure": {
            "status": "passed" if headings_count == total_pages else "failed",
            "score": percent(headings_count, total_pages),
            "pages_passed": headings_count,
            "pages_checked": total_pages
        },
        "structured_data": {
            "status": "passed" if structured_count == total_pages else "failed",
            "score": percent(structured_count, total_pages),
            "pages_passed": structured_count,
            "pages_checked": total_pages
        }
    }


def build_evidence(pages, limit=5):
    """Facts measured by the crawler about the pages that failed.

    This is sent to the LLM so its advice is specific. The LLM can only
    read these facts; it cannot change them or the score.
    Uses .get() everywhere so a missing field can never break the audit.
    """
    crawled = [p for p in pages if not p.get("crawl_skipped")]

    def failing(passes, describe):
        return [describe(p) for p in crawled if not passes(p)][:limit]

    def title_row(p):
        a = p.get("seo_analysis", {})
        title, meta = a.get("title", {}), a.get("meta_description", {})
        return {
            "url": p.get("url"),
            "title_length": title.get("length", 0),
            "title_ok": title.get("passed", False),
            "meta_description_length": meta.get("length", 0),
            "meta_description_ok": meta.get("passed", False),
        }

    def index_row(p):
        return {
            "url": p.get("url"),
            "noindex": p.get("noindex"),
            "canonical_url": p.get("canonical_url"),
        }

    def heading_row(p):
        h = p.get("heading_analysis", {})
        return {
            "url": p.get("url"),
            "h1_count": h.get("h1_count"),
            "h2_count": h.get("h2_count"),
            "empty_headings": len(h.get("empty_headings", [])),
        }

    def data_row(p):
        d = p.get("structured_data_analysis", {})
        return {
            "url": p.get("url"),
            "json_ld_blocks_found": d.get("valid_json_count", 0),
            "invalid_json_ld_blocks": d.get("invalid_json_count", 0),
            "schema_types": d.get("schema_types", []),
        }

    def title_and_meta_pass(p):
        a = p.get("seo_analysis", {})
        return (
            a.get("title", {}).get("passed", False)
            and a.get("meta_description", {}).get("passed", False)
        )

    return {
        "pages_checked": len(crawled),
        "note": f"At most {limit} failing pages are listed per metric.",
        "title_and_description": failing(title_and_meta_pass, title_row),
        "indexability": failing(page_is_indexable, index_row),
        "heading_structure": failing(
            lambda p: p.get("heading_analysis", {}).get("passed", False), heading_row),
        "structured_data": failing(
            lambda p: p.get("structured_data_analysis", {}).get("passed", False), data_row),
    }


# -------------------------------
# AI Recommendations
# -------------------------------

def get_ai_recommendations(metrics, audit_mode, pagespeed_results, evidence=None):
    try:
        if evidence is None:
            content = generate_recommendations(
                metrics,
                audit_mode,
                pagespeed_results
            )
        else:
            content = generate_recommendations(
                metrics,
                audit_mode,
                pagespeed_results,
                evidence
            )

        return {
            "status": "generated",
            "content": content
        }

    except Exception:
        logger.exception("Gemini recommendation request failed")
        return {
            "status": "unavailable",
            "message": (
                "AI recommendations are temporarily unavailable. "
                "The audit metrics and score are still available."
            )
        }

# -------------------------------
# Main Audit API
# -------------------------------

def get_pagespeed_results(website_url):
    results = {}

    for strategy in ["mobile", "desktop"]:
        try:
            results[strategy] = analyze_pagespeed(
                website_url,
                strategy
            )
        except Exception:
            results[strategy] = {
                "status": "unavailable",
                "message": "PageSpeed analysis is temporarily unavailable."
            }

    return results
@app.post("/audit")
def audit_website(request: AuditRequest):
    website_url = str(request.url)

    # Reject localhost / private addresses before doing any network work
    try:
        check_public_host(website_url)
    except UnsafeURLError as error:
        raise HTTPException(status_code=422, detail=str(error))

    try:
        robots_result = check_robots_txt(website_url)

        if robots_result["allowed"] is None:
            raise HTTPException(
                status_code=502,
                detail="Unable to determine website crawling permissions."
            )

        # PageSpeed is slow, so run it only after we know the site is reachable
        pagespeed_results = get_pagespeed_results(website_url)

        # Mode 2: Crawling is disallowed
        if robots_result["allowed"] is False:

            metrics = build_technical_metrics(website_url)

            score = calculate_seo_score(metrics)

            recommendations = get_ai_recommendations(
                metrics,
                "technical_audit",
                pagespeed_results
            )

            return {
                "website": website_url,
                "audit_mode": "technical_audit",
                "overall_score": score,
                "metrics": metrics,
                "pagespeed": pagespeed_results,
                "recommendations": recommendations
            }

        # Mode 1: Crawling is allowed
        pages = crawl_website(website_url)

        metrics = build_website_metrics(pages)

        score = calculate_seo_score(metrics)

        recommendations = get_ai_recommendations(
            metrics,
            "seo_audit",
            pagespeed_results,
            build_evidence(pages)
        )

        return {
            "website": website_url,
            "audit_mode": "seo_audit",
            "pages_crawled": len(pages),
            "overall_score": score,
            "metrics": metrics,
                "pagespeed": pagespeed_results,
            "recommendations": recommendations,
            "pages": pages
        }

    except HTTPException:
        raise

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to access website: {str(error)}"
        )

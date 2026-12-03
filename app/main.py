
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

    # 1. Title and meta description
    title_passed = all(
        page["seo_analysis"]["title"]["passed"]
        and page["seo_analysis"]["meta_description"]["passed"]
        for page in crawled_pages
    )

    # 2. Broken internal links
    broken_links = [
        link
        for page in crawled_pages
        for link in page["broken_links"]
    ]

    # 3. Indexability
    indexability_passed = all(
        not page["noindex"]
        and page["canonical_url"] is not None
        and urlparse(page["canonical_url"]).netloc
        == urlparse(page["url"]).netloc
        for page in crawled_pages
    )

    # 4. Heading structure
    headings_passed = all(
        page["heading_analysis"]["passed"]
        for page in crawled_pages
    )

    # 5. Structured data
    structured_data_passed = all(
        page["structured_data_analysis"]["passed"]
        for page in crawled_pages
    )

    return {
        "title_and_description": {
            "status": "passed" if title_passed else "failed"
        },
        "broken_internal_links": {
            "status": "failed" if broken_links else "passed",
            "issues": broken_links
        },
        "indexability": {
            "status": "passed" if indexability_passed else "failed"
        },
        "heading_structure": {
            "status": "passed" if headings_passed else "failed"
        },
        "structured_data": {
            "status": "passed" if structured_data_passed else "failed"
        }
    }


# -------------------------------
# AI Recommendations
# -------------------------------

def get_ai_recommendations(metrics, audit_mode, pagespeed_results):
    try:
        return {
            "status": "generated",
            "content": generate_recommendations(
                metrics,
                audit_mode,
                pagespeed_results
            )
        }

    except Exception:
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
    pagespeed_results = get_pagespeed_results(website_url)

    try:
        robots_result = check_robots_txt(website_url)

        if robots_result["allowed"] is None:
            raise HTTPException(
                status_code=502,
                detail="Unable to determine website crawling permissions."
            )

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
            pagespeed_results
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

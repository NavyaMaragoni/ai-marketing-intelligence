from app.seo_metrics import calculate_seo_score
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl
from app.crawler import crawl_website
import requests

class AuditRequest(BaseModel):
    url: HttpUrl
app = FastAPI()

@app.get("/")
def home():
    return {"message": "AI Marketing Intelligence Assistant is running!"}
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
@app.post("/audit")
def audit_website(request: AuditRequest):
    website_url = str(request.url)

    try:
        pages = crawl_website(website_url)

        metrics = build_website_metrics(pages)

        score = calculate_seo_score(metrics)

        return {
            "website": website_url,
            "pages_crawled": len(pages),
            "overall_score": score,
            "metrics": metrics,
            "pages": pages
        }

    except requests.RequestException as error:
        raise HTTPException(
            status_code=502,
            detail=f"Unable to access website: {str(error)}"
        )

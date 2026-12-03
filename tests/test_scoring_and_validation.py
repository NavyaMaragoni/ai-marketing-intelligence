from app.crawler import is_html_page_url
from app.main import build_website_metrics
from app.seo_metrics import SCORE_WEIGHTS, calculate_seo_score
from app.validation import UnsafeURLError, check_public_host


def make_page(url="https://example.com/", title_ok=True, internal_links=None, broken=None):
    return {
        "url": url,
        "noindex": False,
        "canonical_url": url,
        "seo_analysis": {
            "title": {"passed": title_ok},
            "meta_description": {"passed": True},
        },
        "internal_links": internal_links or [],
        "broken_links": broken or [],
        "heading_analysis": {"passed": True},
        "structured_data_analysis": {"passed": True},
    }


# ---------- score ----------

def test_weights_add_up_to_100():
    assert sum(SCORE_WEIGHTS.values()) == 100


def test_weighted_score_uses_percentages_and_weights():
    metrics = {
        "title_and_description": {"status": "passed", "score": 100.0},
        "broken_internal_links": {"status": "passed", "score": 100.0},
        "indexability": {"status": "failed", "score": 0.0},
        "heading_structure": {"status": "failed", "score": 0.0},
        "structured_data": {"status": "failed", "score": 0.0},
    }

    result = calculate_seo_score(metrics)

    assert result["score"] == 50.0  # (25*100 + 25*100) / 100
    assert result["method"] == "weighted_percentages"


def test_one_bad_page_is_not_the_same_as_all_bad_pages():
    pages = [make_page(f"https://example.com/p{i}") for i in range(9)]
    pages.append(make_page("https://example.com/bad", title_ok=False))

    result = build_website_metrics(pages)

    assert result["title_and_description"]["status"] == "failed"
    assert result["title_and_description"]["score"] == 90.0


def test_broken_link_score_counts_unique_links():
    links = [f"https://example.com/l{i}" for i in range(4)]
    broken = [{"url": links[1], "status_code": 404, "source_page": "https://example.com/"}]

    result = build_website_metrics([make_page(internal_links=links, broken=broken)])

    assert result["broken_internal_links"]["status"] == "failed"
    assert result["broken_internal_links"]["unique_broken_links"] == 1
    assert result["broken_internal_links"]["score"] == 75.0


def test_page_with_no_internal_links_gets_full_broken_link_score():
    result = build_website_metrics([make_page(internal_links=[])])

    assert result["broken_internal_links"]["score"] == 100.0


def test_technical_audit_still_uses_pass_count():
    metrics = {"https": {"status": "passed"}, "sitemap": {"status": "failed"}}

    result = calculate_seo_score(metrics)

    assert result["score"] == 50.0
    assert result["method"] == "pass_count"


# ---------- URL safety ----------

def _is_rejected(url):
    try:
        check_public_host(url)
    except UnsafeURLError:
        return True
    return False


def test_public_site_is_allowed():
    assert _is_rejected("https://example.com") is False


def test_localhost_and_private_addresses_are_rejected():
    for url in [
        "http://localhost:8000",
        "http://127.0.0.1",
        "http://192.168.1.10",
        "http://10.0.0.5/admin",
        "http://169.254.169.254/latest/meta-data",
        "http://printer.local",
    ]:
        assert _is_rejected(url) is True, url


# ---------- crawler: files are not pages ----------

def test_files_are_not_treated_as_pages():
    assert is_html_page_url("https://example.com/guide.pdf") is False
    assert is_html_page_url("https://example.com/logo.PNG") is False
    assert is_html_page_url("https://example.com/pricing") is True

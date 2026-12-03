from unittest.mock import patch, Mock
from fastapi.testclient import TestClient
from app.main import app
import requests
from app.crawler import check_link, find_broken_links, parse_page, fetch_page
from app.seo_metrics import (
    analyze_title_and_description,
    check_robots_txt,
    analyze_heading_structure,
    analyze_structured_data,
    calculate_seo_score
)
def test_valid_title_and_description():
    result = analyze_title_and_description(
        "Learn Python Programming Online",
        "Learn Python with practical tutorials and examples for beginners worldwide."
    )

    assert result["title"]["passed"] is True
    assert result["meta_description"]["passed"] is True
def test_short_title():
    result = analyze_title_and_description(
        "Python",
        "Learn Python with practical tutorials and examples for beginners worldwide."
    )

    assert result["title"]["passed"] is False
def test_missing_title_and_description():
    result = analyze_title_and_description(None, None)

    assert result["title"]["passed"] is False
    assert result["title"]["length"] == 0

    assert result["meta_description"]["passed"] is False
    assert result["meta_description"]["length"] == 0

def test_short_meta_description():
    result = analyze_title_and_description(
        "Learn Python Programming Online",
        "Learn Python"
    )

    assert result["title"]["passed"] is True
    assert result["meta_description"]["passed"] is False
def test_metadata_length_boundaries():
    min_title = "A" * 30
    max_title = "A" * 60
    min_description = "B" * 70
    max_description = "B" * 160

    assert analyze_title_and_description(
        min_title, min_description
    )["title"]["passed"] is True

    assert analyze_title_and_description(
        max_title, max_description
    )["meta_description"]["passed"] is True

@patch("app.crawler.time.sleep")
@patch("app.crawler.requests.head")
def test_check_link_success(mock_head, mock_sleep):
    mock_head.return_value = Mock(status_code=200)

    result = check_link("https://example.com")

    assert result == 200
    mock_head.assert_called_once()
@patch("app.crawler.time.sleep")
@patch("app.crawler.requests.get")
@patch("app.crawler.requests.head")
def test_check_link_not_found(mock_head, mock_get, mock_sleep):
    mock_head.return_value = Mock(status_code=404)
    mock_get.return_value = Mock(status_code=404)

    result = check_link("https://example.com/missing")

    assert result == 404
@patch("app.crawler.time.sleep")
@patch("app.crawler.requests.get")
@patch("app.crawler.requests.head")
def test_check_link_server_error(mock_head, mock_get, mock_sleep):
    mock_head.return_value = Mock(status_code=500)
    mock_get.return_value = Mock(status_code=500)

    result = check_link("https://example.com/server-error")

    assert result == 500
@patch("app.crawler.check_link")
def test_find_broken_links(mock_check):
    mock_check.side_effect = [200, 404, 500]

    links = [
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3"
    ]

    result = find_broken_links(links, "https://example.com")

    assert len(result) == 2
    assert result[0]["status_code"] == 404
    assert result[1]["status_code"] == 500
    assert result[0]["source_page"] == "https://example.com"

@patch("app.seo_metrics.requests.get")
def test_robots_txt_allows_crawling(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.text = """
    User-agent: *
    Allow: /
    """
    mock_get.return_value = mock_response

    result = check_robots_txt("https://example.com/")

    assert result["exists"] is True
    assert result["accessible"] is True
    assert result["allowed"] is True
    assert result["status_code"] == 200
@patch("app.seo_metrics.requests.get")
def test_robots_txt_blocks_crawling(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.text = """
    User-agent: *
    Disallow: /
    """
    mock_get.return_value = mock_response

    result = check_robots_txt("https://example.com/")

    assert result["exists"] is True
    assert result["accessible"] is True
    assert result["allowed"] is False
    assert result["status_code"] == 200
@patch("app.seo_metrics.requests.get")
def test_robots_txt_not_found(mock_get):
    mock_response = Mock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    result = check_robots_txt("https://example.com/")

    assert result["exists"] is False
    assert result["accessible"] is True
    assert result["allowed"] is True
    assert result["status_code"] == 404
@patch("app.seo_metrics.requests.get")
def test_robots_txt_server_error(mock_get):
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.raise_for_status.side_effect = requests.RequestException(
        "Server error"
    )
    mock_get.return_value = mock_response

    result = check_robots_txt("https://example.com/")

    assert result["exists"] is None
    assert result["accessible"] is False
    assert result["allowed"] is None
    assert result["status_code"] is None
def test_page_with_noindex():
    html = """
    <html>
        <head>
            <title>Example Page</title>
            <meta name="robots" content="noindex, nofollow">
        </head>
        <body>
            <h1>Welcome</h1>
        </body>
    </html>
    """

    result = parse_page(html, "https://example.com/")

    assert result["noindex"] is True
def test_page_without_noindex():
    html = """
    <html>
        <head>
            <title>Example Page</title>
            <meta name="robots" content="index, follow">
        </head>
        <body>
            <h1>Welcome</h1>
        </body>
    </html>
    """

    result = parse_page(html, "https://example.com/")

    assert result["noindex"] is False
def test_page_with_canonical_url():
    html = """
    <html>
        <head>
            <title>Products</title>
            <link rel="canonical" href="https://example.com/products">
        </head>
        <body>
            <h1>Our Products</h1>
        </body>
    </html>
    """

    result = parse_page(html, "https://example.com/products?source=facebook")
    assert result["canonical_url"] == "https://example.com/products"

@patch("app.crawler.requests.get")
def test_fetch_page_raises_error_for_failed_response(mock_get):
    mock_response = Mock()

    mock_response.raise_for_status.side_effect = requests.HTTPError(
        "404 Client Error"
    )

    mock_get.return_value = mock_response

    try:
        fetch_page("https://example.com/missing")
        assert False, "Expected HTTPError was not raised"
    except requests.HTTPError:
        assert True
    

def test_page_without_canonical_url():
    html = """
    <html>
        <head>
            <title>Products</title>
        </head>
        <body>
            <h1>Our Products</h1>
        </body>
    </html>
    """

    result = parse_page(html, "https://example.com/products")

    assert result["canonical_url"] is None
def test_valid_heading_structure():
    headings = {
        "h1": ["Best Laptops"],
        "h2": ["Budget Laptops"],
        "h3": ["Laptops Under 40000"]
    }

    result = analyze_heading_structure(headings)

    assert result["passed"] is True
    assert result["h1_count"] == 1
    assert result["h2_count"] == 1


def test_multiple_h1_headings():
    headings = {
        "h1": ["First Heading", "Second Heading"],
        "h2": ["Section"],
        "h3": []
    }

    result = analyze_heading_structure(headings)

    assert result["passed"] is False


def test_missing_h2_heading():
    headings = {
        "h1": ["Main Heading"],
        "h2": [],
        "h3": []
    }

    result = analyze_heading_structure(headings)

    assert result["passed"] is False
def test_valid_structured_data():
    data = [
        {
            "@type": "Product",
            "name": "Dell Inspiron",
            "offers": {
                "@type": "Offer",
                "price": "55000"
            }
        }
    ]

    result = analyze_structured_data(data, 0)

    assert result["present"] is True
    assert result["schema_types"] == ["Offer", "Product"]
    assert result["passed"] is True


def test_invalid_structured_data():
    result = analyze_structured_data([], 1)

    assert result["present"] is False
    assert result["invalid_json_count"] == 1
    assert result["passed"] is False


def test_structured_data_without_schema_type():
    data = [{"name": "Example Website"}]

    result = analyze_structured_data(data, 0)

    assert result["present"] is True
    assert result["schema_types"] == []
    assert result["passed"] is False


def test_seo_score_all_passed():
    metrics = {
        "title": {"status": "passed"},
        "links": {"status": "passed"}
    }

    result = calculate_seo_score(metrics)

    assert result["score"] == 100.0
    assert result["evaluated_metrics"] == 2


def test_seo_score_some_failed():
    metrics = {
        "title": {"status": "passed"},
        "links": {"status": "failed"}
    }

    result = calculate_seo_score(metrics)

    assert result["score"] == 50.0


def test_seo_score_excludes_not_evaluated():
    metrics = {
        "title": {"status": "passed"},
        "links": {"status": "failed"},
        "headings": {"status": "not_evaluated"}
    }

    result = calculate_seo_score(metrics)

    assert result["score"] == 50.0
    assert result["evaluated_metrics"] == 2
    assert result["total_metrics"] == 3


def test_seo_score_no_metrics_evaluated():
    metrics = {
        "title": {"status": "not_evaluated"},
        "links": {"status": "not_evaluated"}
    }

    result = calculate_seo_score(metrics)

    assert result["score"] is None
    assert result["evaluated_metrics"] == 0
def test_audit_uses_technical_mode_when_crawling_disallowed(monkeypatch):
    monkeypatch.setattr(
        "app.main.check_robots_txt",
        lambda url: {"allowed": False}
    )

    technical_metrics = {
        "https": {"status": "passed"},
        "sitemap": {"status": "passed"},
        "server": {"status": "passed"},
        "dns": {"status": "passed"},
        "robots_txt": {"status": "passed"}
    }

    monkeypatch.setattr(
        "app.main.build_technical_metrics",
        lambda url: technical_metrics
    )

    client = TestClient(app)

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["audit_mode"] == "technical_audit"
    assert data["overall_score"]["score"] == 100
    assert "pages" not in data
@patch("app.main.build_technical_metrics")
@patch("app.main.check_robots_txt")
def test_technical_mode_returns_expected_checks(
    mock_robots,
    mock_metrics
):
    mock_robots.return_value = {
        "allowed": False
    }

    mock_metrics.return_value = {
        "https": {"status": "passed"},
        "sitemap": {"status": "failed"}
    }

    client = TestClient(app)

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 200
    assert response.json()["audit_mode"] == "technical_audit"
    assert "https" in response.json()["metrics"]
    assert "sitemap" in response.json()["metrics"]
@patch("app.main.check_robots_txt")
def test_audit_returns_error_when_crawl_permission_unknown(mock_robots):
    mock_robots.return_value = {
        "allowed": None
    }

    client = TestClient(app)

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 502
    assert "Unable to determine website crawling permissions" in (
        response.json()["detail"]
    )
from app.main import build_website_metrics


def test_indexability_fails_without_canonical_url():
    pages = [
        {
            "noindex": False,
            "canonical_url": None,
            "url": "https://example.com/products",
            "seo_analysis": {
                "title": {"passed": True},
                "meta_description": {"passed": True}
            },
            "broken_links": [],
            "heading_analysis": {"passed": True},
            "structured_data_analysis": {"passed": True}
        }
    ]

    result = build_website_metrics(pages)

    assert result["indexability"]["status"] == "failed"



def test_technical_audit_includes_ai_recommendations(monkeypatch):
    technical_metrics = {
        "https": {"status": "passed"},
        "sitemap": {"status": "failed"}
    }

    pagespeed_results = {
        "mobile": {
            "performance_score": 90,
            "lcp": {"value_ms": 2000, "status": "good"},
            "inp": {"value_ms": None, "status": "not_available"},
            "cls": {"value": 0, "status": "good"}
        },
        "desktop": {
            "performance_score": 100,
            "lcp": {"value_ms": 500, "status": "good"},
            "inp": {"value_ms": None, "status": "not_available"},
            "cls": {"value": 0, "status": "good"}
        }
    }

    monkeypatch.setattr(
        "app.main.check_robots_txt",
        lambda url: {"allowed": False}
    )

    monkeypatch.setattr(
        "app.main.build_technical_metrics",
        lambda url: technical_metrics
    )

    monkeypatch.setattr(
        "app.main.get_pagespeed_results",
        lambda url: pagespeed_results
    )

    mock_generate = Mock(
        return_value="Improve your sitemap configuration."
    )

    monkeypatch.setattr(
        "app.main.generate_recommendations",
        mock_generate
    )

    client = TestClient(app)

    response = client.post(
        "/audit",
        json={"url": "https://example.com"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["audit_mode"] == "technical_audit"
    assert data["recommendations"]["status"] == "generated"
    assert data["recommendations"]["content"] == (
        "Improve your sitemap configuration."
    )

    mock_generate.assert_called_once_with(
        technical_metrics,
        "technical_audit",
        pagespeed_results
    )

    assert data["pagespeed"] == pagespeed_results

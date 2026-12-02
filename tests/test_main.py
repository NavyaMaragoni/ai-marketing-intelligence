from unittest.mock import patch, Mock
from app.crawler import check_link, find_broken_links
from app.seo_metrics import analyze_title_and_description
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

@patch("app.crawler.requests.head")
def test_check_link_success(mock_head):
    mock_head.return_value = Mock(status_code=200)

    result = check_link("https://example.com")

    assert result == 200
    mock_head.assert_called_once()
@patch("app.crawler.requests.head")
def test_check_link_not_found(mock_head):
    mock_head.return_value = Mock(status_code=404)

    result = check_link("https://example.com/missing")

    assert result == 404
@patch("app.crawler.requests.head")
def test_check_link_server_error(mock_head):
    mock_head.return_value = Mock(status_code=500)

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


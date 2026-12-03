"""Tests for broken-link checking. These do not need FastAPI."""
import requests
from unittest.mock import Mock, patch

from app.crawler import check_link, find_broken_links, same_site


@patch("app.crawler.time.sleep")
@patch("app.crawler.requests.get")
@patch("app.crawler.requests.head")
def test_head_error_is_confirmed_with_get(mock_head, mock_get, mock_sleep):
    # Some servers answer HEAD wrongly (e.g. 400). GET shows the page is fine.
    mock_head.return_value = Mock(status_code=400)
    mock_get.return_value = Mock(status_code=200)

    assert check_link("https://example.com/marketplace") == 200
    mock_get.assert_called_once()


@patch("app.crawler.time.sleep")
@patch("app.crawler.requests.get")
@patch("app.crawler.requests.head")
def test_real_404_stays_404_after_get(mock_head, mock_get, mock_sleep):
    mock_head.return_value = Mock(status_code=404)
    mock_get.return_value = Mock(status_code=404)

    assert check_link("https://example.com/gone") == 404


@patch("app.crawler.time.sleep")
@patch("app.crawler.requests.get", side_effect=requests.ConnectionError)
@patch("app.crawler.requests.head", side_effect=requests.ConnectionError)
def test_unreachable_link_returns_none(mock_head, mock_get, mock_sleep):
    assert check_link("https://example.com/down") is None


@patch("app.crawler.check_link", return_value=200)
def test_all_links_are_checked_not_just_first_30(mock_check):
    links = [f"https://example.com/page{i}" for i in range(45)]

    find_broken_links(links, "https://example.com/")

    assert mock_check.call_count == 45


@patch("app.crawler.check_link", return_value=404)
def test_cached_link_is_checked_once_but_reported_on_every_page(mock_check):
    cache = {}
    links = ["https://example.com/gone"]

    first = find_broken_links(links, "https://example.com/a", cache)
    second = find_broken_links(links, "https://example.com/b", cache)

    assert mock_check.call_count == 1
    assert first[0]["source_page"] == "https://example.com/a"
    assert second[0]["source_page"] == "https://example.com/b"


@patch("app.crawler.check_link", return_value=None)
def test_unreachable_link_is_reported_as_broken(mock_check):
    result = find_broken_links(["https://example.com/down"], "https://example.com/")

    assert len(result) == 1
    assert result[0]["status_code"] is None
    assert result[0]["error"] == "unreachable"


def test_www_and_bare_domain_are_same_site():
    assert same_site("https://www.example.com/a", "https://example.com/")
    assert not same_site("https://blog.example.com/", "https://example.com/")

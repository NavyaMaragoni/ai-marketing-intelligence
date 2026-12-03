import os
from unittest.mock import Mock, patch

from app.llm_recommendations import generate_recommendations
from app.main import build_evidence


def make_page(url, title_len=40, meta_len=100, h1=1, canonical=True):
    return {
        "url": url,
        "noindex": False,
        "canonical_url": url if canonical else None,
        "seo_analysis": {
            "title": {"length": title_len, "passed": 30 <= title_len <= 60},
            "meta_description": {"length": meta_len, "passed": 70 <= meta_len <= 160},
        },
        "heading_analysis": {
            "passed": h1 == 1, "h1_count": h1, "h2_count": 2, "empty_headings": [],
        },
        "structured_data_analysis": {
            "passed": False, "valid_json_count": 0, "invalid_json_count": 0, "schema_types": [],
        },
    }


def test_evidence_lists_only_failing_pages_with_real_lengths():
    pages = [make_page("https://example.com/"), make_page("https://example.com/short", title_len=9)]

    evidence = build_evidence(pages)

    assert evidence["pages_checked"] == 2
    assert len(evidence["title_and_description"]) == 1
    assert evidence["title_and_description"][0]["url"] == "https://example.com/short"
    assert evidence["title_and_description"][0]["title_length"] == 9


def test_evidence_is_limited_to_five_pages_per_metric():
    pages = [make_page(f"https://example.com/p{i}", title_len=5) for i in range(12)]

    assert len(build_evidence(pages)["title_and_description"]) == 5


def test_evidence_reports_missing_canonical():
    evidence = build_evidence([make_page("https://example.com/", canonical=False)])

    assert evidence["indexability"][0]["canonical_url"] is None


@patch("app.llm_recommendations.genai.Client")
def test_prompt_contains_evidence_and_keeps_the_safety_rules(mock_client):
    mock_client.return_value.models.generate_content.return_value = Mock(text="ok")
    evidence = {"title_and_description": [{"url": "https://example.com/short", "title_length": 9}]}

    with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
        generate_recommendations(
            {"title_and_description": {"status": "failed"}}, "seo_audit", {"mobile": {}}, evidence
        )

    prompt = mock_client.return_value.models.generate_content.call_args.kwargs["contents"]

    assert "https://example.com/short" in prompt
    assert '"title_length": 9' in prompt
    # the rules your original test checks must still be present
    assert 'status is "failed"' in prompt
    assert 'status "passed"' in prompt
    assert 'status "not_evaluated"' in prompt
    assert "Do not invent problems" in prompt
    assert "PageSpeed and Core Web Vitals results" in prompt
    assert "at most 5 actions" in prompt


@patch("app.llm_recommendations.genai.Client")
def test_prompt_without_evidence_still_works(mock_client):
    mock_client.return_value.models.generate_content.return_value = Mock(text="ok")

    with patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"}):
        result = generate_recommendations({"https": {"status": "failed"}}, "technical_audit", {})

    assert result == "ok"
    prompt = mock_client.return_value.models.generate_content.call_args.kwargs["contents"]
    assert "Evidence measured by the crawler" not in prompt

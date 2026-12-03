
from unittest.mock import Mock, patch

from app.llm_recommendations import generate_recommendations


@patch("app.llm_recommendations.genai.Client")
def test_recommendations_focus_only_on_failed_metrics(
    mock_client,
    monkeypatch
):
    monkeypatch.setenv("GEMINI_API_KEY", "test-api-key")

    mock_response = Mock()
    mock_response.text = "Fix the sitemap configuration."

    mock_generate = Mock(return_value=mock_response)

    mock_client.return_value.models.generate_content = mock_generate

    metrics = {
        "https": {"status": "passed"},
        "sitemap": {"status": "failed"},
        "dns": {"status": "not_evaluated"}
    }

    pagespeed_results = {
        "mobile": {
            "performance_score": 75,
            "lcp": {
                "value_ms": 3200,
                "status": "needs_improvement"
            },
            "inp": {
                "value_ms": None,
                "status": "not_available"
            },
            "cls": {
                "value": 0.05,
                "status": "good"
            }
        },
        "desktop": {
            "performance_score": 100,
            "lcp": {
                "value_ms": 500,
                "status": "good"
            },
            "inp": {
                "value_ms": None,
                "status": "not_available"
            },
            "cls": {
                "value": 0,
                "status": "good"
            }
        }
    }

    result = generate_recommendations(
        metrics,
        "technical_audit",
        pagespeed_results
    )

    assert result == "Fix the sitemap configuration."

    mock_generate.assert_called_once()

    prompt = mock_generate.call_args.kwargs["contents"]

    assert 'status is "failed"' in prompt
    assert 'status "passed"' in prompt
    assert 'status "not_evaluated"' in prompt
    assert "Do not invent problems" in prompt

    assert "PageSpeed and Core Web Vitals results" in prompt
    assert "Mobile" in prompt or "mobile" in prompt

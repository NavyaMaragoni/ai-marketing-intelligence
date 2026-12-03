import pytest


@pytest.fixture(autouse=True)
def no_real_external_calls(monkeypatch):
    """Tests must never call the real PageSpeed or Gemini APIs.

    A test that needs specific values can still override these with its own monkeypatch.
    """
    monkeypatch.setattr("app.main.get_pagespeed_results", lambda url: {})
    monkeypatch.setattr(
        "app.main.generate_recommendations",
        lambda *args, **kwargs: "test recommendations"
    )

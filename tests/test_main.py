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


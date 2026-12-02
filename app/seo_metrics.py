def analyze_title_and_description(title, meta_description):
    title_length = len(title) if title else 0
    description_length = len(meta_description) if meta_description else 0

    return {
        "title": {
            "value": title,
            "length": title_length,
            "passed": 30 <= title_length <= 60
        },
        "meta_description": {
            "value": meta_description,
            "length": description_length,
            "passed": 70 <= description_length <= 160
        }
    }

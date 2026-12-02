from urllib.robotparser import RobotFileParser
import requests
from urllib.parse import urlparse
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

def check_robots_txt(website_url):
    parsed_url = urlparse(website_url)
    robots_url = f"{parsed_url.scheme}://{parsed_url.netloc}/robots.txt"

    try:
        response = requests.get(
            robots_url,
            headers={
                "User-Agent": "AI-Marketing-Intelligence-Bot/1.0 (SEO audit tool)"
            },
            timeout=10
        )

        if response.status_code == 404:
            return {
                "exists": False,
                "accessible": True,
                "allowed": True,
                "status_code": 404
            }

        response.raise_for_status()

        parser = RobotFileParser()
        parser.parse(response.text.splitlines())

        allowed = parser.can_fetch(
            "AI-Marketing-Intelligence-Bot",
            website_url
        )

        return {
            "exists": True,
            "accessible": True,
            "allowed": allowed,
            "status_code": response.status_code
        }

    except requests.RequestException:
        return {
            "exists": None,
            "accessible": False,
            "allowed": None,
            "status_code": None
        }
def analyze_heading_structure(headings):
    h1_count = len(headings["h1"])
    h2_count = len(headings["h2"])

    empty_headings = []

    for heading_type in ["h1", "h2", "h3"]:
        for heading in headings[heading_type]:
            if not heading.strip():
                empty_headings.append(heading_type)

    return {
        "h1_count": h1_count,
        "h2_count": h2_count,
        "has_one_h1": h1_count == 1,
        "has_h2": h2_count >= 1,
        "empty_headings": empty_headings,
        "passed": (
            h1_count == 1
            and h2_count >= 1
            and len(empty_headings) == 0
        )
    }
def analyze_structured_data(structured_data, invalid_json_count):
    schema_types = []

    def extract_types(data):
        if isinstance(data, dict):
            schema_type = data.get("@type")

            if schema_type:
                if isinstance(schema_type, list):
                    schema_types.extend(schema_type)
                else:
                    schema_types.append(schema_type)

            for value in data.values():
                extract_types(value)

        elif isinstance(data, list):
            for item in data:
                extract_types(item)

    for data in structured_data:
        extract_types(data)

    return {
        "present": len(structured_data) > 0,
        "valid_json_count": len(structured_data),
        "invalid_json_count": invalid_json_count,
        "schema_types": sorted(set(schema_types)),
        "passed": len(schema_types) > 0 and invalid_json_count == 0
    }
def calculate_seo_score(metrics):
    evaluated_metrics = [
        result
        for result in metrics.values()
        if result["status"] in ["passed", "failed"]
    ]

    if not evaluated_metrics:
        return {
            "score": None,
            "evaluated_metrics": 0,
            "total_metrics": len(metrics)
        }

    passed_count = sum(
        1
        for result in evaluated_metrics
        if result["status"] == "passed"
    )

    score = round(
        (passed_count / len(evaluated_metrics)) * 100,
        2
    )

    return {
        "score": score,
        "evaluated_metrics": len(evaluated_metrics),
        "total_metrics": len(metrics)
    }

from urllib.robotparser import RobotFileParser
import requests
from urllib.parse import urlparse

# Pass rules from the assignment
TITLE_MIN, TITLE_MAX = 30, 60
META_MIN, META_MAX = 70, 160

# Importance of each metric in the overall score (adds up to 100).
# These weights are my own judgement; there is no official formula.
SCORE_WEIGHTS = {
    "title_and_description": 25,
    "broken_internal_links": 25,
    "indexability": 20,
    "heading_structure": 15,
    "structured_data": 15,
}


def analyze_title_and_description(title, meta_description):
    title_length = len(title) if title else 0
    description_length = len(meta_description) if meta_description else 0

    return {
        "title": {
            "value": title,
            "length": title_length,
            "passed": TITLE_MIN <= title_length <= TITLE_MAX
        },
        "meta_description": {
            "value": meta_description,
            "length": description_length,
            "passed": META_MIN <= description_length <= META_MAX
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
    """Overall score out of 100, calculated by code (never by the LLM).

    - If every evaluated metric has a percentage "score" (the normal SEO audit),
      the result is the weighted average of those percentages.
    - Otherwise (technical audit), it is the share of checks that passed.
    """
    evaluated_metrics = {
        name: result
        for name, result in metrics.items()
        if result["status"] in ["passed", "failed"]
    }

    if not evaluated_metrics:
        return {
            "score": None,
            "evaluated_metrics": 0,
            "total_metrics": len(metrics)
        }

    can_weight = all(
        name in SCORE_WEIGHTS and "score" in result
        for name, result in evaluated_metrics.items()
    )

    if can_weight:
        total_weight = sum(SCORE_WEIGHTS[name] for name in evaluated_metrics)
        weighted_sum = sum(
            result["score"] * SCORE_WEIGHTS[name]
            for name, result in evaluated_metrics.items()
        )

        return {
            "score": round(weighted_sum / total_weight, 1),
            "method": "weighted_percentages",
            "evaluated_metrics": len(evaluated_metrics),
            "total_metrics": len(metrics),
            "breakdown": {
                name: {
                    "score": result["score"],
                    "weight": SCORE_WEIGHTS[name]
                }
                for name, result in evaluated_metrics.items()
            }
        }

    passed_count = sum(
        1
        for result in evaluated_metrics.values()
        if result["status"] == "passed"
    )

    return {
        "score": round((passed_count / len(evaluated_metrics)) * 100, 2),
        "method": "pass_count",
        "evaluated_metrics": len(evaluated_metrics),
        "total_metrics": len(metrics)
    }

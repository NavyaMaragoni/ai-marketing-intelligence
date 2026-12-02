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
        response = requests.get(robots_url, timeout=10)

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

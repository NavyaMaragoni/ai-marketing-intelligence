import json
import requests
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urldefrag
from app.seo_metrics import (
    analyze_title_and_description,
    check_robots_txt,
    analyze_heading_structure,
    analyze_structured_data
)
def normalize_url(url):
    parsed = urlparse(url)

    if not parsed.path:
        parsed = parsed._replace(path="/")

    return parsed.geturl()

def fetch_page(url):
    response = requests.get(
        url,
        headers={
            "User-Agent": "AI-Marketing-Intelligence-Bot/1.0 (SEO audit tool)"
        },
        timeout=10
    )

    response.raise_for_status()

    return response.text
def parse_page(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    json_ld_scripts = soup.find_all(
        "script",
        attrs={"type": "application/ld+json"}
    )

    structured_data = []
    invalid_json_count = 0

    for script in json_ld_scripts:
        try:
            data = json.loads(script.string or script.get_text())
            structured_data.append(data)
        except json.JSONDecodeError:
            invalid_json_count += 1
    title_tag = soup.find("title")

    if title_tag:
        title = title_tag.get_text(strip=True)
    else:
        title = None
    headings = {
        "h1": [tag.get_text(strip=True) for tag in soup.find_all("h1")],
        "h2": [tag.get_text(strip=True) for tag in soup.find_all("h2")],
        "h3": [tag.get_text(strip=True) for tag in soup.find_all("h3")]
    }
    all_links = [
        normalize_url(urldefrag(urljoin(base_url, tag.get("href"))).url)
        for tag in soup.find_all("a", href=True)
    ]

    base_domain = urlparse(base_url).netloc

    internal_links = []
    external_links = []

    for link in all_links:
        if urlparse(link).netloc == base_domain:
            internal_links.append(link)
        else:
            external_links.append(link)

    description_tag = soup.find("meta", attrs={"name": "description"})

    if description_tag:
        description = description_tag.get("content")
    else:
        description = None
    robots_tag = soup.find(
        "meta",
        attrs={"name": lambda value: value and value.lower() in ["robots", "googlebot"]}
    )

    if robots_tag:
        robots_content = robots_tag.get("content", "").lower()
        noindex = "noindex" in robots_content.replace(",", " ").split()
    else:
        noindex = False
    canonical_tag = soup.find(
        "link",
        attrs={"rel": lambda value: value and "canonical" in value}
    )

    if canonical_tag:
        canonical_url = urljoin(
            base_url,
            canonical_tag.get("href", "")
        )
    else:
        canonical_url = None

    return {
        "title": title,
        "meta_description": description,
        "noindex": noindex,
	"canonical_url": canonical_url,
        "headings": headings,
        "internal_links": internal_links,
        "external_links": external_links,
        "structured_data": structured_data,
        "invalid_json_count": invalid_json_count
    }
def check_link(url):
    headers = {
        "User-Agent": "AI-Marketing-Intelligence-Bot/1.0 (SEO audit tool)"
    }

    try:
        response = requests.head(
            url,
            headers=headers,
            timeout=10,
            allow_redirects=True
        )

        if response.status_code in [403, 405, 501]:
            response = requests.get(
                url,
                headers=headers,
                timeout=10,
                allow_redirects=True
            )

        return response.status_code

    except requests.RequestException:
        return None

def find_broken_links(internal_links, source_page):
    broken_links = []
    internal_links = list(dict.fromkeys(internal_links))[:30]

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = executor.map(check_link, internal_links)

    for link, status_code in zip(internal_links, results):
        if status_code is not None and status_code >= 400:
            broken_links.append({
                "url": link,
                "status_code": status_code,
                "source_page": source_page
            })

    return broken_links

def analyze_page(url):
    html = fetch_page(url)

    page_data = parse_page(html, url)

    broken_links = find_broken_links(
        page_data["internal_links"],
        url
    )

    page_data["broken_links"] = broken_links

    return page_data

def crawl_website(start_url, max_pages=10):
    visited = set()
    start_url = normalize_url(start_url)
    to_visit = [start_url]
    results = []

    base_domain = urlparse(start_url).netloc

    while to_visit and len(visited) < max_pages:
        current_url = to_visit.pop(0)

        if current_url in visited:
            continue

        visited.add(current_url)
        robots_result = check_robots_txt(current_url)

        if robots_result["allowed"] is False:
            results.append({
                "url": current_url,
                "robots_txt": robots_result,
                "crawl_skipped": True
            })
            continue
        try:
            html = fetch_page(current_url)
        except requests.RequestException:
            continue

        page_data = parse_page(html, current_url)
        page_data["robots_txt"] = robots_result


        page_data["seo_analysis"] = analyze_title_and_description(
            page_data["title"],
            page_data["meta_description"]
        )

        page_data["heading_analysis"] = analyze_heading_structure(
            page_data["headings"]
        )
        page_data["structured_data_analysis"] = analyze_structured_data(
            page_data["structured_data"],
            page_data["invalid_json_count"]
        )
        page_data["url"] = current_url

        broken_links = find_broken_links(
            page_data["internal_links"],
            current_url
        )

        page_data["broken_links"] = broken_links

        results.append(page_data)

        for link in page_data["internal_links"]:
            if (
                urlparse(link).netloc == base_domain
                and link not in visited
                and link not in to_visit
            ):
                to_visit.append(link)

    return results

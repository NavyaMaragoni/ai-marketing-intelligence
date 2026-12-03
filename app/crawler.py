import json
import time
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
REQUEST_DELAY = 0.2      # seconds to wait before each request (politeness)
MAX_LINK_WORKERS = 5     # parallel link checks (was 10)


def host_without_www(url):
    host = (urlparse(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def same_site(url_a, url_b):
    """True if both URLs are on the same site; www.site.com and site.com count as the same."""
    return host_without_www(url_a) == host_without_www(url_b)


NON_HTML_EXTENSIONS = (
    ".pdf", ".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico",
    ".zip", ".mp4", ".mp3", ".css", ".js", ".xml", ".json", ".woff", ".woff2",
)


def is_html_page_url(url):
    """False for links that are files (PDF, image, ...) so we do not crawl them as pages."""
    return not urlparse(url).path.lower().endswith(NON_HTML_EXTENSIONS)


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

    internal_links = []
    external_links = []

    for link in all_links:
        if same_site(link, base_url):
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
    """Return the HTTP status of a link, or None if it could not be reached.

    HEAD is cheap but some servers answer it wrongly, so ANY error status
    (>= 400) or failure is confirmed with a normal GET before we trust it.
    """
    headers = {
        "User-Agent": "AI-Marketing-Intelligence-Bot/1.0 (SEO audit tool)"
    }
    time.sleep(REQUEST_DELAY)

    try:
        response = requests.head(
            url,
            headers=headers,
            timeout=10,
            allow_redirects=True
        )
        if response.status_code < 400:
            return response.status_code
    except requests.RequestException:
        pass  # fall through and confirm with GET

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=10,
            allow_redirects=True,
            stream=True
        )
        status_code = response.status_code
        response.close()
        return status_code
    except requests.RequestException:
        return None


def find_broken_links(internal_links, source_page, cache=None):
    """Check EVERY unique internal link on a page.

    cache: dict shared across pages so a link used on many pages is checked once.
    A link is broken if it returns 4xx/5xx, or cannot be reached (status None).
    """
    if cache is None:
        cache = {}
    unique_links = list(dict.fromkeys(internal_links))
    to_check = [link for link in unique_links if link not in cache]

    if to_check:
        with ThreadPoolExecutor(max_workers=MAX_LINK_WORKERS) as executor:
            for link, status_code in zip(to_check, executor.map(check_link, to_check)):
                cache[link] = status_code

    broken_links = []
    for link in unique_links:
        status_code = cache[link]
        if status_code is None or status_code >= 400:
            broken_links.append({
                "url": link,
                "status_code": status_code,
                "error": "unreachable" if status_code is None else None,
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

    link_cache = {}   # link -> status, shared by all pages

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
        time.sleep(REQUEST_DELAY)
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
            current_url,
            link_cache
        )

        page_data["broken_links"] = broken_links

        results.append(page_data)

        for link in page_data["internal_links"]:
            if (
                same_site(link, start_url)
                and is_html_page_url(link)
                and link not in visited
                and link not in to_visit
            ):
                to_visit.append(link)

    return results

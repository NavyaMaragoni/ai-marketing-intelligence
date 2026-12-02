import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
def fetch_page(url):
    response = requests.get(url, timeout=10)

    return response.text

def parse_page(html, base_url):
    soup = BeautifulSoup(html, "html.parser")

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
        urljoin(base_url, tag.get("href"))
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

    return {
        "title": title,
        "meta_description": description,
        "headings": headings,
        "internal_links": internal_links,
        "external_links": external_links
    }
def check_link(url):
    try:
        response = requests.get(url, timeout=10)

        return response.status_code

    except requests.RequestException:
        return None
def find_broken_links(internal_links, source_page):
    broken_links = []

    for link in internal_links:
        status_code = check_link(link)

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


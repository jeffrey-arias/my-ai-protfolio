import re

from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

from services.parser import chunk_text


def fetch_page_text(url: str) -> str:
    """
    Renders a URL with Playwright and returns cleaned, script/nav/footer-free
    page text. Handles JS-rendered pages that plain requests+BeautifulSoup
    would miss.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="networkidle", timeout=30000)
        html = page.content()
        browser.close()

    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "noscript", "svg"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def scrape_url(url: str) -> list[dict]:
    """
    Scrapes a URL and returns it chunked in the same shape as
    parser.parse_markdown, using the URL itself as the source label.
    """
    text = fetch_page_text(url)
    chunks = chunk_text(text, source=url)
    print(f"🌐 Scraped {url} → {len(chunks)} chunks")
    return chunks

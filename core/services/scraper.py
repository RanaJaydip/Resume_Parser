from typing import Dict

import requests
from bs4 import BeautifulSoup


def fetch_html(url: str, *, timeout_s: int = 15) -> str:
    resp = requests.get(
        url,
        timeout=timeout_s,
        headers={
            # Helps avoid some basic bot protections.
            "User-Agent": "Mozilla/5.0 (compatible; ResumeParsingBot/1.0)"
        },
    )
    resp.raise_for_status()
    # Let requests guess encoding; fall back to utf-8.
    resp.encoding = resp.encoding or "utf-8"
    return resp.text


def extract_visible_text(html: str, *, max_chars: int = 20000) -> str:
    soup = BeautifulSoup(html, "lxml")

    # Remove script/style blocks.
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = " ".join(soup.stripped_strings)
    text = " ".join(text.split())
    if len(text) > max_chars:
        text = text[:max_chars] + "..."
    return text


def scrape_url(url: str) -> Dict[str, str]:
    html = fetch_html(url)
    return {
        "url": url,
        "extracted_text": extract_visible_text(html),
    }


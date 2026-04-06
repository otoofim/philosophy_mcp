"""
Shared utility helpers: HTTP fetching and HTML text extraction.
"""

import re

import httpx
from bs4 import BeautifulSoup

from config import REQUEST_TIMEOUT, USER_AGENT


async def fetch(url: str, follow_redirects: bool = True) -> str:
    """Return raw HTML for *url*."""
    async with httpx.AsyncClient(
        follow_redirects=follow_redirects, timeout=REQUEST_TIMEOUT
    ) as client:
        r = await client.get(url, headers={"User-Agent": USER_AGENT})
        r.raise_for_status()
        return r.text


def clean_text(soup: BeautifulSoup) -> str:
    """Extract readable text from a BeautifulSoup tree."""
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    return re.sub(r"\n{3,}", "\n\n", soup.get_text("\n")).strip()


def entry_slug(url: str) -> str:
    """Extract slug from a SEP entry URL, e.g. 'aristotle'."""
    m = re.search(r"/entries/([^/]+)/?", url)
    return m.group(1) if m else url

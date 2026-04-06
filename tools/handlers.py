"""
Tool handler functions for each SEP MCP tool.
"""

import re
from urllib.parse import urljoin, quote

import httpx
from bs4 import BeautifulSoup

from config import (
    BASE_URL,
    CONTENTS_URL,
    NEW_URL,
    RANDOM_URL,
    DEFAULT_SEARCH_RESULTS,
    DEFAULT_BROWSE_RESULTS,
    DEFAULT_NEW_ENTRIES,
    MAX_SEARCH_RESULTS,
)
from utils import fetch, clean_text, entry_slug


async def handle_sep_search(query: str, max_results: int = DEFAULT_SEARCH_RESULTS) -> str:
    """Search SEP using their built-in search endpoint."""
    max_results = min(max_results, MAX_SEARCH_RESULTS)
    search_url = f"{BASE_URL}/search/searcher.py?query={quote(query)}"
    try:
        html = await fetch(search_url)
    except Exception:
        return await _toc_search(query, max_results)

    soup = BeautifulSoup(html, "html.parser")

    results = []
    for a in soup.select("a[href*='/entries/']"):
        title = a.get_text(strip=True)
        href = a.get("href", "")
        if not title or not href:
            continue
        full_url = urljoin(BASE_URL, href)
        slug = entry_slug(full_url)
        if {"title": title, "url": full_url, "slug": slug} not in results:
            results.append({"title": title, "url": full_url, "slug": slug})
        if len(results) >= max_results:
            break

    if not results:
        return await _toc_search(query, max_results)

    lines = [f"Search results for '{query}':\n"]
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r['title']}\n   Slug: {r['slug']}\n   URL: {r['url']}")
    return "\n".join(lines)


async def _toc_search(query: str, max_results: int) -> str:
    """Fallback: case-insensitive keyword scan of the table of contents."""
    html = await fetch(CONTENTS_URL)
    soup = BeautifulSoup(html, "html.parser")
    q = query.lower()
    results = []
    for a in soup.select("a[href*='/entries/']"):
        title = a.get_text(strip=True)
        if q in title.lower():
            full_url = urljoin(BASE_URL, a["href"])
            results.append({"title": title, "url": full_url, "slug": entry_slug(full_url)})
        if len(results) >= max_results:
            break

    if not results:
        return f"No entries found matching '{query}'."

    lines = [f"TOC search results for '{query}':\n"]
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r['title']}\n   Slug: {r['slug']}\n   URL: {r['url']}")
    return "\n".join(lines)


async def handle_sep_get_entry(entry: str, section: str | None = None) -> str:
    """Fetch and parse a full SEP entry."""
    if entry.startswith("http"):
        url = entry
    else:
        slug = entry.strip("/").replace(" ", "-").lower()
        url = f"{BASE_URL}/entries/{slug}/"

    try:
        html = await fetch(url)
    except httpx.HTTPStatusError as e:
        return f"Error fetching entry: HTTP {e.response.status_code} for {url}"
    except Exception as e:
        return f"Error fetching entry: {e}"

    soup = BeautifulSoup(html, "html.parser")

    title_tag = soup.find("h1") or soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else "Unknown Title"

    author_tag = soup.find(id="article-copyright") or soup.find(class_="authors")
    authors = author_tag.get_text(" ", strip=True) if author_tag else ""

    preamble_div = soup.find(id="preamble") or soup.find(id="main-text")
    preamble = ""
    if preamble_div:
        preamble = preamble_div.get_text("\n", strip=True)[:1200]

    toc_items = []
    toc = soup.find(id="toc") or soup.find("nav", class_="toc")
    if toc:
        for li in toc.find_all("li"):
            toc_items.append(li.get_text(strip=True))

    body = soup.find(id="main-text") or soup.find("article") or soup.find(id="content")
    if body is None:
        body = soup

    if section:
        section_lower = section.lower()
        for heading in body.find_all(["h2", "h3", "h4"]):
            if section_lower in heading.get_text().lower():
                content_parts = [heading.get_text(strip=True)]
                for sib in heading.find_next_siblings():
                    if sib.name and sib.name in ["h2", "h3", "h4"]:
                        if sib.name <= heading.name:
                            break
                    content_parts.append(sib.get_text("\n", strip=True))
                section_text = "\n".join(content_parts)
                return (
                    f"# {title}\n{authors}\n\n"
                    f"## Section: {heading.get_text(strip=True)}\n\n"
                    f"{section_text[:4000]}"
                )
        return f"Section '{section}' not found in entry '{title}'."

    full_text = clean_text(body)

    out = [f"# {title}"]
    if authors:
        out.append(authors)
    out.append(f"URL: {url}\n")
    if toc_items:
        out.append("## Table of Contents")
        out.extend(f"  - {item}" for item in toc_items)
        out.append("")
    if preamble:
        out.append("## Preamble")
        out.append(preamble[:1200])
        out.append("")
    out.append("## Full Text")
    out.append(full_text[:6000])
    if len(full_text) > 6000:
        out.append(
            f"\n[...truncated — {len(full_text) - 6000} more characters. "
            "Use the 'section' parameter to read a specific section.]"
        )

    return "\n".join(out)


async def handle_sep_browse(letter: str | None = None, max_results: int = DEFAULT_BROWSE_RESULTS) -> str:
    html = await fetch(CONTENTS_URL)
    soup = BeautifulSoup(html, "html.parser")

    results = []
    target_letter = letter.upper() if letter else None

    if target_letter:
        section_anchor = soup.find("h2", id=target_letter.lower()) or \
                         soup.find(id=target_letter.lower())
        if section_anchor is None:
            return f"No section found for letter '{target_letter}'."
        for sib in section_anchor.find_next_siblings():
            if sib.name == "h2":
                break
            for a in sib.find_all("a", href=re.compile(r"/entries/")):
                title = a.get_text(strip=True)
                full_url = urljoin(BASE_URL, a["href"])
                if title:
                    results.append({"title": title, "slug": entry_slug(full_url), "url": full_url})
                if len(results) >= max_results:
                    break
    else:
        for a in soup.select("a[href*='/entries/']"):
            title = a.get_text(strip=True)
            full_url = urljoin(BASE_URL, a["href"])
            if title:
                results.append({"title": title, "slug": entry_slug(full_url), "url": full_url})
            if len(results) >= max_results:
                break

    if not results:
        return "No entries found."

    header = f"Entries under '{target_letter}':" if target_letter else f"All entries (first {max_results}):"
    lines = [header + "\n"]
    for r in results:
        lines.append(f"• {r['title']}  [slug: {r['slug']}]")
    return "\n".join(lines)


async def handle_sep_random_entry() -> str:
    """Follow the SEP random redirect and return that entry."""
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=20) as client:
            r = await client.get(RANDOM_URL, headers={"User-Agent": "sep-mcp/1.0"})
            final_url = str(r.url)
        slug = entry_slug(final_url)
        result = await handle_sep_get_entry(slug)
        return f"🎲 Random entry: {final_url}\n\n{result}"
    except Exception as e:
        return f"Could not fetch random entry: {e}"


async def handle_sep_new_entries(max_results: int = DEFAULT_NEW_ENTRIES) -> str:
    html = await fetch(NEW_URL)
    soup = BeautifulSoup(html, "html.parser")

    results = []
    for a in soup.select("a[href*='/entries/']"):
        title = a.get_text(strip=True)
        full_url = urljoin(BASE_URL, a["href"])
        if title:
            parent = a.find_parent()
            date_text = ""
            if parent:
                text = parent.get_text(" ", strip=True)
                m = re.search(r"\b(\w+ \d{1,2},\s*\d{4}|\d{4}-\d{2}-\d{2})\b", text)
                if m:
                    date_text = m.group(1)
            results.append({"title": title, "url": full_url,
                             "slug": entry_slug(full_url), "date": date_text})
        if len(results) >= max_results:
            break

    if not results:
        return "Could not retrieve new entries."

    lines = ["Recently published / revised SEP entries:\n"]
    for r in results:
        date_str = f"  ({r['date']})" if r["date"] else ""
        lines.append(f"• {r['title']}{date_str}\n  Slug: {r['slug']}\n  URL: {r['url']}")
    return "\n".join(lines)

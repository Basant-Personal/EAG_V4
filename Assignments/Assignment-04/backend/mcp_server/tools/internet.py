"""
Internet research tools for the Mutual Fund Research MCP Server.

Tools:
    1. web_search - Search the internet using Tavily.
    2. fetch_webpage - Retrieve and extract readable webpage content.

Both tools are read-only.
"""

import ipaddress
import os
import socket
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

MAX_CONTENT_LENGTH = 15000
REQUEST_TIMEOUT = 15


def web_search(query: str, max_results: int = 5) -> dict:
    """Search the internet using Tavily and return structured results."""

    if not query or not query.strip():
        return {"error": "Search query cannot be empty."}

    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return {"error": "Tavily API key is not configured."}

    max_results = max(1, min(max_results, 10))

    try:
        client = TavilyClient(api_key=api_key)

        response = client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_answer=True,
            exclude_domains=["linkedin.com"],
        )

        results = [
            {
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score", 0),
            }
            for item in response.get("results", [])
        ]

        return {
            "query": query,
            "answer": response.get("answer", ""),
            "results": results,
        }

    except Exception as exc:
        return {"error": f"Tavily search failed: {exc!s}"}


def is_safe_url(url: str) -> bool:
    """Reject non-HTTP URLs and hosts resolving to non-public IP addresses."""

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname or parsed.username or parsed.password:
            return False

        addresses = socket.getaddrinfo(
            parsed.hostname,
            parsed.port or (443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM,
        )

        return all(
            ipaddress.ip_address(address[4][0]).is_global
            for address in addresses
        )

    except (ValueError, socket.gaierror, OSError):
        return False


def fetch_webpage(url: str) -> dict:
    """Fetch a public HTML webpage and extract readable text."""

    if not url or not url.strip():
        return {"error": "URL cannot be empty."}

    if not is_safe_url(url):
        return {"error": "URL is invalid or points to a restricted address."}

    try:
        with httpx.Client(
            timeout=REQUEST_TIMEOUT,
            follow_redirects=False,
            headers={"User-Agent": "MFResearchAgent/1.0"},
        ) as client:
            response = client.get(url)
            response.raise_for_status()

        content_type = response.headers.get("content-type", "")

        if "text/html" not in content_type.lower():
            return {"error": "The URL does not contain an HTML webpage."}

        soup = BeautifulSoup(response.text, "html.parser")

        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()

        title = soup.title.get_text(strip=True) if soup.title else "Untitled"
        content = soup.get_text(separator=" ", strip=True)
        content = content[:MAX_CONTENT_LENGTH]

        return {
            "url": url,
            "title": title,
            "content": content,
            "content_length": len(content),
        }

    except httpx.HTTPError as exc:
        return {"error": f"Webpage request failed: {exc!s}"}

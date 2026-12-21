
"""
Tool 2: Webpage Content Extraction

Purpose:
    Fetch a webpage and extract its readable text.

How it works:
    1. Validates the supplied URL.
    2. Checks that the URL uses HTTP or HTTPS.
    3. Prevents access to localhost and private network addresses.
    4. Fetches the webpage using HTTPX.
    5. Extracts readable text using BeautifulSoup.
    6. Returns structured content to the AI agent.

Security note:
    URLs may originate from search results or user input.
    We therefore validate URLs before making HTTP requests.
    This helps reduce Server-Side Request Forgery (SSRF) risks.
"""

import ipaddress
import socket
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

# Maximum webpage content returned to the agent.
# Limiting content controls token usage and memory consumption.
MAX_CONTENT_LENGTH = 15000

# Request timeout in seconds.
REQUEST_TIMEOUT = 15


# ---------------------------------------------------------
# URL VALIDATION
# ---------------------------------------------------------

def is_safe_url(url: str) -> bool:
    """
    Check whether a URL points to a publicly accessible host.

    Blocks:
        - Non-HTTP/HTTPS URLs
        - Localhost
        - Private IP addresses
        - Loopback and link-local addresses

    Returns:
        bool: True if the URL passes the security checks.
    """

    try:
        parsed_url = urlparse(url)

        # Only allow HTTP and HTTPS protocols.
        if parsed_url.scheme not in ("http", "https"):
            return False

        hostname = parsed_url.hostname

        if not hostname:
            return False

        # Resolve the hostname to an IP address.
        ip_addresses = socket.getaddrinfo(
            hostname,
            None,
            type=socket.SOCK_STREAM
        )

        # Reject the URL if any resolved IP is not globally routable.
        for address in ip_addresses:
            ip = ipaddress.ip_address(address[4][0])

            if not ip.is_global:
                return False

        return True

    except (ValueError, socket.gaierror, OSError):
        return False


# ---------------------------------------------------------
# TOOL FUNCTION
# ---------------------------------------------------------

def fetch_webpage(url: str) -> dict:
    """
    Fetch a webpage and extract its readable text.

    Args:
        url (str): URL of the webpage to retrieve.

    Returns:
        dict: Webpage title, URL and extracted text.
    """

    # STEP 1: Validate the supplied URL.
    if not url or not url.strip():
        return {"error": "URL cannot be empty."}

    # STEP 2: Perform security checks before fetching.
    if not is_safe_url(url):
        return {"error": "URL is invalid or points to a restricted address."}

    try:
        # STEP 3: Fetch the webpage.
        # follow_redirects=False avoids silently following redirects
        # to potentially restricted internal destinations.
        with httpx.Client(
            timeout=REQUEST_TIMEOUT,
            follow_redirects=False,
            headers={"User-Agent": "EngineeringResearchAgent/1.0"}
        ) as client:

            response = client.get(url)
            response.raise_for_status()

        # STEP 4: Check that the response is HTML.
        content_type = response.headers.get("content-type", "")

        if "text/html" not in content_type.lower():
            return {"error": "The URL does not contain an HTML webpage."}

        # STEP 5: Parse HTML.
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove elements that do not contribute to readable content.
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()

        # STEP 6: Extract title and readable text.
        title = soup.title.get_text(strip=True) if soup.title else "Untitled"

        content = soup.get_text(separator=" ", strip=True)

        # Limit extracted content to avoid excessive LLM input.
        content = content[:MAX_CONTENT_LENGTH]

        # STEP 7: Return structured output to the agent.
        return {
            "url": url,
            "title": title,
            "content": content,
            "content_length": len(content)
        }

    except httpx.HTTPError as exc:
        return {
            "error": f"Webpage request failed: {exc!s}"
        }

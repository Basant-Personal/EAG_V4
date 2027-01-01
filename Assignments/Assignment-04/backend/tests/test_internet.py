import socket
from unittest.mock import MagicMock, patch

import httpx
from mcp_server.tools.internet import (
    fetch_webpage,
    is_safe_url,
    web_search,
)

# --------------------------------------------------
# Test 1: Valid internet search
# --------------------------------------------------

@patch("mcp_server.tools.internet.TavilyClient")
@patch("mcp_server.tools.internet.os.getenv")
def test_web_search_returns_results(mock_getenv, mock_tavily):

    mock_getenv.return_value = "dummy-api-key"

    mock_client = MagicMock()
    mock_tavily.return_value = mock_client

    mock_client.search.return_value = {
        "answer": "FastAPI is a Python web framework.",
        "results": [
            {
                "title": "FastAPI Documentation",
                "url": "https://fastapi.tiangolo.com",
                "content": "FastAPI documentation",
                "score": 0.95,
            }
        ],
    }

    response = web_search("FastAPI", max_results=3)

    assert "error" not in response
    assert response["query"] == "FastAPI"
    assert len(response["results"]) == 1
    assert response["results"][0]["title"] == "FastAPI Documentation"

    mock_client.search.assert_called_once()


# --------------------------------------------------
# Test 2: Empty search query
# --------------------------------------------------

def test_web_search_rejects_empty_query():

    response = web_search("")

    assert "error" in response
    assert response["error"] == "Search query cannot be empty."


# --------------------------------------------------
# Test 3: Missing Tavily API key
# --------------------------------------------------

@patch("mcp_server.tools.internet.os.getenv")
def test_web_search_missing_api_key(mock_getenv):

    mock_getenv.return_value = None

    response = web_search("FastAPI")

    assert "error" in response
    assert response["error"] == "Tavily API key is not configured."


# --------------------------------------------------
# Test 4: Valid public URL
# --------------------------------------------------

@patch("mcp_server.tools.internet.socket.getaddrinfo")
def test_url_validation_accepts_public_url(mock_getaddrinfo):

    mock_getaddrinfo.return_value = [
        (
            socket.AF_INET,
            socket.SOCK_STREAM,
            6,
            "",
            ("93.184.216.34", 443),
        )
    ]

    assert is_safe_url("https://example.com")


# --------------------------------------------------
# Test 5: Restricted URL rejection
# --------------------------------------------------

@patch("mcp_server.tools.internet.socket.getaddrinfo")
def test_url_validation_rejects_private_ip(mock_getaddrinfo):

    mock_getaddrinfo.return_value = [
        (
            socket.AF_INET,
            socket.SOCK_STREAM,
            6,
            "",
            ("192.168.1.1", 80),
        )
    ]

    assert not is_safe_url("http://internal.example.com")


# --------------------------------------------------
# Test 6: Webpage retrieval failure
# --------------------------------------------------

@patch("mcp_server.tools.internet.is_safe_url")
@patch("mcp_server.tools.internet.httpx.Client")
def test_fetch_webpage_handles_request_failure(
    mock_client_class,
    mock_is_safe_url,
):

    mock_is_safe_url.return_value = True

    mock_client = MagicMock()
    mock_client_class.return_value.__enter__.return_value = mock_client

    mock_client.get.side_effect = httpx.ConnectError(
        "Connection failed",
        request=httpx.Request(
            "GET", "https://example.com"
        ),
    )

    response = fetch_webpage("https://example.com")

    assert "error" in response
    assert "Webpage request failed" in response["error"]


# --------------------------------------------------
# Test 7: Empty webpage URL
# --------------------------------------------------

def test_fetch_webpage_rejects_empty_url():

    response = fetch_webpage("")

    assert "error" in response
    assert response["error"] == "URL cannot be empty."

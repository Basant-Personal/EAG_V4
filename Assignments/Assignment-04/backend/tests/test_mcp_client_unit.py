
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from agent.mcp_client import MCPClient


def create_mock_client():
    """Create a mocked FastMCP client."""

    mock_client = MagicMock()

    mock_client.__aenter__ = AsyncMock(
        return_value=mock_client
    )

    mock_client.__aexit__ = AsyncMock(
        return_value=False
    )

    mock_client.list_tools = AsyncMock(
        return_value=[]
    )

    mock_client.call_tool = AsyncMock(
        return_value=MagicMock(data="Test response")
    )

    return mock_client


# --------------------------------------------------
# Test 1: Establish MCP connection
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_connect(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()
        mock_client_class.return_value = mock_client

        client = MCPClient("mcp_server/server.py")

        await client.connect()

        assert client._client is mock_client
        mock_client.__aenter__.assert_awaited_once()

        await client.disconnect()

    asyncio.run(run_test())


# --------------------------------------------------
# Test 2: Discover MCP tools
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_list_tools(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()

        mock_client.list_tools.return_value = [
            MagicMock(name="health_check"),
            MagicMock(name="search_internet"),
        ]

        # Set explicit tool names.
        mock_client.list_tools.return_value[0].name = "health_check"
        mock_client.list_tools.return_value[1].name = "search_internet"

        mock_client_class.return_value = mock_client

        async with MCPClient("mcp_server/server.py") as client:

            tools = await client.list_tools()

            assert len(tools) == 2
            assert tools[0].name == "health_check"
            assert tools[1].name == "search_internet"

            mock_client.list_tools.assert_awaited_once()

    asyncio.run(run_test())


# --------------------------------------------------
# Test 3: Invoke MCP tool
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_call_tool(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()
        mock_client_class.return_value = mock_client

        async with MCPClient("mcp_server/server.py") as client:

            result = await client.call_tool(
                "health_check",
                {},
            )

            assert result.data == "Test response"

            mock_client.call_tool.assert_awaited_once_with(
                "health_check",
                {},
            )

    asyncio.run(run_test())


# --------------------------------------------------
# Test 4: Tool invocation without arguments
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_call_tool_without_arguments(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()
        mock_client_class.return_value = mock_client

        async with MCPClient("mcp_server/server.py") as client:

            await client.call_tool("health_check")

            mock_client.call_tool.assert_awaited_once_with(
                "health_check",
                {},
            )

    asyncio.run(run_test())


# --------------------------------------------------
# Test 5: Reject tool discovery without connection
# --------------------------------------------------

def test_mcp_client_list_tools_without_connection():

    async def run_test():

        client = MCPClient("mcp_server/server.py")

        with pytest.raises(RuntimeError, match="not connected"):
            await client.list_tools()

    asyncio.run(run_test())


# --------------------------------------------------
# Test 6: Reject tool invocation without connection
# --------------------------------------------------

def test_mcp_client_call_tool_without_connection():

    async def run_test():

        client = MCPClient("mcp_server/server.py")

        with pytest.raises(RuntimeError, match="not connected"):
            await client.call_tool("health_check")

    asyncio.run(run_test())


# --------------------------------------------------
# Test 7: Close MCP connection
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_disconnect(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()
        mock_client_class.return_value = mock_client

        client = MCPClient("mcp_server/server.py")

        await client.connect()
        await client.disconnect()

        assert client._client is None
        mock_client.__aexit__.assert_awaited_once()

    asyncio.run(run_test())


# --------------------------------------------------
# Test 8: Prevent duplicate connection
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_rejects_duplicate_connection(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()
        mock_client_class.return_value = mock_client

        client = MCPClient("mcp_server/server.py")

        await client.connect()

        with pytest.raises(RuntimeError, match="already connected"):
            await client.connect()

        await client.disconnect()

    asyncio.run(run_test())


# --------------------------------------------------
# Test 9: Disconnect when an exception occurs
# --------------------------------------------------

@patch("agent.mcp_client.Client")
def test_mcp_client_disconnect_on_exception(mock_client_class):

    async def run_test():

        mock_client = create_mock_client()
        mock_client_class.return_value = mock_client

        client = MCPClient("mcp_server/server.py")

        with pytest.raises(ValueError, match="Simulated failure"):

            async with client:

                assert client._client is mock_client

                raise ValueError("Simulated failure")

        # Verify that the connection was closed.
        assert client._client is None
        mock_client.__aexit__.assert_awaited_once()

    asyncio.run(run_test())

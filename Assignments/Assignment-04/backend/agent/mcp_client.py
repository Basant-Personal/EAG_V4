
from pathlib import Path

from fastmcp import Client


class MCPClient:
    """
    Reusable asynchronous client for communicating
    with the Mutual Fund Research MCP Server.
    """

    def __init__(self, server_path: str | Path):
        self.server_path = Path(server_path).resolve()
        self._client = None

    async def connect(self):
        """Establish connection with the MCP server."""

        if self._client is not None:
            raise RuntimeError("MCP client is already connected.")

        client = Client(self.server_path)
        await client.__aenter__()

        self._client = client
        return self

    async def disconnect(self):
        """Close the MCP server connection."""

        if self._client is not None:
            client = self._client
            self._client = None
            await client.__aexit__(None, None, None)

    async def list_tools(self):
        """Discover tools exposed by the MCP server."""

        if self._client is None:
            raise RuntimeError("MCP client is not connected.")

        return await self._client.list_tools()

    async def call_tool(self, tool_name: str, arguments: dict | None = None):
        """Invoke an MCP tool and return its result."""

        if self._client is None:
            raise RuntimeError("MCP client is not connected.")

        return await self._client.call_tool(
            tool_name,
            arguments or {},
        )

    async def __aenter__(self):
        """Support async context manager usage."""

        return await self.connect()

    async def __aexit__(self, exc_type, exc_value, traceback):
        """Ensure connection is closed when leaving context."""

        await self.disconnect()

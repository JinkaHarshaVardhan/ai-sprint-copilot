from fastmcp import FastMCP

from mcp_server.tools import (
    register_tools
)

mcp = FastMCP(
    name="AI Sprint Copilot"
)

register_tools(mcp)


if __name__ == "__main__":

    mcp.run()

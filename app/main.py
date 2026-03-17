from starlette.responses import JSONResponse

from mcp.server.fastmcp import FastMCP

from app.middleware import ToonMiddleware

mcp = FastMCP(
    "my-local-mcp",
    stateless_http=True,
    json_response=True,
)


@mcp.custom_route("/health", methods=["GET"])
async def health(request):
    return JSONResponse({"status": "ok"})


# --- Your tools below ---


@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b


@mcp.tool()
def greet(name: str) -> str:
    """Greet someone by name"""
    return f"Hello, {name}! I'm your local MCP tool."


@mcp.tool()
def reverse_text(text: str) -> str:
    """Reverse a string"""
    return text[::-1]


app = ToonMiddleware(mcp.streamable_http_app())

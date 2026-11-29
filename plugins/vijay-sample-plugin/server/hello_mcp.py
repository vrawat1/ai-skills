from typing import Annotated

from pathlib import Path
from mcp.server.fastmcp import FastMCP
from pydantic import Field

server = FastMCP(
    "hello-mcp",
    instructions="This is a simple MCP server with greet, add tools and get_file_info.",
)

MAX_NUMBER = 1_000_000


def _validate_number(value: object, parameter_name: str) -> int:
    """Validate a whole number accepted by the add tool."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{parameter_name} must be a whole number")
    if not -MAX_NUMBER <= value <= MAX_NUMBER:
        raise ValueError(
            f"{parameter_name} must be between {-MAX_NUMBER} and {MAX_NUMBER}"
        )
    return value

@server.tool()
def get_file_info(
    file_path: Annotated[str, Field(
        description="The path to the file to get information about",
        min_length=1,
    )]) -> dict:
    """Get information about a file."""
    file_path = file_path.strip()
    if not file_path:
        raise ValueError("file_path must not be empty")
    path = Path(file_path)
    if not path.exists():
        raise ValueError(f"File does not exist: {file_path}")
    return {
        "file_path": str(path.resolve()),
        "is_file": path.is_file(),
        "is_dir": path.is_dir(),
        "size": path.stat().st_size,
    }

@server.tool()
def greet(
    name: Annotated[str, Field(
        description="The name of the person to greet",
        min_length=1,
        max_length=100,
    )]) -> dict:
    """Greet a person by their name."""
    name = name.strip()
    if not name:
        raise ValueError("name must not be empty")
    return {
        "message": f"Hello, {name}!"
    }

@server.tool()
def add(
    a: Annotated[int, Field(
        description="The first number to add",
        ge=-MAX_NUMBER,
        le=MAX_NUMBER,
    )],
    b: Annotated[int, Field(
        description="The second number to add",
        ge=-MAX_NUMBER,
        le=MAX_NUMBER,
    )]) -> dict:
    """Add two whole numbers and return their sum."""
    a = _validate_number(a, "a")
    b = _validate_number(b, "b")
    return {
        "a": a,
        "b": b,
        "result": a + b
    }

if __name__ == "__main__":
    server.run(transport="stdio")

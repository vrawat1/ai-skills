from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.shared.exceptions import McpError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))

from hello_mcp import README_RESOURCE_URI, server  # noqa: E402


class ReadmeResourceTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovers_and_reads_readme_over_stdio_from_another_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            params = StdioServerParameters(
                command=sys.executable,
                args=[str(ROOT / "server" / "hello_mcp.py")],
                cwd=directory,
            )
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    initialized = await session.initialize()
                    self.assertIsNotNone(initialized.capabilities.resources)
                    resources = (await session.list_resources()).resources
                    resource = next(r for r in resources if str(r.uri) == README_RESOURCE_URI)
                    self.assertEqual(resource.name, "plugin_readme")
                    self.assertEqual(resource.mimeType, "text/markdown")
                    result = await session.read_resource(README_RESOURCE_URI)
                    self.assertEqual(len(result.contents), 1)
                    self.assertEqual(str(result.contents[0].uri), README_RESOURCE_URI)
                    self.assertEqual(result.contents[0].mimeType, "text/markdown")
                    self.assertEqual(result.contents[0].text, (ROOT / "README.md").read_text(encoding="utf-8"))
                    tools = (await session.list_tools()).tools
                    self.assertNotIn("read_plugin_readme", [t.name for t in tools])
                    with self.assertRaises(McpError):
                        await session.read_resource("docs://vijay-sample-plugin/missing")

    async def test_each_read_loads_the_current_contents(self):
        with tempfile.TemporaryDirectory() as directory:
            readme = Path(directory) / "README.md"
            with patch("hello_mcp.README_PATH", readme):
                for text in ("# First version\n", "# Updated café\n"):
                    readme.write_text(text, encoding="utf-8")
                    contents = list(await server.read_resource(README_RESOURCE_URI))
                    self.assertEqual(contents[0].content, text)


if __name__ == "__main__":
    unittest.main()

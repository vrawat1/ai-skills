import asyncio
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))

from hello_mcp import MAX_TEXT_BYTES, read_text_file, server  # noqa: E402


class ReadTextFileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.path = self.root / "notes.txt"

    def test_reads_utf8_without_modifying_the_file(self):
        original = "Hello, café!\r\nनमस्ते\n".encode("utf-8")
        self.path.write_bytes(original)
        self.assertEqual(read_text_file(str(self.path)), {
            "file_path": str(self.path),
            "content": original.decode("utf-8"),
            "bytes_returned": len(original),
            "truncated": False,
        })
        self.assertEqual(self.path.read_bytes(), original)

    def test_empty_file_and_exact_limit_are_not_truncated(self):
        for data in (b"", b"12345"):
            with self.subTest(data=data):
                self.path.write_bytes(data)
                result = read_text_file(str(self.path), max_bytes=5)
                self.assertEqual(result["content"], data.decode())
                self.assertFalse(result["truncated"])

    def test_truncates_without_splitting_a_utf8_character(self):
        self.path.write_text("A€B", encoding="utf-8")
        result = read_text_file(str(self.path), max_bytes=3)
        self.assertEqual(result["content"], "A")
        self.assertEqual(result["bytes_returned"], 1)
        self.assertTrue(result["truncated"])

    def test_rejects_binary_and_invalid_utf8(self):
        for data, message in ((b"ZIP\x00data", "binary"), (b"\xff", "UTF-8")):
            with self.subTest(data=data):
                self.path.write_bytes(data)
                with self.assertRaisesRegex(ValueError, message):
                    read_text_file(str(self.path))

    def test_rejects_blank_missing_and_directory_paths(self):
        for path, message in (("  ", "empty"), (str(self.path), "does not exist"),
                              (str(self.root), "directory")):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, message):
                    read_text_file(path)

    def test_rejects_invalid_limits_on_direct_calls(self):
        for limit in (0, -1, MAX_TEXT_BYTES + 1, True, 1.5, "5"):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "max_bytes"):
                    read_text_file(str(self.path), max_bytes=limit)

    def test_reports_permission_errors(self):
        self.path.write_text("hello", encoding="utf-8")
        with patch.object(Path, "open", side_effect=PermissionError("denied")):
            with self.assertRaisesRegex(ValueError, "Permission denied"):
                read_text_file(str(self.path))

    def test_registers_read_only_tool_and_bounded_input_schema(self):
        tools = asyncio.run(server.list_tools())
        tool = next(tool for tool in tools if tool.name == "read_text_file")
        self.assertTrue(tool.annotations.readOnlyHint)
        self.assertFalse(tool.annotations.openWorldHint)
        schema = tool.inputSchema["properties"]["max_bytes"]
        self.assertEqual(schema["minimum"], 1)
        self.assertEqual(schema["maximum"], MAX_TEXT_BYTES)
        self.assertEqual(schema["default"], 10_000)


if __name__ == "__main__":
    unittest.main()

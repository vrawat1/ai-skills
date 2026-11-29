import sys
import unittest
from typing import Annotated

from pathlib import Path
from mcp.server.fastmcp import FastMCP
from pydantic import Field

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))

from hello_mcp import MAX_NUMBER, add, greet, get_file_info  # noqa: E402


class HelloMcpTests(unittest.TestCase):
    def test_add_returns_the_sum(self) -> None:
        self.assertEqual(
            add(3, 4),
            {"a": 3, "b": 4, "result": 7},
        )

    def test_add_rejects_a_number_outside_the_allowed_range(self) -> None:
        with self.assertRaisesRegex(ValueError, "a must be between"):
            add(MAX_NUMBER + 1, 4)

    def test_greet_rejects_an_empty_name(self) -> None:
        with self.assertRaisesRegex(ValueError, "name must not be empty"):
            greet("   ")

    def test_get_file_info_rejects_an_empty_file_path(self) -> None:
        with self.assertRaisesRegex(ValueError, "file_path must not be empty"):
            get_file_info("   ")

    def test_get_file_info_returns_correct_file_info(self) -> None:
        result = get_file_info(
        "/Users/vijayrawat/vijay/MessageCenter/perf-proc"
        )

        self.assertEqual(
            result["file_path"], 
            "/Users/vijayrawat/vijay/MessageCenter/perf-proc",
        )
        self.assertFalse(result["is_file"])
        self.assertTrue(result["is_dir"])   
        self.assertIsInstance(result["size"], int)
        self.assertGreaterEqual(result["size"], 0)      
         
if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

from mcp import Client, StdioServerParameters


class MCPReleaseTests(unittest.IsolatedAsyncioTestCase):
    async def test_client_discovers_and_calls_release_tool(self):
        server = StdioServerParameters(
            command=sys.executable,
            args=["-m", "recon.mcp_server"],
            cwd=Path(__file__).resolve().parent.parent,
            # Exercise the fallback without using a paid model in the tests.
            env={"PATH": ""},
        )
        arguments = {
            "question": "My billing fix is ready. Can I merge it this Friday?",
            "release_date": "2026-12-04",
        }

        async with Client(server, read_timeout_seconds=10) as client:
            tools = await client.list_tools()
            self.assertEqual([tool.name for tool in tools.tools], ["check_release"])

            result = await client.call_tool("check_release", arguments)
            self.assertFalse(result.is_error)
            self.assertEqual(result.structured_content["decision"]["status"], "signoff_required")
            self.assertEqual(result.structured_content["follow_up_source"], "fallback")

            arguments["on_call_signoff_recorded"] = True
            result = await client.call_tool("check_release", arguments)
            self.assertFalse(result.is_error)
            self.assertEqual(result.structured_content["decision"]["status"], "friday_requirement_met")

            arguments["on_call_signoff_recorded"] = "true"
            result = await client.call_tool("check_release", arguments)
            self.assertTrue(result.is_error)

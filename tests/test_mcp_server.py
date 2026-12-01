import os
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fastapi.testclient import TestClient
from mcp import Client, StdioServerParameters

from recon.api import app


class MCPReleaseTests(unittest.IsolatedAsyncioTestCase):
    async def test_client_discovers_and_calls_release_tool(self):
        db_path = str(Path(self.enterContext(TemporaryDirectory())) / "checks.sqlite3")
        server = StdioServerParameters(
            command=sys.executable,
            args=["-m", "recon.mcp_server"],
            cwd=Path(__file__).resolve().parent.parent,
            # Exercise the fallback without using a paid model in the tests.
            env={"PATH": "", "RECON_DB_PATH": db_path},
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

        with patch.dict(os.environ, {"RECON_DB_PATH": db_path}), TestClient(app) as api:
            response = api.get("/api/checks")

        self.assertEqual(response.status_code, 200)
        approved, unconfirmed = response.json()
        self.assertEqual(approved["review"]["decision"]["status"], "friday_requirement_met")
        self.assertEqual(unconfirmed["review"]["decision"]["status"], "signoff_required")
        self.assertEqual(unconfirmed["question"], arguments["question"])

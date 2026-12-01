import asyncio
import os
import sys

from mcp import Client, StdioServerParameters

from recon.harness import PROJECT_ROOT


async def run_demo() -> None:
    env = {}
    if "RECON_DB_PATH" in os.environ:
        env["RECON_DB_PATH"] = os.environ["RECON_DB_PATH"]

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "recon.mcp_server"],
        cwd=PROJECT_ROOT,
        env=env,
    )
    question = "My billing fix is ready. Can I merge it this Friday?"
    release = {"question": question, "release_date": "2026-12-04"}
    scenarios = [
        ("Sign-off unconfirmed", release, "signoff_required"),
        (
            "Sign-off recorded",
            {**release, "on_call_signoff_recorded": True},
            "friday_requirement_met",
        ),
    ]

    async with Client(server, read_timeout_seconds=45) as client:
        for label, arguments, expected_status in scenarios:
            result = await client.call_tool("check_release", arguments)
            review = result.structured_content
            if result.is_error or review is None:
                raise RuntimeError(f"MCP release check failed for {label}: {result.content}")

            decision = review["decision"]
            if decision["status"] != expected_status:
                raise RuntimeError(f"Expected {expected_status}, received {decision['status']}")

            print(f"\n{label} ({decision['status']})")
            print(decision["message"])
            print(f"Source: {decision['policy_source']}")
            if review["follow_up"]:
                print(f"Follow-up ({review['follow_up_source']}): {review['follow_up']}")


if __name__ == "__main__":
    asyncio.run(run_demo())

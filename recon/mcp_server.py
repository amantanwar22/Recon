from datetime import date
from typing import Annotated

from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field, StrictBool

from recon.harness import ReleaseReview, review_release
from recon.history import save_check


mcp = MCPServer("Recon")


@mcp.tool(annotations=ToolAnnotations(destructive_hint=False))
def check_release(
    question: Annotated[str, Field(min_length=1, description="The engineer's release question.")],
    release_date: Annotated[
        date, Field(description="Planned production release date in Northwind's calendar (YYYY-MM-DD).")
    ],
    on_call_signoff_recorded: Annotated[
        StrictBool, Field(description="True only if on-call sign-off is explicitly recorded for this release.")
    ] = False,
) -> ReleaseReview:
    """Check Northwind's Friday release policy before advising someone about a production release.

    Ask for the planned date if it's unclear. Omit sign-off if it's unconfirmed.
    Share Recon's decision, policy source, and any follow-up question with the engineer.
    """
    review = review_release(question, release_date, on_call_signoff_recorded)
    save_check(question, release_date, on_call_signoff_recorded, review)
    return review


if __name__ == "__main__":
    mcp.run(transport="stdio")

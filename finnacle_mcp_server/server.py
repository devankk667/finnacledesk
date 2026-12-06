"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. Takes no fields."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the signed-in employee's expense claims.

    Input: none. This tool takes no input at all.
    Returns: a JSON list of the employee's expense claims, sorted newest first by expense_date.
    Each claim has these fields:
    - claim_id: the claim's ID, for example EXP-0033
    - employee_id: the employee who filed it, for example E017
    - expense_date: when the expense occurred, as YYYY-MM-DD, for example 2026-12-07
    - vendor: who was paid, for example "The Bay Leaf"
    - category: the expense type, for example "client_entertainment"
    - amount: the amount in rupees, as a number, for example 4200
    - status: "pending" or "approved"
    - decided_by: who approved it (for example "AUTO-001"), or empty if pending
    - submitted_on: when the claim was filed, as YYYY-MM-DD, for example 2026-12-08
    """
    asker = asker_id_from(ctx)
    if asker is None:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker)
    
    # Read the CSV file
    claims = []
    with open("data/expense_claims.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            claims.append(row)
    
    # Filter for the asker's claims only
    my_claims = [claim for claim in claims if claim["employee_id"] == asker]
    
    # Sort by expense_date descending (newest first)
    my_claims.sort(key=lambda claim: claim["expense_date"], reverse=True)
    
    # Convert amounts to numbers
    for claim in my_claims:
        claim["amount"] = int(claim["amount"])
    
    return json.dumps(my_claims, ensure_ascii=False)


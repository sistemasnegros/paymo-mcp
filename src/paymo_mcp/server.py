"""Paymo MCP server — exposes Paymo API as MCP tools via stdio."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .auth import get_api_key
from .paymo_client import PaymoClient
from .tools import (
    register_activity_log_tools,
    register_discussion_tools,
    register_entries_tools,
    register_estimate_tools,
    register_expense_tools,
    register_file_tools,
    register_invoice_tools,
    register_milestone_tools,
    register_project_tools,
    register_report_tools,
    register_subtask_tools,
    register_task_tools,
)


def main() -> None:
    """Entry point for uvx / console script."""
    api_key = get_api_key()
    client = PaymoClient(api_key)

    server = FastMCP("paymo-mcp")

    register_entries_tools(server, client)
    register_task_tools(server, client)
    register_project_tools(server, client)
    register_report_tools(server, client)
    register_invoice_tools(server, client)
    register_expense_tools(server, client)
    register_estimate_tools(server, client)
    register_subtask_tools(server, client)
    register_milestone_tools(server, client)
    register_discussion_tools(server, client)
    register_activity_log_tools(server, client)
    register_file_tools(server, client)

    # File-based logging for stdio transport (avoids interleaving with stdout)
    import logging
    import os

    logging.basicConfig(
        filename=os.path.join(os.environ.get("TMPDIR", "/tmp"), "paymo_mcp.log"),
        level=logging.WARNING,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    server.run(transport="stdio")


if __name__ == "__main__":
    main()

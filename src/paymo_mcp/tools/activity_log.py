"""Activity log tools — read-only audit trail."""
from __future__ import annotations

from ..paymo_client import PaymoClient


def register_activity_log_tools(server, client: PaymoClient) -> None:
    """Register activity log tools."""

    @server.tool()
    def list_activity_log(
        user_id: int | None = None,
        project_id: int | None = None,
        task_id: int | None = None,
        action: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """
        List activity log entries — who did what and when.

        All filters are optional. action values: create, update, delete
        Dates in YYYY-MM-DD format.
        """
        if limit < 1 or limit > 200:
            raise ValueError("limit must be between 1 and 200")
        if offset < 0:
            raise ValueError("offset must be >= 0")

        params = {"limit": limit, "offset": offset}
        conditions = []
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if task_id is not None:
            conditions.append(f"task_id={task_id}")
        if action:
            conditions.append(f"action={action}")
        if start_date:
            conditions.append(f"date>={start_date}")
        if end_date:
            conditions.append(f"date<={end_date}")
        if not conditions:
            raise ValueError("At least one filter is required to avoid broad scans")

        if conditions:
            params["where"] = " and ".join(conditions)
        return client.get("activity_log", params=params)

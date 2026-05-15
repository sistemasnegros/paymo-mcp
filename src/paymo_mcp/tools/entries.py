"""Time entry tools."""
from __future__ import annotations

from ..paymo_client import PaymoClient


def register_entries_tools(server, client: PaymoClient) -> None:
    """Register all time-entry tools on the given MCP server."""

    @server.tool()
    def verify_access() -> dict:
        """Verify the API key is valid by calling GET /me."""
        return client.get("me")

    @server.tool()
    def list_entries(
        task_id: int | None = None,
        project_id: int | None = None,
        user_id: int | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        include: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """
        List time entries with optional filters.

        At least one filter is recommended to avoid broad scans.
        Dates are ISO 8601 UTC timestamps.
        """
        if limit < 1 or limit > 200:
            raise ValueError("limit must be between 1 and 200")
        if offset < 0:
            raise ValueError("offset must be >= 0")

        params = {"limit": limit, "offset": offset}
        conditions = []

        if task_id is not None:
            conditions.append(f"task_id={task_id}")
        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if start_date and end_date:
            interval = f'("{start_date}","{end_date}")'
            conditions.append(f"time_interval in {interval}")
        elif start_date or end_date:
            raise ValueError("Provide both start_date and end_date together")

        if not conditions:
            raise ValueError("At least one filter is required to avoid broad scans")

        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include

        return client.get("entries", params=params)

    @server.tool()
    def get_entry(entry_id: int, include: str | None = None) -> dict:
        """Get a single time entry by ID."""
        params = {"include": include} if include else None
        return client.get(f"entries/{entry_id}", params=params)

    @server.tool()
    def create_entry(
        task_id: int,
        date: str | None = None,
        duration: int | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        description: str | None = None,
        user_id: int | None = None,
    ) -> dict:
        """
        Create a time entry.

        Requires task_id plus one of:
        - date (YYYY-MM-DD) + duration (seconds)
        - start_time + end_time (ISO 8601 UTC)

        duration is in seconds: 3600 = 1 hour, 7200 = 2 hours.
        """
        payload = {"task_id": task_id}
        if date and duration:
            payload["date"] = date
            payload["duration"] = duration
        elif start_time and end_time:
            payload["start_time"] = start_time
            payload["end_time"] = end_time
        else:
            raise ValueError(
                "Provide either date+duration or start_time+end_time"
            )
        if description:
            payload["description"] = description
        if user_id:
            payload["user_id"] = user_id
        return client.post("entries", data=payload)

    @server.tool()
    def update_entry(
        entry_id: int,
        duration: int | None = None,
        end_time: str | None = None,
        description: str | None = None,
    ) -> dict:
        """
        Update a time entry.

        For entries created with start_time/end_time, update end_time (not duration).
        For entries created with date+duration, update duration.
        """
        payload = {}
        if duration is not None:
            payload["duration"] = duration
        if end_time:
            payload["end_time"] = end_time
        if description is not None:
            payload["description"] = description
        return client.put(f"entries/{entry_id}", data=payload)

    @server.tool()
    def delete_entry(entry_id: int) -> dict:
        """Delete a time entry. Use when the entry is wrong and must be removed."""
        return client.delete(f"entries/{entry_id}")

    @server.tool()
    def start_timer(
        task_id: int,
        user_id: int,
        description: str | None = None,
        start_time: str | None = None,
    ) -> dict:
        """
        Start a running timer on a task.

        Creates an entry with start_time but no end_time.
        A user can only have one running timer at a time (409 Conflict if another exists).
        """
        payload = {"task_id": task_id, "user_id": user_id}
        if description:
            payload["description"] = description
        payload["start_time"] = start_time or "now"
        return client.post("entries", data=payload)

    @server.tool()
    def stop_timer(entry_id: int, end_time: str | None = None) -> dict:
        """
        Stop a running timer by adding an end_time.

        If end_time is not provided, uses current time.
        """
        payload = {}
        if end_time:
            payload["end_time"] = end_time
        else:
            from datetime import datetime, timezone
            payload["end_time"] = datetime.now(timezone.utc).isoformat()
        return client.put(f"entries/{entry_id}", data=payload)

    @server.tool()
    def list_running_timer(user_id: int) -> dict:
        """List the currently running timer for a user."""
        params = {"where": f"user_id={user_id} and end_time=null", "limit": 1, "offset": 0}
        return client.get("entries", params=params)

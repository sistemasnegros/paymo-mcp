"""Task tools."""
from __future__ import annotations

from ..paymo_client import PaymoClient


def register_task_tools(server, client: PaymoClient) -> None:
    """Register all task tools on the given MCP server."""

    @server.tool()
    def list_tasks(
        project_id: int | None = None,
        tasklist_id: int | None = None,
        complete: bool | None = None,
        user_id: int | None = None,
        include: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """
        List tasks with optional filters.

        At least one filter is recommended to avoid broad scans.
        """
        if limit < 1 or limit > 200:
            raise ValueError("limit must be between 1 and 200")
        if offset < 0:
            raise ValueError("offset must be >= 0")

        params = {"limit": limit, "offset": offset}
        conditions = []

        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if tasklist_id is not None:
            conditions.append(f"tasklist_id={tasklist_id}")
        if complete is not None:
            conditions.append(f"complete={str(complete).lower()}")
        if user_id is not None:
            conditions.append(f"users={user_id}")

        if not conditions:
            raise ValueError("At least one filter is required to avoid broad scans")

        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include

        return client.get("tasks", params=params)

    @server.tool()
    def get_task(task_id: int, include: str | None = None) -> dict:
        """Get a single task by ID. Use include=project or include=tasklist to avoid extra calls."""
        params = {"include": include} if include else None
        return client.get(f"tasks/{task_id}", params=params)

    @server.tool()
    def create_task(
        name: str,
        project_id: int | None = None,
        tasklist_id: int | None = None,
        description: str | None = None,
        users: list[int] | None = None,
        due_date: str | None = None,
        billable: bool | None = None,
        price_per_hour: float | None = None,
        priority: int | None = None,
    ) -> dict:
        """
        Create a task.

        Required: name + (tasklist_id or project_id).

        priority values: 100=critical, 75=high, 50=normal, 25=low.
        billable=True with price_per_hour sets hourly billing.
        """
        if not project_id and not tasklist_id:
            raise ValueError("Either project_id or tasklist_id is required")
        if not name:
            raise ValueError("name is required")

        payload: dict = {"name": name}
        if project_id:
            payload["project_id"] = project_id
        if tasklist_id:
            payload["tasklist_id"] = tasklist_id
        if description:
            payload["description"] = description
        if users:
            payload["users"] = users
        if due_date:
            payload["due_date"] = due_date
        if billable is not None:
            payload["billable"] = billable
        if price_per_hour is not None:
            payload["price_per_hour"] = price_per_hour
        if priority is not None:
            payload["priority"] = priority

        return client.post("tasks", data=payload)

    @server.tool()
    def update_task(
        task_id: int,
        name: str | None = None,
        description: str | None = None,
        users: list[int] | None = None,
        due_date: str | None = None,
        priority: int | None = None,
        status_id: int | None = None,
        complete: bool | None = None,
    ) -> dict:
        """
        Update a task.

        Send only the fields you want to change.
        priority: 100=critical, 75=high, 50=normal, 25=low.
        """
        payload = {}
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        if users is not None:
            payload["users"] = users
        if due_date is not None:
            payload["due_date"] = due_date
        if priority is not None:
            payload["priority"] = priority
        if status_id is not None:
            payload["status_id"] = status_id
        if complete is not None:
            payload["complete"] = complete

        return client.put(f"tasks/{task_id}", data=payload)

    @server.tool()
    def delete_task(task_id: int) -> dict:
        """Delete a task. WARNING: also deletes all time entries logged for this task."""
        return client.delete(f"tasks/{task_id}")

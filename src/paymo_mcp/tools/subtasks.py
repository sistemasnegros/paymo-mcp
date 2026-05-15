"""Subtask tools."""
from __future__ import annotations

from typing import Any

from ..paymo_client import PaymoClient


def register_subtask_tools(server, client: PaymoClient) -> None:
    """Register subtask tools."""

    @server.tool()
    def list_subtasks(
        task_id: int | None = None,
        complete: bool | None = None,
        user_id: int | None = None,
        project_id: int | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List subtasks. Filter by task, completion status, user, or project.

        task_id: list subtasks for a specific task
        complete=false: list only incomplete subtasks
        """
        params = {}
        conditions = []
        if task_id is not None:
            conditions.append(f"task_id={task_id}")
        if complete is not None:
            val = "true" if complete else "false"
            conditions.append(f"complete={val}")
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("subtasks", params=params)

    @server.tool()
    def get_subtask(subtask_id: int, include: str | None = None) -> dict:
        """Get a single subtask by ID."""
        params = {"include": include} if include else None
        return client.get(f"subtasks/{subtask_id}", params=params)

    @server.tool()
    def create_subtask(
        name: str,
        task_id: int,
        user_id: int | None = None,
    ) -> dict:
        """
        Create a subtask.

        Required: name, task_id
        """
        payload: dict[str, Any] = {
            "name": name,
            "task_id": task_id,
        }
        if user_id is not None:
            payload["user_id"] = user_id
        return client.post("subtasks", data=payload)

    @server.tool()
    def update_subtask(
        subtask_id: int,
        name: str | None = None,
        complete: bool | None = None,
    ) -> dict:
        """
        Update a subtask.

        Send only the fields to change.
        To mark complete: complete=true
        """
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if complete is not None:
            payload["complete"] = complete
        return client.post(f"subtasks/{subtask_id}", data=payload)

    @server.tool()
    def delete_subtask(subtask_id: int) -> dict:
        """Delete a subtask."""
        return client.delete(f"subtasks/{subtask_id}")
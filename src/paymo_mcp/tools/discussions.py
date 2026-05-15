"""Discussion tools."""
from __future__ import annotations

from typing import Any

from ..paymo_client import PaymoClient


def register_discussion_tools(server, client: PaymoClient) -> None:
    """Register discussion tools."""

    @server.tool()
    def list_discussions(
        project_id: int | None = None,
        user_id: int | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List discussions. Filter by project or user.

        project_id: list discussions from a specific project
        user_id: list discussions started by a user
        """
        params = {}
        conditions = []
        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("discussions", params=params)

    @server.tool()
    def get_discussion(
        discussion_id: int,
        include: str | None = None,
    ) -> dict:
        """
        Get a single discussion by ID.

        include=files — list attached files
        include=thread.comments — list all comments in the discussion thread
        """
        params = {"include": include} if include else None
        return client.get(f"discussions/{discussion_id}", params=params)

    @server.tool()
    def create_discussion(
        name: str,
        project_id: int,
        description: str | None = None,
    ) -> dict:
        """
        Create a discussion.

        Required: name, project_id
        """
        payload: dict[str, Any] = {
            "name": name,
            "project_id": project_id,
        }
        if description is not None:
            payload["description"] = description
        return client.post("discussions", data=payload)

    @server.tool()
    def update_discussion(
        discussion_id: int,
        name: str | None = None,
        description: str | None = None,
    ) -> dict:
        """
        Update a discussion.

        Send only the fields to change.
        """
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        return client.post(f"discussions/{discussion_id}", data=payload)

    @server.tool()
    def delete_discussion(discussion_id: int) -> dict:
        """
        Delete a discussion.

        WARNING: Deleting a discussion also deletes all its comments.
        """
        return client.delete(f"discussions/{discussion_id}")
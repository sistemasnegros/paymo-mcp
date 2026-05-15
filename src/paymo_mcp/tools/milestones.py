"""Milestone tools."""
from __future__ import annotations

from typing import Any

from ..paymo_client import PaymoClient


def register_milestone_tools(server, client: PaymoClient) -> None:
    """Register milestone tools."""

    @server.tool()
    def list_milestones(
        project_id: int | None = None,
        user_id: int | None = None,
        complete: bool | None = None,
        due_date: str | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List milestones. Filter by project, user, completion status, or due date.

        Examples:
        - due_date="2025-09-01" — milestones due on that date
        - due_date>2025-12-15 and complete=false — overdue and incomplete
        """
        params = {}
        conditions = []
        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if complete is not None:
            val = "true" if complete else "false"
            conditions.append(f"complete={val}")
        if due_date:
            conditions.append(f"due_date={due_date}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("milestones", params=params)

    @server.tool()
    def get_milestone(milestone_id: int, include: str | None = None) -> dict:
        """Get a single milestone by ID."""
        params = {"include": include} if include else None
        return client.get(f"milestones/{milestone_id}", params=params)

    @server.tool()
    def create_milestone(
        name: str,
        project_id: int,
        due_date: str,
        user_id: int | None = None,
        send_reminder: int | None = None,
    ) -> dict:
        """
        Create a milestone.

        Required: name, project_id, due_date (YYYY-MM-DD)
        send_reminder: hours before due_date to send reminder (0 = no reminder)
        """
        payload: dict[str, Any] = {
            "name": name,
            "project_id": project_id,
            "due_date": due_date,
        }
        if user_id is not None:
            payload["user_id"] = user_id
        if send_reminder is not None:
            payload["send_reminder"] = send_reminder
        return client.post("milestones", data=payload)

    @server.tool()
    def update_milestone(
        milestone_id: int,
        name: str | None = None,
        due_date: str | None = None,
        complete: bool | None = None,
        user_id: int | None = None,
        send_reminder: int | None = None,
    ) -> dict:
        """
        Update a milestone.

        To mark complete: complete=true
        """
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if due_date is not None:
            payload["due_date"] = due_date
        if complete is not None:
            payload["complete"] = complete
        if user_id is not None:
            payload["user_id"] = user_id
        if send_reminder is not None:
            payload["send_reminder"] = send_reminder
        return client.post(f"milestones/{milestone_id}", data=payload)

    @server.tool()
    def complete_milestone(milestone_id: int) -> dict:
        """Mark a milestone as complete."""
        return client.post(f"milestones/{milestone_id}", data={"complete": True})

    @server.tool()
    def delete_milestone(milestone_id: int) -> dict:
        """Delete a milestone."""
        return client.delete(f"milestones/{milestone_id}")
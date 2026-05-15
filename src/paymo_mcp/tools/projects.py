"""Project, tasklist, client, and user tools."""
from __future__ import annotations

from ..paymo_client import PaymoClient


def register_project_tools(server, client: PaymoClient) -> None:
    """Register project, tasklist, client, and user tools."""

    # ── Projects ────────────────────────────────────────────────────────────────

    @server.tool()
    def list_projects(
        complete: bool | None = None,
        include: str | None = None,
    ) -> dict:
        """List all projects."""
        params = {}
        if complete is not None:
            params["where"] = f"complete={str(complete).lower()}"
        if include:
            params["include"] = include
        return client.get("projects", params=params)

    @server.tool()
    def get_project(project_id: int, include: str | None = None) -> dict:
        """Get a project by ID."""
        params = {"include": include} if include else None
        return client.get(f"projects/{project_id}", params=params)

    # ── Task lists ─────────────────────────────────────────────────────────────

    @server.tool()
    def list_tasklists(
        project_id: int | None = None,
        include: str | None = None,
    ) -> dict:
        """List task lists, optionally filtered by project."""
        params = {}
        if project_id is not None:
            params["where"] = f"project_id={project_id}"
        if include:
            params["include"] = include
        return client.get("tasklists", params=params)

    @server.tool()
    def get_tasklist(tasklist_id: int, include: str | None = None) -> dict:
        """Get a task list by ID."""
        params = {"include": include} if include else None
        return client.get(f"tasklists/{tasklist_id}", params=params)

    # ── Clients ────────────────────────────────────────────────────────────────

    @server.tool()
    def list_clients(
        name: str | None = None,
        include: str | None = None,
    ) -> dict:
        """List clients, optionally filtered by name."""
        params = {}
        if name:
            params["where"] = f"name like '%{name}%'"
        if include:
            params["include"] = include
        return client.get("clients", params=params)

    @server.tool()
    def get_client(client_id: int, include: str | None = None) -> dict:
        """Get a client by ID."""
        params = {"include": include} if include else None
        return client.get(f"clients/{client_id}", params=params)

    # ── Users ──────────────────────────────────────────────────────────────────

    @server.tool()
    def list_users(
        include: str | None = None,
    ) -> dict:
        """List all users in the company."""
        params = {"include": include} if include else None
        return client.get("users", params=params)

    @server.tool()
    def get_user(user_id: int, include: str | None = None) -> dict:
        """Get a user by ID."""
        params = {"include": include} if include else None
        return client.get(f"users/{user_id}", params=params)

    # ── Company ───────────────────────────────────────────────────────────────

    @server.tool()
    def get_company(include: str | None = None) -> dict:
        """Get the company for the authenticated user."""
        params = {"include": include} if include else None
        return client.get("company", params=params)
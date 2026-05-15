"""File tools (upload, attach, list, update, delete)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from ..paymo_client import PaymoClient


def _attachment_fields(
    project_id: int | None = None,
    task_id: int | None = None,
    discussion_id: int | None = None,
    comment_id: int | None = None,
) -> dict[str, int]:
    fields: dict[str, int] = {}
    if project_id is not None:
        fields["project_id"] = project_id
    if task_id is not None:
        fields["task_id"] = task_id
    if discussion_id is not None:
        fields["discussion_id"] = discussion_id
    if comment_id is not None:
        fields["comment_id"] = comment_id
    return fields


def register_file_tools(server, client: PaymoClient) -> None:
    """Register file tools."""

    @server.tool()
    def _list_files(
        project_id: int | None = None,
        task_id: int | None = None,
        discussion_id: int | None = None,
        comment_id: int | None = None,
        include: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """List files with required parent filter to avoid broad scans."""
        if limit < 1 or limit > 200:
            raise ValueError("limit must be between 1 and 200")
        if offset < 0:
            raise ValueError("offset must be >= 0")

        fields = _attachment_fields(project_id, task_id, discussion_id, comment_id)
        if not fields:
            raise ValueError("At least one parent filter is required: project_id, task_id, discussion_id, comment_id")

        conditions = [f"{key}={value}" for key, value in fields.items()]
        params: dict[str, Any] = {
            "where": " and ".join(conditions),
            "limit": limit,
            "offset": offset,
        }
        if include:
            params["include"] = include
        return client.get("files", params=params)

    @server.tool()
    def _get_file(file_id: int, include: str | None = None) -> dict:
        """Get a file by ID."""
        params = {"include": include} if include else None
        return client.get(f"files/{file_id}", params=params)

    @server.tool()
    def _upload_file(
        file_path: str,
        project_id: int | None = None,
        task_id: int | None = None,
        discussion_id: int | None = None,
        comment_id: int | None = None,
    ) -> dict:
        """Upload a file (multipart/form-data), optionally attaching it."""
        if not file_path:
            raise ValueError("file_path is required")

        if not Path(file_path).exists():
            raise ValueError(f"File not found: {file_path}")

        fields = _attachment_fields(project_id, task_id, discussion_id, comment_id)
        return client.upload_file(file_path=file_path, fields=fields)

    @server.tool()
    def _update_file(
        file_id: int,
        original_filename: str | None = None,
        description: str | None = None,
    ) -> dict:
        """Update file metadata (name/description)."""
        payload: dict[str, Any] = {}
        if original_filename is not None:
            payload["original_filename"] = original_filename
        if description is not None:
            payload["description"] = description
        if not payload:
            raise ValueError("Provide at least one field to update")
        return client.put(f"files/{file_id}", data=payload)

    @server.tool()
    def _attach_file(
        file_id: int,
        token: str,
        project_id: int | None = None,
        task_id: int | None = None,
        discussion_id: int | None = None,
        comment_id: int | None = None,
    ) -> dict:
        """Attach a previously uploaded temporary file using its token."""
        if not token:
            raise ValueError("token is required")

        fields = _attachment_fields(project_id, task_id, discussion_id, comment_id)
        if not fields:
            raise ValueError("A target is required: project_id, task_id, discussion_id, or comment_id")

        payload: dict[str, Any] = {"token": token}
        payload.update(fields)
        return client.put(f"files/{file_id}", data=payload)

    @server.tool()
    def _delete_file(file_id: int) -> dict:
        """Delete a file."""
        return client.delete(f"files/{file_id}")

    # Expose for testing
    return locals()

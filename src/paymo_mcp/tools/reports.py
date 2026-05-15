"""Reporting tools — static, live, and temp reports."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from ..paymo_client import PaymoClient


def register_report_tools(server, client: PaymoClient) -> None:
    """Register all report tools on the given MCP server."""

    # Valid values used across tools
    REPORT_TYPES = ("static", "live", "temp")
    DATE_INTERVALS = (
        "today", "yesterday", "this_month", "last_month",
        "this_week", "last_week", "this_year", "last_year", "all_time",
    )
    INCLUDE_OPTIONS = (
        "days", "clients", "users", "projects",
        "tasklists", "tasks", "billed", "entries",
    )

    @server.tool()
    def list_reports(
        report_type: str | None = None,
        user_id: int | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List reports. Optionally filter by type (static, live, temp) or user.

        To list only static reports: report_type="static"
        To list reports created by a user: user_id=123
        """
        params = {}
        conditions = []
        if report_type:
            conditions.append(f"type={report_type}")
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("reports", params=params)

    @server.tool()
    def get_report(report_id: int, include: str | None = None) -> dict:
        """Get a single report by ID. Includes full content (entries, tasks, etc.)."""
        params = {"include": include} if include else None
        return client.get(f"reports/{report_id}", params=params)

    @server.tool()
    def create_report(
        report_type: str,
        name: str | None = None,
        date_interval: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        projects: str = "all_active",
        clients: str = "all",
        users: str = "all",
        include_days: bool = False,
        include_clients: bool = False,
        include_users: bool = False,
        include_projects: bool = True,
        include_tasklists: bool = True,
        include_tasks: bool = True,
        include_billed: bool = False,
        include_entries: bool = True,
        exclude_billed_entries: bool = False,
        exclude_nonbillable_tasks: bool = False,
        exclude_nonbillable_projects: bool = False,
        display_costs: bool = False,
        display_charts: bool = False,
        display_entries_descriptions: bool = True,
        display_tasks_descriptions: bool = False,
        display_projects_descriptions: bool = False,
        display_projects_budgets: bool = False,
        enable_time_rounding: bool = False,
        rounding_step: int | None = None,
    ) -> dict:
        """
        Create a report.

        report_type is required and must be one of: static, live, temp

        date_interval (optional) predefines the date range:
          today | yesterday | this_month | last_month |
          this_week | last_week | this_year | last_year | all_time

        If date_interval is not set, provide start_date and end_date as
        Unix timestamps (int) or ISO 8601 strings.

        projects: "all_active" (default), "all", "all_archived",
                 or "status_id=N", or a list of project ids

        include_* flags control what data is grouped in the report.
        """
        if report_type not in REPORT_TYPES:
            raise ValueError(f"report_type must be one of: {REPORT_TYPES}")

        payload: dict[str, Any] = {
            "name": name or f"Report {datetime.now(timezone.utc).isoformat()}",
            "type": report_type,
            "projects": projects,
            "clients": clients,
            "users": users,
        }

        if date_interval:
            if start_date or end_date:
                raise ValueError("Provide either date_interval OR start_date+end_date, not both")
            payload["date_interval"] = date_interval
        else:
            if start_date and end_date:
                payload["start_date"] = start_date
                payload["end_date"] = end_date
            elif start_date or end_date:
                raise ValueError("Both start_date and end_date are required together")

        include_opts = {
            "days": include_days,
            "clients": include_clients,
            "users": include_users,
            "projects": include_projects,
            "tasklists": include_tasklists,
            "tasks": include_tasks,
            "billed": include_billed,
            "entries": include_entries,
        }
        payload["include"] = include_opts

        extra_opts: dict[str, Any] = {
            "exclude_billed_entries": exclude_billed_entries,
            "exclude_nonbillable_tasks": exclude_nonbillable_tasks,
            "exclude_nonbillable_projects": exclude_nonbillable_projects,
            "display_costs": display_costs,
            "display_charts": display_charts,
            "display_entries_descriptions": display_entries_descriptions,
            "display_tasks_descriptions": display_tasks_descriptions,
            "display_projects_descriptions": display_projects_descriptions,
            "display_projects_budgets": display_projects_budgets,
            "enable_time_rounding": enable_time_rounding,
        }
        if rounding_step is not None:
            extra_opts["rounding_step"] = rounding_step
        payload["extra"] = extra_opts

        return client.post("reports", data=payload)

    @server.tool()
    def update_report(
        report_id: int,
        name: str | None = None,
        date_interval: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        projects: str | None = None,
        clients: str | None = None,
        users: str | None = None,
        include_days: bool | None = None,
        include_clients: bool | None = None,
        include_users: bool | None = None,
        include_projects: bool | None = None,
        include_tasklists: bool | None = None,
        include_tasks: bool | None = None,
        include_billed: bool | None = None,
        include_entries: bool | None = None,
        exclude_billed_entries: bool | None = None,
        exclude_nonbillable_tasks: bool | None = None,
        exclude_nonbillable_projects: bool | None = None,
        display_costs: bool | None = None,
        display_charts: bool | None = None,
        display_entries_descriptions: bool | None = None,
        display_tasks_descriptions: bool | None = None,
        display_projects_descriptions: bool | None = None,
        display_projects_budgets: bool | None = None,
        enable_time_rounding: bool | None = None,
        rounding_step: int | None = None,
    ) -> dict:
        """
        Update an existing report.

        Send only the fields you want to change.
        report_type cannot be changed after creation.
        """
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if date_interval:
            payload["date_interval"] = date_interval
        if start_date and end_date:
            payload["start_date"] = start_date
            payload["end_date"] = end_date
        if projects is not None:
            payload["projects"] = projects
        if clients is not None:
            payload["clients"] = clients
        if users is not None:
            payload["users"] = users

        include_opts: dict[str, Any] = {}
        for flag, value in [
            ("days", include_days), ("clients", include_clients),
            ("users", include_users), ("projects", include_projects),
            ("tasklists", include_tasklists), ("tasks", include_tasks),
            ("billed", include_billed), ("entries", include_entries),
        ]:
            if value is not None:
                include_opts[flag] = value
        if include_opts:
            payload["include"] = include_opts

        extra_opts: dict[str, Any] = {}
        for flag, value in [
            ("exclude_billed_entries", exclude_billed_entries),
            ("exclude_nonbillable_tasks", exclude_nonbillable_tasks),
            ("exclude_nonbillable_projects", exclude_nonbillable_projects),
            ("display_costs", display_costs),
            ("display_charts", display_charts),
            ("display_entries_descriptions", display_entries_descriptions),
            ("display_tasks_descriptions", display_tasks_descriptions),
            ("display_projects_descriptions", display_projects_descriptions),
            ("display_projects_budgets", display_projects_budgets),
            ("enable_time_rounding", enable_time_rounding),
        ]:
            if value is not None:
                extra_opts[flag] = value
        if rounding_step is not None:
            extra_opts["rounding_step"] = rounding_step
        if extra_opts:
            payload["extra"] = extra_opts

        return client.put(f"reports/{report_id}", data=payload)

    @server.tool()
    def delete_report(report_id: int) -> dict:
        """Delete a report by ID."""
        return client.delete(f"reports/{report_id}")
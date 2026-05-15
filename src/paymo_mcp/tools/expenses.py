"""Expense tracking tools."""
from __future__ import annotations

from typing import Any

from ..paymo_client import PaymoClient


def register_expense_tools(server, client: PaymoClient) -> None:
    """Register expense tools."""

    @server.tool()
    def list_expenses(
        client_id: int | None = None,
        project_id: int | None = None,
        user_id: int | None = None,
        invoiced: bool | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List expenses. Filter by client, project, user, invoiced status, or date range.

        invoiced=true lists expenses already billed.
        invoiced=false lists expenses not yet billed.
        """
        params = {}
        conditions = []
        if client_id is not None:
            conditions.append(f"client_id={client_id}")
        if project_id is not None:
            conditions.append(f"project_id={project_id}")
        if user_id is not None:
            conditions.append(f"user_id={user_id}")
        if invoiced is not None:
            conditions.append(f"invoiced={str(invoiced).lower()}")
        if start_date:
            conditions.append(f"date>={start_date}")
        if end_date:
            conditions.append(f"date<={end_date}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("expenses", params=params)

    @server.tool()
    def get_expense(expense_id: int, include: str | None = None) -> dict:
        """Get a single expense."""
        params = {"include": include} if include else None
        return client.get(f"expenses/{expense_id}", params=params)

    @server.tool()
    def create_expense(
        client_id: int,
        currency: str,
        amount: float,
        date: str,
        user_id: int | None = None,
        project_id: int | None = None,
        notes: str | None = None,
        tags: list[str] | None = None,
    ) -> dict:
        """
        Create an expense.

        Required: client_id, currency, amount, date (YYYY-MM-DD)
        """
        if not currency:
            raise ValueError("currency is required")
        if not date:
            raise ValueError("date is required (YYYY-MM-DD)")

        payload: dict[str, Any] = {
            "client_id": client_id,
            "currency": currency,
            "amount": amount,
            "date": date,
        }
        if user_id is not None:
            payload["user_id"] = user_id
        if project_id is not None:
            payload["project_id"] = project_id
        if notes:
            payload["notes"] = notes
        if tags:
            payload["tags"] = tags

        return client.post("expenses", data=payload)

    @server.tool()
    def update_expense(
        expense_id: int,
        date: str | None = None,
        amount: float | None = None,
        notes: str | None = None,
        tags: list[str] | None = None,
        invoiced: bool | None = None,
    ) -> dict:
        """
        Update an expense.

        Send only the fields to change.
        Set invoiced=true to mark as billed without creating an invoice.
        """
        payload: dict[str, Any] = {}
        if date is not None:
            payload["date"] = date
        if amount is not None:
            payload["amount"] = amount
        if notes is not None:
            payload["notes"] = notes
        if tags is not None:
            payload["tags"] = tags
        if invoiced is not None:
            payload["invoiced"] = invoiced

        return client.put(f"expenses/{expense_id}", data=payload)

    @server.tool()
    def delete_expense(expense_id: int) -> dict:
        """Delete an expense."""
        return client.delete(f"expenses/{expense_id}")
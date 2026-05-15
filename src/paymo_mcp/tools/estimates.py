"""Estimate tools."""
from __future__ import annotations

from typing import Any

from ..paymo_client import PaymoClient


def register_estimate_tools(server, client: PaymoClient) -> None:
    """Register estimate tools."""

    ESTIMATE_STATUSES = ("draft", "sent", "viewed", "accepted", "invoiced", "void")

    @server.tool()
    def list_estimates(
        client_id: int | None = None,
        status: str | None = None,
        min_total: float | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List estimates. Filter by client, status, or minimum total.

        Status values: draft, sent, viewed, accepted, invoiced, void
        """
        params = {}
        conditions = []
        if client_id is not None:
            conditions.append(f"client_id={client_id}")
        if status:
            if status not in ESTIMATE_STATUSES:
                raise ValueError(f"status must be one of: {ESTIMATE_STATUSES}")
            conditions.append(f"status={status}")
        if min_total is not None:
            conditions.append(f"total>{min_total}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("estimates", params=params)

    @server.tool()
    def get_estimate(estimate_id: int, include: str | None = None) -> dict:
        """Get a single estimate. Use include=estimateitems to get line items."""
        params = {"include": include} if include else None
        return client.get(f"estimates/{estimate_id}", params=params)

    @server.tool()
    def create_estimate(
        client_id: int,
        currency: str,
        date: str | None = None,
        due_date: str | None = None,
        number: str | None = None,
        tax: float | None = None,
        tax2: float | None = None,
        tax_on_tax: bool = False,
        discount: float | None = None,
        bill_to: str | None = None,
        company_info: str | None = None,
        footer: str | None = None,
        notes: str | None = None,
        title: str | None = None,
        brief_description: str | None = None,
        items: list[dict] | None = None,
    ) -> dict:
        """
        Create an estimate.

        Required: client_id, currency
        Items: array of {item, description, price_unit, quantity, apply_tax}
        """
        if not currency:
            raise ValueError("currency is required")

        payload: dict[str, Any] = {
            "client_id": client_id,
            "currency": currency,
        }
        if date:
            payload["date"] = date
        if due_date:
            payload["due_date"] = due_date
        if number:
            payload["number"] = number
        if tax is not None:
            payload["tax"] = tax
        if tax2 is not None:
            payload["tax2"] = tax2
        if tax_on_tax:
            payload["tax_on_tax"] = tax_on_tax
        if discount is not None:
            payload["discount"] = discount
        if bill_to:
            payload["bill_to"] = bill_to
        if company_info:
            payload["company_info"] = company_info
        if footer:
            payload["footer"] = footer
        if notes:
            payload["notes"] = notes
        if title:
            payload["title"] = title
        if brief_description:
            payload["brief_description"] = brief_description
        if items:
            payload["items"] = items

        return client.post("estimates", data=payload)

    @server.tool()
    def update_estimate(
        estimate_id: int,
        status: str | None = None,
        bill_to: str | None = None,
        footer: str | None = None,
        notes: str | None = None,
        items: list[dict] | None = None,
        tax: float | None = None,
        discount: float | None = None,
    ) -> dict:
        """
        Update an estimate.

        To change status (e.g. mark as void): status="void"
        """
        if status and status not in ESTIMATE_STATUSES:
            raise ValueError(f"status must be one of: {ESTIMATE_STATUSES}")

        payload: dict[str, Any] = {}
        if status:
            payload["status"] = status
        if bill_to is not None:
            payload["bill_to"] = bill_to
        if footer is not None:
            payload["footer"] = footer
        if notes is not None:
            payload["notes"] = notes
        if items is not None:
            payload["items"] = items
        if tax is not None:
            payload["tax"] = tax
        if discount is not None:
            payload["discount"] = discount

        return client.put(f"estimates/{estimate_id}", data=payload)

    @server.tool()
    def delete_estimate(estimate_id: int) -> dict:
        """Delete an estimate."""
        return client.delete(f"estimates/{estimate_id}")
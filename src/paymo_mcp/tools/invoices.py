"""Invoice and invoice-payment tools."""
from __future__ import annotations

from typing import Any

from ..paymo_client import PaymoClient


def register_invoice_tools(server, client: PaymoClient) -> None:
    """Register invoice and invoice-payment tools."""

    INVOICE_STATUSES = ("draft", "sent", "viewed", "paid", "void")

    @server.tool()
    def list_invoices(
        client_id: int | None = None,
        status: str | None = None,
        min_total: float | None = None,
        include: str | None = None,
    ) -> dict:
        """
        List invoices. Filter by client, status, or minimum total.

        Status values: draft, sent, viewed, paid, void
        Example: list_invoices(client_id=123, status="paid")
        """
        params = {}
        conditions = []
        if client_id is not None:
            conditions.append(f"client_id={client_id}")
        if status:
            if status not in INVOICE_STATUSES:
                raise ValueError(f"status must be one of: {INVOICE_STATUSES}")
            conditions.append(f"status={status}")
        if min_total is not None:
            conditions.append(f"total>{min_total}")
        if conditions:
            params["where"] = " and ".join(conditions)
        if include:
            params["include"] = include
        return client.get("invoices", params=params)

    @server.tool()
    def get_invoice(invoice_id: int, include: str | None = None) -> dict:
        """Get a single invoice. Use include=invoiceitems to get line items."""
        params = {"include": include} if include else None
        return client.get(f"invoices/{invoice_id}", params=params)

    @server.tool()
    def create_invoice(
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
        items: list[dict] | None = None,
    ) -> dict:
        """
        Create an invoice.

        Required: client_id, currency

        Items is an array of line items, each with:
          - item (name, required)
          - description (optional)
          - price_unit (decimal, required)
          - quantity (decimal, required)
          - expense_id (optional)
          - apply_tax (boolean, optional)
          - entries (array of entry ids, optional — marks those entries as billed)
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
        if items:
            payload["items"] = items

        return client.post("invoices", data=payload)

    @server.tool()
    def update_invoice(
        invoice_id: int,
        status: str | None = None,
        date: str | None = None,
        due_date: str | None = None,
        bill_to: str | None = None,
        footer: str | None = None,
        notes: str | None = None,
        items: list[dict] | None = None,
        tax: float | None = None,
        discount: float | None = None,
    ) -> dict:
        """
        Update an invoice.

        To change status (e.g. mark as void): status="void"
        items lets you add/update/remove line items in one call.
        """
        if status and status not in INVOICE_STATUSES:
            raise ValueError(f"status must be one of: {INVOICE_STATUSES}")

        payload: dict[str, Any] = {}
        if status:
            payload["status"] = status
        if date is not None:
            payload["date"] = date
        if due_date is not None:
            payload["due_date"] = due_date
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

        return client.put(f"invoices/{invoice_id}", data=payload)

    @server.tool()
    def delete_invoice(invoice_id: int) -> dict:
        """Delete an invoice."""
        return client.delete(f"invoices/{invoice_id}")

    # ── Invoice payments ────────────────────────────────────────────────────

    @server.tool()
    def list_invoice_payments(invoice_id: int | None = None) -> dict:
        """
        List invoice payments. Optionally filter by invoice.

        invoice_id: if provided, list payments for that specific invoice.
        """
        params = {}
        if invoice_id is not None:
            params["where"] = f"invoice_id={invoice_id}"
        return client.get("invoice_payments", params=params)

    @server.tool()
    def get_invoice_payment(payment_id: int) -> dict:
        """Get a single invoice payment."""
        return client.get(f"invoice_payments/{payment_id}")

    @server.tool()
    def create_invoice_payment(
        invoice_id: int,
        amount: float,
        currency: str | None = None,
        payment_date: str | None = None,
    ) -> dict:
        """
        Record a payment for an invoice.

        invoice_id and amount are required.
        currency defaults to the invoice currency if not provided.
        """
        payload: dict[str, Any] = {
            "invoice_id": invoice_id,
            "amount": amount,
        }
        if currency:
            payload["currency"] = currency
        if payment_date:
            payload["payment_date"] = payment_date
        return client.post("invoice_payments", data=payload)
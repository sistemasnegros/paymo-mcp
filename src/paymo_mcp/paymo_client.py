"""Lightweight Paymo API client with Basic Auth."""
from __future__ import annotations

import os
from pathlib import Path

import requests


class PaymoApiError(RuntimeError):
    """Structured error surfaced to MCP tools."""

    def __init__(self, status_code: int | None, message: str, details: str | None = None) -> None:
        self.status_code = status_code
        self.message = message
        self.details = details
        suffix = f" ({details})" if details else ""
        super().__init__(f"Paymo API error {status_code}: {message}{suffix}")


def _env_float(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"Invalid {name} value: {value!r}") from exc


BASE_URL = os.getenv("PAYMO_BASE_URL", os.getenv("PAYMOMO_BASE_URL", "https://app.paymoapp.com/api/"))
if not BASE_URL.endswith("/"):
    BASE_URL = f"{BASE_URL}/"

TIMEOUT = _env_float("PAYMO_TIMEOUT", _env_float("PAYMOMO_TIMEOUT", 30.0))


class PaymoClient:
    """Sync HTTP client for Paymo REST API."""

    def __init__(self, api_key: str) -> None:
        self.session = requests.Session()
        self.session.auth = (api_key, "x")
        self.session.headers.update({
            "Accept": "application/json",
        })

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        """Make an HTTP request and raise structured errors."""
        url = f"{BASE_URL}{path.lstrip('/')}"
        try:
            resp = self.session.request(method, url, timeout=TIMEOUT, **kwargs)
        except requests.Timeout as exc:
            raise PaymoApiError(None, "Request timeout", details=str(exc)) from exc
        except requests.ConnectionError as exc:
            raise PaymoApiError(None, "Connection error", details=str(exc)) from exc

        if not resp.ok:
            message = resp.text.strip()[:400] or "Request failed"
            if resp.status_code in (401, 403):
                message = "Authentication/authorization failed. Check PAYMO_API_KEY permissions."
            elif resp.status_code == 409:
                message = f"Conflict: {message}"
            elif resp.status_code == 429:
                retry_after = resp.headers.get("Retry-After")
                if retry_after:
                    message = f"Rate limit exceeded. Retry after {retry_after}s."

            raise PaymoApiError(resp.status_code, message)
        return resp

    @staticmethod
    def _parse_response(resp: requests.Response) -> dict:
        """Return JSON body when present; fallback to safe dict."""
        if not resp.content or not resp.content.strip():
            return {"ok": True, "status_code": resp.status_code}

        try:
            data = resp.json()
            if isinstance(data, dict):
                return data
            return {"data": data, "status_code": resp.status_code}
        except ValueError:
            return {
                "ok": True,
                "status_code": resp.status_code,
                "text": resp.text[:500],
            }

    def get(self, path: str, params: dict | None = None) -> dict:
        resp = self._request("GET", path, params=params)
        return self._parse_response(resp)

    def post(self, path: str, data: dict) -> dict:
        resp = self._request("POST", path, json=data)
        return self._parse_response(resp)

    def put(self, path: str, data: dict) -> dict:
        resp = self._request("PUT", path, json=data)
        return self._parse_response(resp)

    def delete(self, path: str) -> dict:
        resp = self._request("DELETE", path)
        return self._parse_response(resp)

    def upload_file(self, file_path: str, fields: dict[str, str | int] | None = None) -> dict:
        """Upload a file with multipart/form-data."""
        full_path = Path(file_path)
        if not full_path.exists() or not full_path.is_file():
            raise ValueError(f"file_path does not exist or is not a file: {file_path}")

        with full_path.open("rb") as file_handle:
            resp = self._request(
                "POST",
                "files",
                files={"file": file_handle},
                data=fields or {},
            )
        return self._parse_response(resp)

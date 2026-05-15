"""Unit tests for PaymoClient, covering basic operations and multipart file upload."""
from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests

from paymo_mcp.paymo_client import PaymoApiError, PaymoClient


class TestPaymoClientBasics:
    """Tests for get/post/put/delete without network."""

    def setup_method(self):
        self.client = PaymoClient("test_key")

    def test_headers_include_accept_json(self):
        assert self.client.session.headers["Accept"] == "application/json"

    def test_auth_is_basic_with_x_password(self):
        assert self.client.session.auth == ("test_key", "x")

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_get_returns_parsed_json(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {"id": 1, "name": "foo"}
        mock_request.return_value = mock_resp

        result = self.client.get("tasks/1")
        assert result == {"id": 1, "name": "foo"}

        mock_request.assert_called_once()
        call_args, call_kwargs = mock_request.call_args
        assert call_args[0] == "GET"

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_get_includes_params(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {}
        mock_request.return_value = mock_resp

        self.client.get("tasks", params={"where": "id=1"})
        call_args, call_kwargs = mock_request.call_args
        assert call_kwargs["params"] == {"where": "id=1"}

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_post_sends_json(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {"id": 42}
        mock_request.return_value = mock_resp

        result = self.client.post("tasks", data={"name": "test"})
        assert result["id"] == 42

        call_args, call_kwargs = mock_request.call_args
        assert call_args[0] == "POST"
        assert call_kwargs["json"] == {"name": "test"}

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_put_sends_json(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {"ok": True}
        mock_request.return_value = mock_resp

        self.client.put("files/5", data={"description": "updated"})
        call_args, call_kwargs = mock_request.call_args
        assert call_args[0] == "PUT"
        assert call_kwargs["json"] == {"description": "updated"}

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_delete_calls_correct_method(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.content = b""
        mock_request.return_value = mock_resp

        self.client.delete("files/5")
        mock_request.assert_called_once()
        call_args, call_kwargs = mock_request.call_args
        assert call_args[0] == "DELETE"


class TestPaymoApiError:
    def test_error_message_includes_status_code(self):
        err = PaymoApiError(404, "Not found")
        assert "404" in str(err)
        assert "Not found" in str(err)

    def test_error_message_includes_details(self):
        err = PaymoApiError(500, "Server error", details="connection refused")
        assert "connection refused" in str(err)


class TestPaymoClientErrorHandling:
    """Tests for error handling paths in _request."""

    def setup_method(self):
        self.client = PaymoClient("test_key")

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_404_raises_paymo_api_error(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = False
        mock_resp.status_code = 404
        mock_resp.text = "Not found"
        mock_request.return_value = mock_resp

        with pytest.raises(PaymoApiError) as exc_info:
            self.client.get("tasks/999")
        assert exc_info.value.status_code == 404

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_401_sets_auth_message(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = False
        mock_resp.status_code = 401
        mock_resp.text = ""
        mock_request.return_value = mock_resp

        with pytest.raises(PaymoApiError) as exc_info:
            self.client.get("tasks")
        assert "Authentication" in str(exc_info.value)

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_429_includes_retry_after(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = False
        mock_resp.status_code = 429
        mock_resp.text = "Rate limited"
        mock_resp.headers = {"Retry-After": "60"}
        mock_request.return_value = mock_resp

        with pytest.raises(PaymoApiError) as exc_info:
            self.client.get("tasks")
        assert "60" in str(exc_info.value)

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_timeout_raises_paymo_api_error(self, mock_request):
        mock_request.side_effect = requests.Timeout("timed out")

        with pytest.raises(PaymoApiError) as exc_info:
            self.client.get("tasks")
        assert "timeout" in str(exc_info.value).lower()

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_connection_error_raises_paymo_api_error(self, mock_request):
        mock_request.side_effect = requests.ConnectionError("no route")

        with pytest.raises(PaymoApiError) as exc_info:
            self.client.get("tasks")
        assert "Connection" in str(exc_info.value)

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_empty_response_returns_ok_true(self, mock_request):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.content = b""
        mock_resp.status_code = 204
        mock_request.return_value = mock_resp

        result = self.client.get("tasks/1")
        assert result == {"ok": True, "status_code": 204}


class TestMultipartUpload:
    """Tests for upload_file (multipart/form-data)."""

    def setup_method(self):
        self.client = PaymoClient("test_key")

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_upload_file_sends_multipart(self, mock_request, temp_file):
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.content = b'{"file": {"id": 123}}'
        mock_resp.json.return_value = {"file": {"id": 123}}
        mock_request.return_value = mock_resp

        result = self.client.upload_file(temp_file, fields={"project_id": 10})

        assert result == {"file": {"id": 123}}

        call_args, call_kwargs = mock_request.call_args
        assert call_args[0] == "POST"
        assert "file" in call_kwargs["files"]
        assert call_kwargs["data"] == {"project_id": 10}

    def test_upload_file_raises_for_missing_file(self, missing_file):
        with pytest.raises(ValueError, match="does not exist"):
            self.client.upload_file(missing_file)

    @patch("paymo_mcp.paymo_client.requests.Session.request")
    def test_upload_file_raises_when_not_a_file(self, mock_request, tmp_path):
        # Create a directory instead of a file
        dir_path = tmp_path / "subdir"
        dir_path.mkdir()
        with pytest.raises(ValueError, match="does not exist or is not a file"):
            self.client.upload_file(str(dir_path))
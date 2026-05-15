"""Unit tests for files.py tools — list, upload, attach, update, delete."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from paymo_mcp.paymo_client import PaymoClient
from paymo_mcp.tools.files import _attachment_fields, register_file_tools


class MockServer:
    """Minimal mock of FastMCP to capture registered tools."""

    def __init__(self):
        self.tools = {}

    def tool(self):
        def decorator(fn):
            self.tools[fn.__name__] = fn
            return fn

        return decorator


def _make_tools(client: PaymoClient):
    """Register tools and return dict of tool callables via the locals() return."""
    server = MockServer()
    locals_ = register_file_tools(server, client)
    return {name: fn for name, fn in locals_.items() if name.startswith("_")}


class TestAttachmentFields:
    """Tests for _attachment_fields helper."""

    def test_returns_empty_when_no_args(self):
        assert _attachment_fields() == {}

    def test_includes_project_id(self):
        result = _attachment_fields(project_id=5)
        assert result == {"project_id": 5}

    def test_includes_task_id(self):
        result = _attachment_fields(task_id=7)
        assert result == {"task_id": 7}

    def test_includes_multiple_fields(self):
        result = _attachment_fields(project_id=5, task_id=7, comment_id=9)
        assert result == {"project_id": 5, "task_id": 7, "comment_id": 9}


class TestListFiles:
    def setup_method(self):
        self.client = PaymoClient("test_key")
        self.tools = _make_tools(self.client)

    @patch.object(PaymoClient, "get")
    def test_requires_parent_filter(self, mock_get):
        with pytest.raises(ValueError, match="At least one parent filter"):
            self.tools["_list_files"](project_id=None, task_id=None)

    @patch.object(PaymoClient, "get")
    def test_builds_where_condition(self, mock_get):
        mock_get.return_value = {"files": []}
        self.tools["_list_files"](project_id=5, limit=20, offset=0)
        call_params = mock_get.call_args[1]["params"]
        assert "project_id=5" in call_params["where"]

    @patch.object(PaymoClient, "get")
    def test_respects_limit_and_offset(self, mock_get):
        mock_get.return_value = {"files": []}
        self.tools["_list_files"](project_id=5, limit=50, offset=10)
        call_params = mock_get.call_args[1]["params"]
        assert call_params["limit"] == 50
        assert call_params["offset"] == 10

    def test_rejects_invalid_limit(self):
        with pytest.raises(ValueError, match="limit must be between"):
            self.tools["_list_files"](project_id=5, limit=0)
        with pytest.raises(ValueError, match="limit must be between"):
            self.tools["_list_files"](project_id=5, limit=201)

    def test_rejects_negative_offset(self):
        with pytest.raises(ValueError, match="offset must be >= 0"):
            self.tools["_list_files"](project_id=5, offset=-1)


class TestUploadFile:
    def setup_method(self):
        self.client = PaymoClient("test_key")
        self.tools = _make_tools(self.client)

    def test_requires_file_path(self):
        with pytest.raises(ValueError, match="file_path is required"):
            self.tools["_upload_file"](file_path="", project_id=5)

    def test_rejects_missing_file(self, missing_file):
        with pytest.raises(ValueError, match="File not found"):
            self.tools["_upload_file"](file_path=missing_file, project_id=5)

    @patch.object(PaymoClient, "upload_file")
    def test_passes_attachment_fields(self, mock_upload, temp_file):
        mock_upload.return_value = {"file": {"id": 1}}
        self.tools["_upload_file"](file_path=temp_file, project_id=5, task_id=7)
        mock_upload.assert_called_once()
        call_kwargs = mock_upload.call_args[1]
        assert call_kwargs["fields"] == {"project_id": 5, "task_id": 7}


class TestGetFile:
    def setup_method(self):
        self.client = PaymoClient("test_key")
        self.tools = _make_tools(self.client)

    @patch.object(PaymoClient, "get")
    def test_builds_correct_path(self, mock_get):
        mock_get.return_value = {"file": {"id": 42}}
        self.tools["_get_file"](file_id=42)
        mock_get.assert_called_once_with("files/42", params=None)


class TestUpdateFile:
    def setup_method(self):
        self.client = PaymoClient("test_key")
        self.tools = _make_tools(self.client)

    @patch.object(PaymoClient, "put")
    def test_sends_original_filename(self, mock_put):
        mock_put.return_value = {"ok": True}
        self.tools["_update_file"](file_id=5, original_filename="newname.txt")
        mock_put.assert_called_once_with("files/5", data={"original_filename": "newname.txt"})

    @patch.object(PaymoClient, "put")
    def test_sends_description(self, mock_put):
        mock_put.return_value = {"ok": True}
        self.tools["_update_file"](file_id=5, description="a description")
        mock_put.assert_called_once_with("files/5", data={"description": "a description"})

    @patch.object(PaymoClient, "put")
    def test_sends_both_fields(self, mock_put):
        mock_put.return_value = {"ok": True}
        self.tools["_update_file"](file_id=5, original_filename="newname.txt", description="desc")
        assert mock_put.call_args[1]["data"] == {
            "original_filename": "newname.txt",
            "description": "desc",
        }

    def test_raises_when_no_fields_provided(self):
        with pytest.raises(ValueError, match="at least one field"):
            self.tools["_update_file"](file_id=5)


class TestAttachFile:
    def setup_method(self):
        self.client = PaymoClient("test_key")
        self.tools = _make_tools(self.client)

    def test_requires_token(self):
        with pytest.raises(ValueError, match="token is required"):
            self.tools["_attach_file"](file_id=5, token="", project_id=1)

    def test_requires_target(self):
        with pytest.raises(ValueError, match="A target is required"):
            self.tools["_attach_file"](file_id=5, token="abc", project_id=None, task_id=None)

    @patch.object(PaymoClient, "put")
    def test_sends_token_and_target(self, mock_put):
        mock_put.return_value = {"ok": True}
        self.tools["_attach_file"](file_id=5, token="tok123", project_id=1, task_id=2)
        mock_put.assert_called_once_with(
            "files/5",
            data={"token": "tok123", "project_id": 1, "task_id": 2},
        )


class TestDeleteFile:
    def setup_method(self):
        self.client = PaymoClient("test_key")
        self.tools = _make_tools(self.client)

    @patch.object(PaymoClient, "delete")
    def test_builds_correct_path(self, mock_delete):
        mock_delete.return_value = {"ok": True}
        self.tools["_delete_file"](file_id=99)
        mock_delete.assert_called_once_with("files/99")
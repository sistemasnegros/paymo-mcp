"""Smoke test: start the MCP server over stdio and send an initialize request.

This does NOT require a real PAYMO_API_KEY — the server validates the env var
presence, not its value, during initialization. We test that the stdio
transport starts, accepts JSON-RPC input, and returns a valid response.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

# Resolve uv at test time so it works whether tests run via uv or not.
UV = shutil.which("uv") or "uv"


def _send_jsonrpc(proc: subprocess.Popen, method: str, params: dict | None = None, req_id: int = 1):
    """Send a JSON-RPC request and return the parsed response line."""
    request = {"jsonrpc": "2.0", "method": method, "id": req_id}
    if params is not None:
        request["params"] = params
    proc.stdin.write(json.dumps(request).encode() + b"\n")
    proc.stdin.flush()
    # Read until we get a line (may have verbose log lines before)
    deadline = time.time() + 10
    while time.time() < deadline:
        line = proc.stdout.readline()
        if not line:
            pytest.fail("Server process closed stdout unexpectedly")
        try:
            return json.loads(line.decode())
        except (json.JSONDecodeError, UnicodeDecodeError):
            # Skip log lines, etc.
            continue
    pytest.fail("Timed out waiting for JSON-RPC response")


class TestMcpServerSmoke:
    """Smoke tests for the MCP server stdio transport."""

    def test_mcp_sdk_dependency_is_bounded_to_v1(self):
        """Fresh uvx resolutions must not select the incompatible SDK v2."""
        pyproject = Path(__file__).parent.parent / "pyproject.toml"
        dependency = next(
            line.strip()
            for line in pyproject.read_text(encoding="utf-8").splitlines()
            if '"mcp[cli]' in line
        )

        assert "<2" in dependency

    def test_server_starts_and_responds_to_initialize(self):
        """Verify the server starts, accepts initialize, and returns protocol response."""
        env = dict(os.environ)
        env["PAYMO_API_KEY"] = "smoke_test_fake_key"

        proc = subprocess.Popen(
            [UV, "run", "paymo-mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            cwd=str(Path(__file__).parent.parent),
        )

        try:
            # Send initialize
            resp = _send_jsonrpc(proc, "initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "smoke-test", "version": "0.1.0"},
            })

            # Verify response structure
            assert resp["jsonrpc"] == "2.0", f"Expected jsonrpc 2.0, got {resp}"
            assert resp["id"] == 1
            assert "result" in resp
            result = resp["result"]
            assert "protocolVersion" in result
            assert "capabilities" in result
            assert "serverInfo" in result
            server_info = result["serverInfo"]
            assert server_info["name"] == "paymo-mcp"
        finally:
            proc.stdin.close()
            proc.stdout.close()
            proc.stderr.close()
            proc.terminate()
            proc.wait(timeout=5)

    def test_server_exits_when_missing_api_key(self):
        """Missing PAYMO_API_KEY should cause the server to exit with an error."""
        env = dict(os.environ)
        env.pop("PAYMO_API_KEY", None)

        proc = subprocess.Popen(
            [UV, "run", "paymo-mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            cwd=str(Path(__file__).parent.parent),
        )

        # Should exit within a few seconds
        proc.wait(timeout=5)
        # Non-zero exit means it caught the missing key
        assert proc.returncode != 0, "Server should have exited with error for missing PAYMO_API_KEY"
        # stderr should mention the missing variable
        stderr = proc.stderr.read().decode()
        assert "PAYMO_API_KEY" in stderr

    def test_server_responds_to_tools_list(self):
        """After initialize, /tools/list should return our registered tools."""
        env = dict(os.environ)
        env["PAYMO_API_KEY"] = "smoke_test_fake_key"

        proc = subprocess.Popen(
            [UV, "run", "paymo-mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            cwd=str(Path(__file__).parent.parent),
        )

        try:
            # Initialize first
            init_resp = _send_jsonrpc(proc, "initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "smoke-test", "version": "0.1.0"},
            })
            assert "result" in init_resp

            # Send initialized notification (no id)
            proc.stdin.write(json.dumps({
                "jsonrpc": "2.0",
                "method": "notifications/initialized",
            }).encode() + b"\n")
            proc.stdin.flush()

            # List tools
            list_resp = _send_jsonrpc(proc, "tools/list")
            assert list_resp["jsonrpc"] == "2.0"
            assert "result" in list_resp
            tools = list_resp["result"].get("tools", [])
            tool_names = [t["name"] for t in tools]

            # Verify file tools are registered
            tool_names = [t["name"] for t in tools]
            # Verify file tools are registered (FastMCP uses function __name__, underscore prefix preserved)
            assert "_list_files" in tool_names, f"Expected _list_files in {tool_names}"
            assert "_upload_file" in tool_names, f"Expected _upload_file in {tool_names}"
            assert "_get_file" in tool_names, f"Expected _get_file in {tool_names}"
            assert "_update_file" in tool_names, f"Expected _update_file in {tool_names}"
            assert "_attach_file" in tool_names, f"Expected _attach_file in {tool_names}"
            assert "_delete_file" in tool_names, f"Expected _delete_file in {tool_names}"
        finally:
            proc.stdin.close()
            proc.stdout.close()
            proc.stderr.close()
            proc.terminate()
            proc.wait(timeout=5)

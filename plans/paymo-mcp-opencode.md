# Plan: OpenCode compatibility for Paymo MCP

**Status:** COMPLETE — all phases implemented and verified.

## Objective

Make the Paymo MCP package start reliably when OpenCode resolves it through
`uvx`, and make `paymo-api-skill` clearly guide the agent to use the MCP when
available and fall back to direct REST requests only when appropriate.

## Findings

- OpenCode lists `paymo-mcp` but the spawned process exits during import:
  `server.py` imports `mcp.server.fastmcp.FastMCP`, while the fresh `uvx`
  environment resolved MCP SDK 2.x, where that v1 module is absent.
- `pyproject.toml` allows `mcp[cli]>=1.0.0` without an upper bound. The checked-in
  `uv.lock` currently resolves 1.27.1, so local locked runs do not reproduce the
  fresh `uvx` resolution that OpenCode uses.
- The code and smoke tests use the v1 `FastMCP` API. The SDK's official
  short-term compatibility guidance for v1 code is to keep the dependency below
  2; migrating to v2 is a larger alternative and is not needed for this fix.
- The installed skill currently focuses on direct REST/curl/Python workflows;
  it does not explain how to prefer the MCP tools or diagnose an MCP startup
  failure.
- OpenCode's observed MCP status is `failed`, so the failure is at server
  startup, before Paymo authentication or API requests.

## Scope

### Paymo MCP repository (`~/dev/paymo-mcp`)

- `pyproject.toml`: add an SDK `<2` upper bound while retaining the existing v1
  implementation and CLI extra.
- `uv.lock`: regenerate/validate the lock against the bounded dependency.
- `tests/test_server_smoke.py`: add or adjust regression coverage so a fresh
  resolver/install path is tested in addition to the existing lock-based smoke
  test; initialize over stdio and verify tools are discoverable without making
  a Paymo API call.
- `README.md`: document the supported SDK major version and the diagnostic
  distinction between startup/dependency errors and Paymo API authentication.

### Local skill (`~/.agents/skills/paymo-api-skill`)

- `SKILL.md`: say to use available Paymo MCP tools for Paymo work first, with
  the existing REST helper/curl guidance as a fallback when MCP is unavailable.
- `references/troubleshooting.md`: add a short MCP startup check that identifies
  the `FastMCP`/SDK-major mismatch and directs the user to inspect OpenCode's MCP
  status/logs without requesting or printing credentials.
- Preserve the existing Paymo REST guidance and keep secrets out of examples.

## Phases

### Phase 1 — Bound the dependency and preserve v1 behavior

- Edit the dependency constraint and lockfile; do not port the server to SDK v2.
- Keep `FastMCP`, tool registrations, transport, and tool behavior unchanged.
- Update the package documentation to match the actual supported dependency.

### Phase 2 — Reproduce the OpenCode install path

- Add a focused regression check for a clean `uvx`/fresh-resolution install,
  using a dummy `PAYMO_API_KEY` and stdio JSON-RPC only.
- Retain the existing unit tests and locked-environment smoke coverage.
- Avoid network calls to Paymo and avoid logging credentials.

### Phase 3 — Align the skill with MCP-first use

- Update only the skill entry point and troubleshooting reference described
  above.
- Confirm every referenced helper/reference path exists and that the REST
  fallback remains intact.

### Phase 4 — Local OpenCode verification

- Verify the effective OpenCode configuration and command source for
  `paymo-mcp`; the observed process currently comes from a Git URL, so changes
  in the local checkout alone will not affect that installation.
- After the fixed package is available to the configured source (or after the
  user explicitly approves pointing OpenCode at the local checkout), run
  `opencode mcp list` and confirm `paymo-mcp` is connected and its tools are
  discoverable.
- Do not change global OpenCode configuration, publish, push, or expose the API
  key as part of this plan without separate explicit authorization.

## Progress

- [x] Phase 1: bounded the SDK to v1, refreshed the lock, and corrected the
  OpenCode V2 config example and startup diagnostics.
- [x] Phase 2: added a dependency-bound regression assertion and verified a
  fresh `uvx` install can initialize and list 69 tools using only a dummy key.
- [x] Phase 3: updated `paymo-api-skill` to prefer connected MCP tools, keep the
  key out of chat, and distinguish startup errors from API authentication.
- [x] Phase 4: OpenCode now uses the local checkout with the V2 `disabled`
  setting, and `opencode mcp list` confirms `paymo-mcp` is connected.

## Acceptance criteria

1. A fresh resolver cannot select MCP SDK 2.x for this v1 server.
2. A clean stdio startup completes initialization and returns the registered
   tool list with a dummy key and no Paymo network request.
3. Existing tests still pass and the lockfile is consistent with
   `pyproject.toml`.
4. The skill tells agents to use available MCP tools first and offers direct
   REST only as a fallback; its troubleshooting does not ask for secrets.
5. OpenCode reports the server connected after the fixed package is made
   available through the configured source. If this final runtime check cannot
   be performed without a config/publish change, report that limitation rather
   than claiming end-to-end success.

## Verification

- Read the diff and inspect all changed/new files.
- Run the Paymo MCP unit suite and stdio smoke test using the repository's real
  project commands.
- Run a fresh-resolution `uvx` startup check against the local checkout; use
  only a dummy API key and no external Paymo requests.
- Validate skill paths and review the documentation diff for secret leakage.
- Run `opencode mcp list` after an approved update to the configured package
  source; distinguish this runtime check from local package tests.

## Stop conditions / decisions required

- Stop if the fresh-resolution check requires changing the server to MCP SDK v2
  rather than applying the v1 compatibility bound; that is a separate migration.
- Stop before changing global OpenCode configuration or publishing/pushing the
  package. The configured source currently points to Git, so the user must
  choose whether runtime verification should use that source after publication
  or a local checkout after an explicitly authorized config change.
- Do not make live Paymo API calls or use a real API key for startup tests.

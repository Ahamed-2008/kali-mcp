# Browser MCP

This is a standalone stdio MCP server for browser-based app testing. The client can register it alongside Kali MCP. The browser container has its own Chromium profile per client session, no Kali credentials, no Docker socket, and no published ports. The default configuration has no external network access.

## Build and connect

When ready to build the browser image, run this from the repository root.

```sh
docker compose -p kali-browser-mcp -f browser/compose.yml build browser
```

Add the following entry under `mcpServers` in your stdio client's configuration. Replace the example path with the full path to this checkout.

```json
{
  "browser": {
    "command": "/absolute/path/to/kali-mcp/browser/run.sh",
    "args": []
  }
}
```

The launcher uses the local browser image and removes the container when the client session ends. Chromium runs as a non-root user with its sandbox enabled. The bundled [seccomp profile](https://github.com/microsoft/playwright/blob/v1.58.0/utils/docker/seccomp_profile.json) comes from Playwright 1.58.0 and is distributed under the [Apache 2.0 license](LICENSE.seccomp).

## Try the built-in page

1. Call `browser_open` with `{"url":"https://browser-demo.test/"}`. The server supplies this page in Chromium without external networking.
2. Call `browser_snapshot` with the returned tab ID, then `browser_click` with that ID and selector `#check`. The page should report “Service available.”
3. Call `browser_network` to see the API request and its status. Pass its request ID to `browser_request` for the demo response body.
4. Call `browser_mock` with `{"url":"https://browser-demo.test/api/status","mode":"503"}`, then click again. The page should report “Service unavailable.” Use `block` to simulate a failed request or `clear` to remove a rule.

The other tools list and close tabs, fill inputs, inspect selected HTML, capture screenshots, and read recent console messages. Network records include method, origin and path, resource type, response status, content type, and timing. Query strings and credential headers are omitted from network records. Use test accounts and test data because page HTML, console messages, and screenshots reflect the page itself.

## Use your development or staging app

Set these environment variables on the browser MCP client entry before starting the session.

| Variable | Example |
|---|---|
| `BROWSER_NETWORK_MODE` | `bridge` |
| `BROWSER_ALLOWED_ORIGINS` | `https://staging.example.test` |
| `BROWSER_MOCK_ENDPOINTS` | `https://staging.example.test/api/status` |

The hostname must resolve and be reachable from Docker. Set comma-separated origins if the test app needs assets from multiple origins. Mock rules use exact configured URLs and apply only to the current browser session. Live redirects, WebSockets, downloads, and service workers are excluded from this testing setup. Response bodies are available for the built-in demo API.

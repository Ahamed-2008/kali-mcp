import asyncio
import base64
from collections import deque
import json
import os
from urllib.parse import urlsplit

from jsonschema import ValidationError, validate
from mcp import types
from mcp.server import Server
from mcp.server.stdio import stdio_server
from playwright.async_api import Error, async_playwright

DEMO_ORIGIN = "https://browser-demo.test"
DEMO_API = DEMO_ORIGIN + "/api/status"
DEMO_PAGE = """<!doctype html>
<title>Browser MCP demo</title>
<h1>Service status</h1>
<button id="check">Check status</button>
<p role="status" id="status">Ready</p>
<script>
document.querySelector('#check').onclick = async () => {
  const status = document.querySelector('#status');
  try {
    const response = await fetch('/api/status');
    status.textContent = response.ok ? 'Service available' : 'Service unavailable';
  } catch {
    status.textContent = 'Request failed';
  }
};
</script>
"""


def origin(url):
    parsed = urlsplit(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Expected an HTTP or HTTPS URL")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("URLs must not contain credentials")
    host = parsed.hostname
    if ":" in host:
        host = f"[{host}]"
    port = parsed.port
    if port is None or port == {"http": 80, "https": 443}[parsed.scheme]:
        return f"{parsed.scheme}://{host}"
    return f"{parsed.scheme}://{host}:{port}"


def strings(*names):
    return {name: {"type": "string", "minLength": 1} for name in names}


class BrowserSession:
    def __init__(self):
        self.allowed = {DEMO_ORIGIN, *self.config_values("BROWSER_ALLOWED_ORIGINS", origin)}
        self.mock_endpoints = {DEMO_API, *self.config_values("BROWSER_MOCK_ENDPOINTS", str)}
        for endpoint in self.mock_endpoints:
            if origin(endpoint) not in self.allowed or urlsplit(endpoint).fragment:
                raise ValueError("Mock endpoints must belong to an allowed origin and omit fragments")
        self.events = deque(maxlen=100)
        self.next_request = 1
        self.console = deque(maxlen=50)
        self.pages = {}
        self.next_page = 1
        self.mocks = {}
        self.lock = asyncio.Lock()

    @staticmethod
    def config_values(key, normalize):
        return [normalize(value.strip()) for value in os.getenv(key, "").split(",") if value.strip()]

    async def start(self, browser):
        self.context = await browser.new_context(service_workers="block", accept_downloads=False)
        self.context.set_default_timeout(5000)
        self.context.set_default_navigation_timeout(10000)
        await self.context.route("**/*", self.route)
        await self.context.route_web_socket("**/*", self.close_socket)
        self.context.on("page", self.add_page)
        self.context.on("response", self.on_response)
        self.context.on("requestfailed", self.on_failure)

    def add_page(self, page):
        page_id = str(self.next_page)
        self.next_page += 1
        self.pages[page_id] = page
        page.on("close", lambda _: self.pages.pop(page_id, None))
        page.on("console", lambda message: self.console.append({
            "page": page_id, "level": message.type, "text": message.text[:500]
        }))

    async def close_socket(self, socket):
        await socket.close()

    async def route(self, route):
        request = route.request
        try:
            allowed = origin(request.url) in self.allowed
        except ValueError:
            allowed = False
        if not allowed:
            await route.abort()
            return

        status = self.mocks.get(request.url)
        if status == "block":
            await route.abort()
        elif status == "503":
            await route.fulfill(status=503, json={"error": "Service unavailable"})
        elif request.url == DEMO_API:
            await route.fulfill(json={"status": "available"})
        elif origin(request.url) == DEMO_ORIGIN:
            await route.fulfill(content_type="text/html", body=DEMO_PAGE)
        else:
            try:
                response = await route.fetch(max_redirects=0, timeout=10000)
            except Error:
                await route.abort()
                return
            try:
                if 300 <= response.status < 400 and "location" in response.headers:
                    await route.fulfill(status=403, body="Redirects are disabled for this browser session")
                else:
                    await route.fulfill(response=response)
            finally:
                await response.dispose()

    @staticmethod
    def request_info(request):
        parsed = urlsplit(request.url)
        try:
            display_url = origin(request.url) + parsed.path
        except ValueError:
            display_url = parsed.scheme
        return {
            "method": request.method,
            "url": display_url,
            "resource_type": request.resource_type,
        }

    def on_response(self, response):
        self.record_request({
            **self.request_info(response.request),
            "status": response.status,
            "content_type": response.headers.get("content-type", ""),
            "timing": response.request.timing,
        }, response if response.url == DEMO_API else None)

    def on_failure(self, request):
        self.record_request({**self.request_info(request), "failed": True})

    def record_request(self, info, fixture_response=None):
        self.events.append(({"id": str(self.next_request), **info}, fixture_response))
        self.next_request += 1

    async def inspect_request(self, request_id):
        for info, fixture_response in self.events:
            if info["id"] == request_id:
                if fixture_response is None:
                    return info
                body = await asyncio.wait_for(fixture_response.text(), timeout=5)
                return {**info, "fixture_response_body": body[:2000]}
        raise ValueError("Unknown or expired request ID")

    async def open(self, url):
        if origin(url) not in self.allowed:
            raise ValueError("This origin is not configured for browser testing")
        if len(self.pages) >= 8:
            raise ValueError("Close an existing tab first (maximum eight tabs)")
        page = await self.context.new_page()
        page_id = next(key for key, value in self.pages.items() if value is page)
        try:
            await page.goto(url, wait_until="domcontentloaded")
        except Error:
            await page.close()
            raise
        return {"page": page_id}

    async def execute(self, name, args):
        if name == "browser_open":
            return await self.open(args["url"])
        if name == "browser_tabs":
            return {"pages": list(self.pages)}
        if name == "browser_network":
            return {"requests": [info for info, _ in self.events]}
        if name == "browser_request":
            return await self.inspect_request(args["id"])
        if name == "browser_console":
            return {"messages": list(self.console)}
        if name == "browser_mock":
            endpoint = args["url"]
            if endpoint not in self.mock_endpoints:
                raise ValueError("This URL is not configured for mocking")
            mode = args["mode"]
            if mode == "clear":
                self.mocks.pop(endpoint, None)
            elif mode in {"block", "503"}:
                self.mocks[endpoint] = mode
            else:
                raise ValueError("Expected block, 503, or clear")
            return {"mode": mode}

        page = self.pages.get(args["page"])
        if page is None:
            raise ValueError("Unknown browser tab")
        if name == "browser_snapshot":
            return {"title": await page.title(), "accessibility_tree": (await page.locator("body").aria_snapshot())[:12000]}
        if name == "browser_screenshot":
            return await page.screenshot(type="png")
        if name == "browser_close":
            await page.close()
            return {"closed": args["page"]}

        locator = page.locator(args["selector"])
        if name == "browser_click":
            await locator.click()
        elif name == "browser_fill":
            await locator.fill(args["text"])
        elif name == "browser_inspect":
            return {"html": await locator.evaluate("(element) => element.outerHTML.slice(0, 8000)")}
        return {"page": args["page"]}


SPECS = {
    "browser_open": ("Open an allowed URL in a fresh tab", strings("url")),
    "browser_tabs": ("List open tab IDs", {}),
    "browser_snapshot": ("Read the tab's accessibility tree", strings("page")),
    "browser_inspect": ("Read HTML for a CSS selector", strings("page", "selector")),
    "browser_click": ("Click an element using a CSS selector", strings("page", "selector")),
    "browser_fill": ("Fill an input using a CSS selector", {**strings("page", "selector"), "text": {"type": "string"}}),
    "browser_screenshot": ("Capture the tab viewport", strings("page")),
    "browser_close": ("Close a tab", strings("page")),
    "browser_console": ("Read recent console messages", {}),
    "browser_network": ("Read recent network metadata", {}),
    "browser_request": ("Read one request record and its response body for the demo API", strings("id")),
    "browser_mock": ("Block a configured endpoint, mock a 503, or clear a rule", {
        **strings("url"), "mode": {"type": "string", "enum": ["block", "503", "clear"]}
    }),
}


TOOLS = {
    name: types.Tool(name=name, description=description, inputSchema={
        "type": "object", "properties": properties,
        "required": list(properties), "additionalProperties": False,
    })
    for name, (description, properties) in SPECS.items()
}


async def list_tools(_context, _params):
    return types.ListToolsResult(tools=list(TOOLS.values()))


async def main():
    session = BrowserSession()

    async def call_tool(_context, params):
        try:
            if params.name not in TOOLS:
                raise ValueError("Unknown browser tool")
            arguments = params.arguments or {}
            validate(arguments, TOOLS[params.name].input_schema)
            async with session.lock:
                result = await session.execute(params.name, arguments)
        except ValidationError:
            return types.CallToolResult(isError=True, content=[
                types.TextContent(type="text", text="Arguments do not match the browser tool schema")
            ])
        except (Error, ValueError, KeyError, TimeoutError) as exc:
            return types.CallToolResult(isError=True, content=[
                types.TextContent(type="text", text=str(exc)[:1000])
            ])
        if isinstance(result, bytes):
            return types.CallToolResult(content=[
                types.ImageContent(type="image", mimeType="image/png", data=base64.b64encode(result).decode())
            ])
        return types.CallToolResult(content=[types.TextContent(type="text", text=json.dumps(result))])

    server = Server("browser-mcp", on_list_tools=list_tools, on_call_tool=call_tool)
    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(chromium_sandbox=True)
        try:
            await session.start(browser)
            async with stdio_server() as (reader, writer):
                await server.run(reader, writer, server.create_initialization_options())
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())

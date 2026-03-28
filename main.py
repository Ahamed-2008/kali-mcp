import asyncio
import subprocess
import importlib
import pkgutil
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
import tools

# ── Docker executor ──────────────────────────────────────────────
def run_in_kali(cmd: str, timeout: int = 120) -> str:
    try:
        result = subprocess.run(
            ["docker", "exec", "kali-mcp", "/bin/bash", "-c", cmd],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        out = result.stdout or ""
        err = result.stderr or ""
        return out + (f"\n[stderr]: {err}" if err else "")
    except subprocess.TimeoutExpired:
        return "[error]: Command timed out"
    except Exception as e:
        return f"[error]: {e}"

# ── Load all plugins ─────────────────────────────────────────────
server = Server("kali-mcp")
loaded_tools = {}

for finder, name, _ in pkgutil.iter_modules(tools.__path__):
    module = importlib.import_module(f"tools.{name}")
    plugin = module.tool
    loaded_tools[plugin["name"]] = plugin
    print(f"✅ Loaded tool: {plugin['name']}", flush=True)

# ── Register tool list handler ───────────────────────────────────
@server.list_tools()
async def list_tools() -> list[types.Tool]:
    return [
        types.Tool(
            name=plugin["name"],
            description=plugin["description"],
            inputSchema=plugin["schema"]
        )
        for plugin in loaded_tools.values()
    ]

# ── Register tool call handler ───────────────────────────────────
@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    if name not in loaded_tools:
        return [types.TextContent(type="text", text=f"[error]: Unknown tool {name}")]

    plugin = loaded_tools[name]
    cmd = plugin["build_command"](arguments)
    timeout = plugin.get("timeout", 120)
    output = run_in_kali(cmd, timeout)

    return [types.TextContent(type="text", text=output)]

# ── Start ────────────────────────────────────────────────────────
async def main():
    print(f"🚀 Kali MCP server running with {len(loaded_tools)} tools", flush=True)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())

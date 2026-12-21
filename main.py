import asyncio
import importlib
import os
import pkgutil
import sys

import paramiko
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

import tools

# ── SSH executor ──────────────────────────────────────────────────
KALI_HOST = os.environ.get("KALI_HOST", "kali")
KALI_PORT = int(os.environ.get("KALI_PORT", "22"))
KALI_USER = os.environ.get("KALI_USER", "root")
KALI_SSH_KEY = os.environ.get("KALI_SSH_KEY", "/run/secrets/kali_ssh_key")


def run_in_kali(cmd: str, timeout: int = 120) -> str:
    """Run a command in the Kali container over SSH and return its output."""
    client = paramiko.SSHClient()
    # Lab-only convenience: accept the Kali host key on first connection.
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        client.connect(
            hostname=KALI_HOST,
            port=KALI_PORT,
            username=KALI_USER,
            key_filename=KALI_SSH_KEY,
            timeout=10,
            allow_agent=False,
            look_for_keys=False,
        )
        stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
        stdin.close()
        out = stdout.read().decode("utf-8", errors="replace")
        err = stderr.read().decode("utf-8", errors="replace")
        stdout.channel.recv_exit_status()
        return out + (f"\n[stderr]: {err}" if err else "")
    except paramiko.SSHException as exc:
        return f"[error]: SSH failure: {exc}"
    except OSError as exc:
        return f"[error]: Cannot reach Kali container: {exc}"
    except Exception as exc:
        return f"[error]: {exc}"
    finally:
        client.close()

# ── Load all plugins ─────────────────────────────────────────────
loaded_tools = {}

for finder, name, _ in pkgutil.iter_modules(tools.__path__):
    module = importlib.import_module(f"tools.{name}")
    plugin = module.tool
    loaded_tools[plugin["name"]] = plugin
    # Logs must go to stderr: stdout is reserved for the MCP stdio protocol.
    print(f"✅ Loaded tool: {plugin['name']}", file=sys.stderr, flush=True)

# ── Tool handlers (current MCP SDK callback API) ────────────────
async def list_tools(_ctx, _params):
    return types.ListToolsResult(
        tools=[
            types.Tool(
                name=plugin["name"],
                description=plugin["description"],
                inputSchema=plugin["schema"],
            )
            for plugin in loaded_tools.values()
        ]
    )


async def call_tool(_ctx, params):
    name = params.name
    if name not in loaded_tools:
        return types.CallToolResult(
            content=[
                types.TextContent(type="text", text=f"[error]: Unknown tool {name}")
            ],
            isError=True,
        )

    plugin = loaded_tools[name]
    cmd = plugin["build_command"](params.arguments or {})
    timeout = plugin.get("timeout", 120)
    output = run_in_kali(cmd, timeout)

    return types.CallToolResult(
        content=[types.TextContent(type="text", text=output)]
    )


server = Server(
    "kali-mcp",
    on_list_tools=list_tools,
    on_call_tool=call_tool,
)

# ── Start ────────────────────────────────────────────────────────
async def main():
    print(
        f"🚀 Kali MCP server running with {len(loaded_tools)} tools "
        f"(SSH target: {KALI_HOST})",
        file=sys.stderr,
        flush=True,
    )
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

if __name__ == "__main__":
    asyncio.run(main())

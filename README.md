# Kali MCP Server

A plugin-based MCP (Model Context Protocol) server that connects AI assistants (like Gemini CLI) to a Kali Linux Docker container for ethical hacking and penetration testing.

---

## How It Works

```
Gemini CLI  →  MCP Server (Python, stdio)  →  docker exec  →  Kali Linux container
```

Gemini CLI spawns the Python MCP server as a subprocess. When you ask Gemini to run a scan or execute a command, it makes a tool call to the MCP server, which runs the command inside the persistent Kali container via `docker exec` and returns the output.

---

## Project Structure

```
kali-mcp/
├── main.py               ← Core MCP server (never needs editing)
├── Dockerfile            ← Builds the custom Kali image with tools preinstalled
├── requirements.txt
├── venv/                 ← Python virtual environment
└── tools/
    ├── __init__.py
    ├── shell.py          ← Raw shell access
    ├── nmap.py           ← Network scanning
    ├── nikto.py          ← Web vulnerability scanning
    ├── gobuster.py       ← Directory enumeration
    ├── sqlmap.py         ← SQL injection testing
    └── hydra.py          ← Brute force attacks
```

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Gemini CLI](https://github.com/google-gemini/gemini-cli)
- Python 3.x
- Arch Linux (or any Linux distro)

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/kali-mcp.git
cd kali-mcp
```

### 2. Build the custom Kali image

```bash
docker build --network host -t my-official-kali-mcp .
```

This builds a Kali Linux image with the following tools preinstalled:
`nmap`, `nikto`, `gobuster`, `sqlmap`, `hydra`, `ffuf`, `wfuzz`, `john`, `hashcat`, `curl`, `wget`

### 3. Start the Kali container

```bash
docker run -dit --name kali-mcp --network host my-official-kali-mcp /bin/bash
```

### 4. Set up the Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install mcp
```

### 5. Configure Gemini CLI

Edit `~/.gemini/settings.json` and add the `kali` server:

```json
{
  "mcpServers": {
    "kali": {
      "command": "/absolute/path/to/kali-mcp/venv/bin/python3",
      "args": ["/absolute/path/to/kali-mcp/main.py"],
      "trust": true
    }
  }
}
```

### 6. Start Gemini CLI

```bash
gemini
```

Verify the server is connected:

```
/mcp list
```

You should see:
```
🟢 kali - Ready (5 tools)
```

---

## Available Tools

| Tool | Description |
|------|-------------|
| `shell` | Run any raw shell command inside the Kali container |
| `nmap_scan` | Network scanning and service detection |
| `nikto_scan` | Web server vulnerability scanning |
| `gobuster_scan` | Directory and file enumeration |
| `sqlmap_scan` | SQL injection testing |
| `hydra_bruteforce` | Brute force login attacks |

---

## Adding a New Tool

Drop a new `.py` file in the `tools/` directory. No other files need to be changed.

Example — `tools/ffuf.py`:

```python
tool = {
    "name": "ffuf_fuzz",
    "description": "Web fuzzing with ffuf",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "URL with FUZZ keyword"},
            "wordlist": {"type": "string"}
        },
        "required": ["url"]
    },
    "build_command": lambda args: (
        f"ffuf -u {args['url']} "
        f"-w {args.get('wordlist', '/usr/share/wordlists/dirb/common.txt')}"
    )
}
```

Restart the MCP server and the new tool is available immediately.

---

## Usage Examples

Ask Gemini naturally:

```
scan 192.168.1.1 with nmap
run a nikto scan on http://192.168.1.10
enumerate directories on http://192.168.1.10
test http://192.168.1.10/page?id=1 for SQL injection
```

---

## Managing the Container

```bash
# Start the container
docker start kali-mcp

# Stop the container
docker stop kali-mcp

# Drop into a shell inside the container
docker exec -it kali-mcp /bin/bash

# Rebuild the image after Dockerfile changes
docker build --network host -t my-official-kali-mcp .
```

---

## ⚠️ Legal Disclaimer

This tool is intended for **ethical hacking and authorized penetration testing only**. Only run scans and attacks against systems you own or have explicit written permission to test. Unauthorized use against systems you do not own is illegal and unethical. The author is not responsible for any misuse of this tool.

---

## License

MIT

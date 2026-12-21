# Kali MCP Server

An MCP (Model Context Protocol) server that lets an AI assistant run commands inside a Kali Linux container. The MCP server and Kali run as **two separate Docker containers**; the MCP container reaches Kali over SSH, so no Docker socket is exposed to it.

---

## How It Works

```
LLM  →  MCP container (stdio)  →  SSH  →  Kali container
```

- **Kali container** (`kali`): Kali Linux with nmap, nikto, gobuster, sqlmap, hydra, ffuf, wfuzz, john, hashcat, curl, wget, plus CTF tooling (pwntools, gdb/gef, checksec, ropper, radare2, binwalk, foremost, steghide, exiftool, tshark, hashid, wpscan, whatweb, exploitdb, Ghidra, Metasploit, Volatility 3, RsaCtfTool, zsteg), wordlists, and `sshd`.
- **MCP container** (`mcp`): Python MCP server, started on demand by `run-mcp.sh`.
- Each tool call opens an SSH connection, runs `bash -c <command>` in the Kali container, and returns stdout/stderr to the client.

> CyberChef and dcode.fr are web-based resources, not installed in the image. Everything else in the CTF toolset is available as a command inside Kali.

Each call is a fresh non-interactive shell: filesystem changes persist, shell variables do not.

---

## Project Structure

```
kali-mcp/
├── Dockerfile            # Kali image (tools + sshd)
├── Dockerfile.mcp        # MCP server image
├── docker-compose.yml    # both containers on one private network
├── generate-keys.sh      # creates keys/id_ed25519(.pub)
├── run-mcp.sh            # launches the MCP container for stdio clients
├── main.py               # MCP server (SSH executor, no docker exec)
├── requirements.txt      # mcp, paramiko
├── keys/                 # generated SSH keys (git-ignored)
└── tools/
    ├── __init__.py
    ├── shell.py          # raw shell access
    ├── binary_ctf.py     # GDB, radare2, and patchelf operations
    ├── binary_info.py    # binary and ELF analysis
    ├── file_analyze.py   # file metadata and extraction
    ├── ffuf.py           # web fuzzing
    ├── gobuster.py       # directory and file enumeration
    ├── hash_identify.py  # hash format identification
    ├── hashcat_run.py    # hashcat cracking
    ├── hydra.py          # credential testing
    ├── john_crack.py     # John the Ripper cracking
    ├── network_ctf.py    # nmap, nc, socat, curl, and wget operations
    ├── nikto.py          # web vulnerability scanning
    ├── nmap.py           # network scanning
    ├── pcap_summary.py   # packet capture analysis
    ├── python_ctf.py     # Python challenge scripts
    ├── rop_gadgets.py    # ROP gadget discovery
    ├── sqlmap.py         # SQL injection testing
    ├── stego_ctf.py      # steganography and extraction operations
    └── web_ctf.py        # whatweb, wpscan, and cewl operations
```

---

## Prerequisites

- Docker with the Compose v2 plugin (`docker compose`)
- Any LLM
- OpenSSH `ssh-keygen` (used by `generate-keys.sh`)

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/kali-mcp.git
cd kali-mcp
```

### 2. Generate the SSH key pair

```bash
./generate-keys.sh
```

This creates `keys/id_ed25519` (private) and `keys/id_ed25519.pub` (public). Both are git-ignored.

### 3. Build and start the containers

```bash
docker compose build
docker compose up -d kali
```

Only the long-running Kali container starts. The MCP container is launched per client session in the next step.

Check that Kali came up with sshd:

```bash
docker compose logs kali
```

### 4. Configure Gemini CLI

Edit `~/.gemini/settings.json` and point the server at `run-mcp.sh`:

```json
{
  "mcpServers": {
    "kali": {
      "command": "/absolute/path/to/kali-mcp/run-mcp.sh",
      "args": [],
      "trust": true
    }
  }
}
```

`run-mcp.sh` runs `docker compose run --rm -T mcp`, which attaches the container's stdio to Gemini CLI. Make sure the script is executable (`chmod +x run-mcp.sh` if needed).

### 5. Start Gemini CLI

```bash
gemini
```

Verify the server is connected:

```
/mcp list
```

You should see:

```
🟢 kali - Ready (19 tools)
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
| `hydra_bruteforce` | Credential testing against supported services |
| `ffuf_scan` | Web path discovery with ffuf |
| `hash_identify` | Suggest likely hash formats with hashid |
| `john_crack` | Test a challenge hash file with John the Ripper |
| `hashcat_run` | Crack a challenge hash file with hashcat using an explicit hash mode and wordlist |
| `binary_info` | Inspect binary type, protections, ELF metadata, and strings |
| `rop_gadgets` | Search a binary for ROP gadgets |
| `file_analyze` | Inspect file metadata and embedded signatures, then extract files |
| `pcap_summary` | Summarize a packet capture with tshark and capinfos |
| `python_ctf` | Run a Python challenge script inside Kali |
| `binary_ctf_tool` | Inspect a binary with GDB or radare2, or change its ELF interpreter with patchelf |
| `network_ctf_tool` | Run nmap, netcat, socat, curl, or wget for CTF network tasks |
| `stego_ctf_tool` | Inspect or extract embedded data with foremost, zsteg, or steghide |
| `web_ctf_tool` | Run whatweb, wpscan, or cewl against a CTF web challenge |

---

## Adding a New Tool

Drop a new `.py` file in `tools/`. No other files need to be changed. It will be loaded by both local runs and the MCP container (which copies `tools/` into the image).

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

Rebuild the MCP image after adding a plugin:

```bash
docker compose build mcp
```

Then restart Gemini CLI.

---

## Usage Examples

Ask Gemini naturally:

```
scan 192.168.1.1 with nmap
run a nikto scan on http://192.168.1.10
enumerate directories on http://192.168.1.10
test http://192.168.1.10/page?id=1 for SQL injection
brute force ssh on 192.168.1.10 with the username admin and a password wordlist
```

---

## Managing the Containers

```bash
# Start / stop Kali
docker compose up -d kali
docker compose stop kali
docker compose start kali

# Shell into Kali
docker exec -it kali-mcp /bin/bash

# View Kali logs (sshd)
docker compose logs -f kali

# Rebuild after changing a Dockerfile or plugin
docker compose build
docker compose up -d kali

# Tear everything down (containers + network)
docker compose down
```

The MCP container is ephemeral: `run-mcp.sh` removes it when the client session ends.

---

## ⚠️ Legal Disclaimer

This tool is intended for **ethical hacking and authorized penetration testing only**. Only run scans and attacks against systems you own or have explicit written permission to test. Unauthorized use against systems you do not own is illegal and unethical. The author is not responsible for any misuse of this tool.

---

## License

MIT

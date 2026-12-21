import shlex


OPERATIONS = {"nmap", "nc", "socat", "curl", "wget"}


def build_command(args):
    operation = args["operation"]
    target = shlex.quote(args["target"])
    if operation == "nmap":
        flags = args.get("flags", "-sV --open")
        return "nmap {} {}".format(" ".join(shlex.quote(flag) for flag in shlex.split(flags)), target)
    if operation == "nc":
        return f"nc {shlex.quote(args.get('flags', '-v'))} {target} {shlex.quote(args['port'])}"
    if operation == "socat":
        return f"socat - TCP:{target}:{shlex.quote(args['port'])},connect-timeout=5"
    if operation == "curl":
        return f"curl -i --max-time 30 {target}"
    return f"wget -O - --timeout=30 {target}"


tool = {
    "name": "network_ctf_tool",
    "description": "Use nmap, netcat, socat, curl, or wget for CTF network tasks",
    "timeout": 180,
    "schema": {
        "type": "object",
        "properties": {
            "operation": {"type": "string", "enum": sorted(OPERATIONS)},
            "target": {"type": "string", "description": "Host for network clients or URL for HTTP clients"},
            "port": {"type": "string", "description": "Required service port for nc and socat"},
            "flags": {"type": "string", "description": "Optional nmap flags or nc flags"}
        },
        "required": ["operation", "target"]
    },
    "build_command": build_command
}

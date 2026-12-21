import shlex


OPERATIONS = {
    "whatweb": ("whatweb", "Fingerprint a web target"),
    "wpscan": ("wpscan", "Enumerate a WordPress challenge site"),
    "cewl": ("cewl", "Build a wordlist from a challenge website")
}


def build_command(args):
    command, _ = OPERATIONS[args["operation"]]
    parts = [command]
    if args["operation"] == "wpscan":
        parts.append("--no-banner")
    parts.append(shlex.quote(args["url"]))
    if args.get("extra_flags"):
        parts.extend(shlex.quote(flag) for flag in shlex.split(args["extra_flags"]))
    return " ".join(parts)


tool = {
    "name": "web_ctf_tool",
    "description": "Run whatweb, wpscan, or cewl against a CTF web challenge",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "operation": {"type": "string", "enum": list(OPERATIONS)},
            "url": {"type": "string", "description": "Challenge URL"},
            "extra_flags": {"type": "string", "description": "Optional tool-specific flags"}
        },
        "required": ["operation", "url"]
    },
    "build_command": build_command
}

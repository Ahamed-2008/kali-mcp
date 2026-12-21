import shlex


def build_command(args):
    parts = ["john"]
    if args.get("format"):
        parts.extend(["--format", shlex.quote(args["format"])])
    if args.get("wordlist"):
        parts.extend(["--wordlist", shlex.quote(args["wordlist"])])
    parts.append(shlex.quote(args["hash_file"]))
    if args.get("show", False):
        parts.insert(1, "--show")
    return " ".join(parts)


tool = {
    "name": "john_crack",
    "description": "Run John the Ripper against a local challenge hash file",
    "timeout": 600,
    "schema": {
        "type": "object",
        "properties": {
            "hash_file": {"type": "string", "description": "Hash file path inside Kali"},
            "wordlist": {"type": "string", "description": "Optional wordlist path inside Kali"},
            "format": {"type": "string", "description": "Optional John hash format"},
            "show": {"type": "boolean", "description": "Show previously recovered passwords"}
        },
        "required": ["hash_file"]
    },
    "build_command": build_command
}

import shlex


def build_command(args):
    parts = ["ffuf", "-u", shlex.quote(args["url"]), "-w", shlex.quote(args.get("wordlist", "/usr/share/wordlists/dirb/common.txt"))]
    if args.get("match_codes"):
        parts.extend(["-mc", shlex.quote(args["match_codes"])])
    if args.get("extra_flags"):
        parts.extend(shlex.quote(flag) for flag in shlex.split(args["extra_flags"]))
    return " ".join(parts)


tool = {
    "name": "ffuf_scan",
    "description": "Discover web paths by replacing FUZZ in a URL with wordlist entries",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "url": {"type": "string", "description": "Target URL containing FUZZ"},
            "wordlist": {"type": "string", "description": "Wordlist path in Kali"},
            "match_codes": {"type": "string", "description": "HTTP status codes to match"},
            "extra_flags": {"type": "string", "description": "Additional ffuf options"}
        },
        "required": ["url"]
    },
    "build_command": build_command
}

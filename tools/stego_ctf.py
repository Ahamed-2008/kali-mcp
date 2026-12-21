import shlex


OPERATIONS = {"foremost", "zsteg", "steghide_info", "steghide_extract"}


def build_command(args):
    path = shlex.quote(args["file"])
    operation = args["operation"]
    if operation == "foremost":
        return f"foremost -i {path} -o {shlex.quote(args.get('output_dir', '/tmp/foremost-output'))}"
    if operation == "zsteg":
        return f"zsteg -a {path}"
    if operation == "steghide_info":
        return f"steghide info {path}"
    parts = ["steghide", "extract", "-sf", path, "-xf", shlex.quote(args.get("output_file", "/tmp/steghide-output")), "-f"]
    if args.get("passphrase"):
        parts.extend(["-p", shlex.quote(args["passphrase"])])
    return " ".join(parts)


tool = {
    "name": "stego_ctf_tool",
    "description": "Inspect or extract embedded data using foremost, zsteg, and steghide",
    "timeout": 180,
    "schema": {
        "type": "object",
        "properties": {
            "operation": {"type": "string", "enum": sorted(OPERATIONS)},
            "file": {"type": "string", "description": "Challenge file path inside Kali"},
            "output_dir": {"type": "string"},
            "output_file": {"type": "string"},
            "passphrase": {"type": "string"}
        },
        "required": ["operation", "file"]
    },
    "build_command": build_command
}

import shlex


def build_command(args):
    path = shlex.quote(args["file"])
    return "file {0}; checksec --file={0}; readelf -h -l -S {0}; strings -n 6 {0} | head -n 100".format(path)


tool = {
    "name": "binary_info",
    "description": "Summarize a local challenge binary's type, protections, ELF metadata, and strings",
    "timeout": 60,
    "schema": {
        "type": "object",
        "properties": {"file": {"type": "string", "description": "Binary path inside Kali"}},
        "required": ["file"]
    },
    "build_command": build_command
}

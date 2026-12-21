import shlex


def build_command(args):
    path = shlex.quote(args["file"])
    return "file {0}; exiftool {0}; binwalk {0}; foremost -i {0} -o /tmp/foremost-output".format(path)


tool = {
    "name": "file_analyze",
    "description": "Inspect a challenge file's type, metadata, embedded signatures, and extractable files",
    "timeout": 180,
    "schema": {
        "type": "object",
        "properties": {"file": {"type": "string", "description": "File path inside Kali"}},
        "required": ["file"]
    },
    "build_command": build_command
}

import shlex


tool = {
    "name": "python_ctf",
    "description": "Run a Python script file in Kali with optional arguments for a CTF task",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "script": {"type": "string", "description": "Python script path inside Kali"},
            "arguments": {"type": "string", "description": "Optional command-line arguments"},
            "python": {"type": "string", "enum": ["python3", "python"], "description": "Python interpreter"}
        },
        "required": ["script"]
    },
    "build_command": lambda args: "{} {} {}".format(
        args.get("python", "python3"),
        shlex.quote(args["script"]),
        args.get("arguments", "")
    )
}

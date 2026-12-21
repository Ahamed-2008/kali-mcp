import shlex


tool = {
    "name": "rop_gadgets",
    "description": "List return-oriented programming gadgets in a local challenge binary",
    "timeout": 120,
    "schema": {
        "type": "object",
        "properties": {
            "file": {"type": "string", "description": "Binary path inside Kali"},
            "search": {"type": "string", "description": "Optional gadget text filter"}
        },
        "required": ["file"]
    },
    "build_command": lambda args: "ropper --file {}{}".format(
        shlex.quote(args["file"]),
        f" --search {shlex.quote(args['search'])}" if args.get("search") else ""
    )
}

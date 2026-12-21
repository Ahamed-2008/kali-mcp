import shlex


tool = {
    "name": "hash_identify",
    "description": "Suggest hash formats for a supplied hash string using hashid",
    "timeout": 30,
    "schema": {
        "type": "object",
        "properties": {"hash": {"type": "string", "description": "Hash string to identify"}},
        "required": ["hash"]
    },
    "build_command": lambda args: f"hashid {shlex.quote(args['hash'])}"
}

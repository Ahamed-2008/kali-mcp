import shlex


tool = {
    "name": "hashcat_run",
    "description": "Run hashcat on a local challenge hash file with an explicitly selected mode and wordlist",
    "timeout": 600,
    "schema": {
        "type": "object",
        "properties": {
            "hash_file": {"type": "string"},
            "mode": {"type": "string", "description": "Hashcat hash mode number"},
            "wordlist": {"type": "string"},
            "extra_flags": {"type": "string"}
        },
        "required": ["hash_file", "mode", "wordlist"]
    },
    "build_command": lambda args: "hashcat -m {} {} {} {}".format(
        shlex.quote(args["mode"]), shlex.quote(args["hash_file"]),
        shlex.quote(args["wordlist"]),
        " ".join(shlex.quote(flag) for flag in shlex.split(args.get("extra_flags", "")))
    )
}

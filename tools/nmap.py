tool = {
    "name": "nmap_scan",
    "description": "Run an nmap scan against a target",
    "timeout": 180,
    "schema": {
        "type": "object",
        "properties": {
            "target": {
                "type": "string",
                "description": "Target IP, hostname or CIDR range"
            },
            "flags": {
                "type": "string",
                "description": "nmap flags e.g. -sV -p 80,443"
            }
        },
        "required": ["target"]
    },
    "build_command": lambda args: f"nmap {args.get('flags', '-sV --open')} {args['target']}"
}
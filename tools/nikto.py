tool = {
    "name": "nikto_scan",
    "description": "Run a Nikto web vulnerability scan",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "target": {
                "type": "string",
                "description": "Target URL or IP e.g. http://192.168.1.1"
            }
        },
        "required": ["target"]
    },
    "build_command": lambda args: f"nikto -h {args['target']}"
}
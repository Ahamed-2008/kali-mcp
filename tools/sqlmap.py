tool = {
    "name": "sqlmap_scan",
    "description": "SQL injection testing with sqlmap",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "Target URL e.g. http://site.com/page?id=1"
            },
            "extra_flags": {
                "type": "string",
                "description": "Extra sqlmap flags"
            }
        },
        "required": ["url"]
    },
    "build_command": lambda args: f"sqlmap -u '{args['url']}' {args.get('extra_flags', '--batch')}"
}
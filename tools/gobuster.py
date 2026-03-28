tool = {
    "name": "gobuster_scan",
    "description": "Directory and file enumeration with Gobuster",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "target": {
                "type": "string",
                "description": "Target URL e.g. http://192.168.1.1"
            },
            "wordlist": {
                "type": "string",
                "description": "Path to wordlist inside container"
            },
            "mode": {
                "type": "string",
                "enum": ["dir", "dns", "vhost"],
                "description": "Scan mode"
            }
        },
        "required": ["target"]
    },
    "build_command": lambda args: (
        f"gobuster {args.get('mode', 'dir')} "
        f"-u {args['target']} "
        f"-w {args.get('wordlist', '/usr/share/wordlists/dirb/common.txt')}"
    )
}
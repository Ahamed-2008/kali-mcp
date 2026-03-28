tool = {
    "name": "shell",
    "description": "Run any raw shell command inside the Kali container",
    "timeout": 60,
    "schema": {
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "Shell command to run"
            }
        },
        "required": ["command"]
    },
    "build_command": lambda args: args["command"]
}
import shlex


def build_command(args):
    parts = ["hydra"]

    if args.get("logins_file"):
        parts += ["-L", shlex.quote(args["logins_file"])]
    elif args.get("login"):
        parts += ["-l", shlex.quote(args["login"])]

    if args.get("passwords_file"):
        parts += ["-P", shlex.quote(args["passwords_file"])]
    elif args.get("password"):
        parts += ["-p", shlex.quote(args["password"])]

    if args.get("extra_flags"):
        # Split so flags stay flags, but quote each token to avoid shell injection.
        parts.extend(shlex.quote(flag) for flag in shlex.split(args["extra_flags"]))

    target = args["target"]
    # Accept either "host" + protocol or a full "proto://host:port" target.
    if "://" in target:
        parts.append(shlex.quote(target))
    else:
        parts.append(shlex.quote(target))
        parts.append(shlex.quote(args.get("protocol", "ssh")))

    return " ".join(parts)


tool = {
    "name": "hydra_bruteforce",
    "description": "Brute force login credentials with Hydra",
    "timeout": 300,
    "schema": {
        "type": "object",
        "properties": {
            "target": {
                "type": "string",
                "description": "Target host/IP, or a full URL like ssh://192.168.1.10:22"
            },
            "protocol": {
                "type": "string",
                "description": "Service to attack when target is just a host, e.g. ssh, ftp, http-post-form",
                "default": "ssh"
            },
            "login": {
                "type": "string",
                "description": "Single username to try"
            },
            "logins_file": {
                "type": "string",
                "description": "Path to a username wordlist inside the Kali container"
            },
            "password": {
                "type": "string",
                "description": "Single password to try"
            },
            "passwords_file": {
                "type": "string",
                "description": "Path to a password wordlist inside the Kali container"
            },
            "extra_flags": {
                "type": "string",
                "description": "Extra Hydra flags, e.g. -t 4 -V"
            }
        },
        "required": ["target"]
    },
    "build_command": build_command
}

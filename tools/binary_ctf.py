import shlex


OPERATIONS = {
    "gdb": "gdb -q",
    "radare2": "r2 -A",
    "patchelf_print": "patchelf --print-interpreter",
    "patchelf_set_interpreter": "patchelf --set-interpreter"
}


def build_command(args):
    operation = args["operation"]
    path = shlex.quote(args["file"])
    if operation == "gdb":
        return f"gdb -q -batch -ex 'info files' -ex 'info functions' --args {path}"
    if operation == "radare2":
        return f"r2 -A -q -c 'iI; afl' {path}"
    if operation == "patchelf_print":
        return f"patchelf --print-interpreter {path}"
    return f"patchelf --set-interpreter {shlex.quote(args['interpreter'])} {path}"


tool = {
    "name": "binary_ctf_tool",
    "description": "Inspect a challenge binary with GDB or radare2, or inspect and change its ELF interpreter with patchelf",
    "timeout": 180,
    "schema": {
        "type": "object",
        "properties": {
            "operation": {"type": "string", "enum": list(OPERATIONS)},
            "file": {"type": "string", "description": "Binary path inside Kali"},
            "interpreter": {"type": "string", "description": "Interpreter path for patchelf_set_interpreter"}
        },
        "required": ["operation", "file"]
    },
    "build_command": build_command
}

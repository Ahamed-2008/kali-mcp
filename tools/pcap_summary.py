import shlex


tool = {
    "name": "pcap_summary",
    "description": "Summarize protocols, conversations, endpoints, and DNS from a challenge packet capture",
    "timeout": 120,
    "schema": {
        "type": "object",
        "properties": {"file": {"type": "string", "description": "PCAP or PCAPNG path inside Kali"}},
        "required": ["file"]
    },
    "build_command": lambda args: " && ".join([
        f"capinfos {shlex.quote(args['file'])}",
        f"tshark -r {shlex.quote(args['file'])} -q -z io,phs",
        f"tshark -r {shlex.quote(args['file'])} -q -z conv,ip",
        f"tshark -r {shlex.quote(args['file'])} -Y dns -T fields -e frame.number -e ip.src -e dns.qry.name | head -n 100"
    ])
}

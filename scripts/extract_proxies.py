#!/usr/bin/env python3
"""Extract the top-level proxies section from a generated Mihomo config.

The hosted file is consumed as a proxy-provider, so it should contain only
the proxies list, not groups/rules/DNS from the standalone config.
"""
import re
import sys


def main() -> int:
    src, dst = sys.argv[1], sys.argv[2]
    text = open(src, encoding="utf-8").read()
    match = re.search(r"^proxies:\n(.*?)^proxy-groups:", text, re.M | re.S)
    if not match:
        print("proxies section not found", file=sys.stderr)
        return 1
    body = match.group(1).rstrip() + "\n"
    count = len(re.findall(r"^  - name:", body, re.M))
    if count < 3:
        print(f"only {count} nodes; refusing to publish a thin pool", file=sys.stderr)
        return 1
    header = (
        "# Japan residential-broadband pool (VPN Gate volunteers, TCP only).\n"
        "# Auto-refreshed every 3 hours. Consume as a Mihomo proxy-provider\n"
        "# behind a front proxy; direct connection may be blocked.\n"
    )
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(header)
        fh.write("proxies:\n")
        fh.write(body)
    print(f"wrote {count} nodes to {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

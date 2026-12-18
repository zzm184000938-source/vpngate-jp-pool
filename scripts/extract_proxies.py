#!/usr/bin/env python3
"""Extract a residential-only proxies section from a generated Mihomo config.

The hosted file is consumed as a proxy-provider, so it should contain only
the proxies list, not groups/rules/DNS from the standalone config.

SoftEther's own public-vpn servers are dropped: they are stable, but they
are well-known VPN endpoints, not residential broadband. Hosting-flagged
spare nodes are dropped for the same reason. The generator is asked for a
wider pool than needed so enough volunteer nodes survive this filter.
"""
import re
import sys

MAX_NODES = 8
MIN_NODES = 3


def main() -> int:
    src, dst = sys.argv[1], sys.argv[2]
    text = open(src, encoding="utf-8").read()
    match = re.search(r"^proxies:\n(.*?)^proxy-groups:", text, re.M | re.S)
    if not match:
        print("proxies section not found", file=sys.stderr)
        return 1
    entries = re.split(r"(?=^  - name:)", match.group(1), flags=re.M)
    kept = []
    for entry in entries:
        if not entry.startswith("  - name:"):
            continue
        name_line = entry.splitlines()[0]
        if "pubvpn" in name_line or "备胎" in name_line:
            continue
        kept.append(entry.rstrip() + "\n")
        if len(kept) >= MAX_NODES:
            break
    if len(kept) < MIN_NODES:
        print(
            f"only {len(kept)} residential nodes; refusing to publish a thin pool",
            file=sys.stderr,
        )
        return 1
    # Renumber sequentially so dropped nodes leave no gaps in the names.
    renumbered = []
    for i, entry in enumerate(kept, 1):
        entry = re.sub(
            r'^  - name: "JP-\d+-', f'  - name: "JP-{i:02d}-', entry, count=1, flags=re.M
        )
        renumbered.append(entry)
    header = (
        "# Japan residential-broadband pool (VPN Gate volunteers, TCP only).\n"
        "# Auto-refreshed every 3 hours. Consume as a Mihomo proxy-provider\n"
        "# behind a front proxy; direct connection may be blocked.\n"
    )
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(header)
        fh.write("proxies:\n")
        fh.writelines(renumbered)
    print(f"wrote {len(renumbered)} residential nodes to {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

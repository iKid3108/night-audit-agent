#!/usr/bin/env python3
"""Verifikasi tag order >= 80% mf1.<commit8>.<n>. Fallback: orders.json client_order_id."""
import json, re, sys
PATTERN = re.compile(r"^mf1\.[0-9a-f]{8}\.\d+$")

def unwrap(data):
    return data["items"] if isinstance(data, dict) and "items" in data else data

def main(paths):
    fills = unwrap(json.load(open(paths[0])))
    src = paths[0]
    items = fills
    # fills.json tanpa field tag -> fallback orders.json via client_order_id
    if not items or not any("tag" in f for f in items):
        if len(paths) < 2:
            print("fills.json tanpa field tag, orders.json tidak diberikan"); return 2
        items = unwrap(json.load(open(paths[1])))
        src = paths[1]
        tagged = [o.get("client_order_id", "") for o in items]
    else:
        tagged = [f.get("tag", "") for f in items]
    ok = sum(1 for t in tagged if PATTERN.match(t))
    total = len(items)
    ratio = ok / total * 100 if total else 0
    print(f"source={src} total={total} tagged={ok} ratio={ratio:.2f}% threshold=80%")
    return 0 if total and ratio >= 80 else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

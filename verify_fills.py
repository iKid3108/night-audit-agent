#!/usr/bin/env python3
"""Verifikasi fills nyata dari /v1/orders: tag ratio >= 80% mf1.<commit8>.<n>."""
import json, re, sys

PATTERN = re.compile(r"^mf1\.[0-9a-f]{8}\.\d+$")

def unwrap(data):
    return data["items"] if isinstance(data, dict) and "items" in data else data

def main(path):
    with open(path) as f:
        orders = unwrap(json.load(f))
    if not orders:
        print("KOSONG: belum ada fills"); return 1
    ok = sum(1 for o in orders if PATTERN.match(o.get("client_order_id", "")))
    total = len(orders)
    ratio = ok / total * 100
    print(f"total={total} tagged={ok} ratio={ratio:.2f}% threshold=80%")
    return 0 if ratio >= 80 else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

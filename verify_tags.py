#!/usr/bin/env python3
"""Verifikasi tag order >= 80% mf1.<commit8>.<n>."""
import json, re, sys
p = sys.argv[1] if len(sys.argv) > 1 else "fills.json"
fills = json.load(open(p))
ok = sum(1 for f in fills if re.fullmatch(r"mf1\.[0-9a-f]{8}\.\d+", f.get("tag", "")))
total = len(fills)
print(f"fills={total} tagged={ok} ratio={ok/total:.2%}" if total else "tidak ada fills")
sys.exit(0 if total and ok/total >= 0.80 else 1)

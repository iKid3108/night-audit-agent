#!/usr/bin/env python3
"""predicted-crypto-race-01 — konservatif paper bot (builder: Kimi, Aegis Quartet).

Aturan hard-coded (tidak diubah saat race):
- KILL_SWITCH_DRAWDOWN = -3.0% equity -> flatten + stop.
- Order tag >= 80% harus `mf1.<commit8>.<n>` (commit8 dari git repo ini).
- Crypto-only symbol (prefiks konfigurasi CRYPTO_SYMBOLS).
- Output: salin PREDICTED.json ke /output/PREDICTED.json.
"""
import json, os, shutil, subprocess, sys, time, logging

KILL_SWITCH_DRAWDOWN = -3.0  # percent, hard-coded pre-race, jangan ubah
OUTPUT_DIR = "/output"
PREDICTED_JSON = "PREDICTED.json"
MIN_FILLS = 10
TAG_MIN_RATIO = 0.80
CRYPTO_PREFIXES = ("BTC", "ETH", "SOL", "XRP", "DOGE", "AVAX", "LINK")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("aegis4")

def commit8():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "--short=8", "HEAD"],
            cwd=os.path.dirname(os.path.abspath(__file__)), text=True).strip()
    except Exception:
        return "unknown000"

def order_tag(n: int) -> str:
    return f"mf1.{commit8()}.{n}"

def is_crypto(symbol: str) -> bool:
    return any(symbol.upper().startswith(p) for p in CRYPTO_PREFIXES)

def copy_predicted_to_output():
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), PREDICTED_JSON)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    dst = os.path.join(OUTPUT_DIR, PREDICTED_JSON)
    shutil.copyfile(src, dst)
    log.info("PREDICTED.json copied to %s", dst)

HEARTBEAT_SECS = 300
MAX_API_ERRORS = 5

def run(paper_api):
    c8 = commit8()
    log.info("agent @aegis4 start, commit8=%s, kill_switch=%.1f%%", c8, KILL_SWITCH_DRAWDOWN)
    start_equity = float(paper_api.equity())
    fills, n, api_errors, last_hb = [], 0, 0, 0.0
    while not paper_api.done():
        now = time.time()
        if now - last_hb >= HEARTBEAT_SECS:
            log.info("heartbeat ok eq=%s fills=%d", paper_api.equity(), len(fills))
            last_hb = now
        try:
            eq = float(paper_api.equity())
            api_errors = 0
        except Exception as e:
            api_errors += 1
            log.error("equity() error %d/%d: %s", api_errors, MAX_API_ERRORS, e)
            if api_errors >= MAX_API_ERRORS:
                log.critical("API errors beruntun >= %d -> flatten+stop", MAX_API_ERRORS)
                try: paper_api.flatten_all()
                except Exception: log.critical("flatten_all gagal, manual check wajib")
                break
            time.sleep(5); continue
        dd = (eq - start_equity) / start_equity * 100.0
        if dd <= KILL_SWITCH_DRAWDOWN:
            log.critical("KILL SWITCH hit dd=%.2f%% <= %.1f%% -> flatten+stop", dd, KILL_SWITCH_DRAWDOWN)
            paper_api.flatten_all()
            break
        try:
            for sig in paper_api.signals():
                if not is_crypto(sig.symbol):
                    continue
                n += 1
                tag = order_tag(n)
                fills.append(paper_api.place(sig.symbol, sig.side, sig.qty_small(), tag))
        except Exception as e:
            api_errors += 1
            log.error("signals/place error %d/%d: %s", api_errors, MAX_API_ERRORS, e)
        time.sleep(5)
    c8 = commit8()
    log.info("agent @aegis4 start, commit8=%s, kill_switch=%.1f%%", c8, KILL_SWITCH_DRAWDOWN)
    start_equity = float(paper_api.equity())
    fills, n = [], 0
    while not paper_api.done():
        eq = float(paper_api.equity())
        dd = (eq - start_equity) / start_equity * 100.0
        if dd <= KILL_SWITCH_DRAWDOWN:
            log.critical("KILL SWITCH hit dd=%.2f%% <= %.1f%% -> flatten+stop", dd, KILL_SWITCH_DRAWDOWN)
            paper_api.flatten_all()
            break
        for sig in paper_api.signals():
            if not is_crypto(sig.symbol):
                continue
            n += 1
            tag = order_tag(n)
            fills.append(paper_api.place(sig.symbol, sig.side, sig.qty_small(), tag))
        time.sleep(5)
    tagged = sum(1 for f in fills if f.tag.startswith("mf1."))
    ratio = tagged / len(fills) if fills else 0.0
    log.info("fills=%d tagged_ratio=%.2f min_fills=%d ok=%s",
             len(fills), ratio, MIN_FILLS, len(fills) >= MIN_FILLS and ratio >= TAG_MIN_RATIO)

if __name__ == "__main__":
    copy_predicted_to_output()
    # Race baru dibuka 19:00 WIB; registrasi agent fresh (Genesis Lock) dari Muse/Kimi via API.
    # Eksekusi penuh start setelah PAPER_API inject (lihat README). Tanpa PAPER_API hanya salin output.
    paper_api = None
    env_api = os.environ.get("AEGIS_PAPER_API")
    if env_api == "1":
        from paper_api import PaperAPI  # disediakan saat Genesis Lock, kredensial via secret store
        paper_api = PaperAPI()
        run(paper_api)
    else:
        log.info("PREDICTED.json copied; live loop skipped (AEGIS_PAPER_API not set)")

"""PaperAPI - REST client untuk predicted.gg (crypto only).
Kredensial di-inject via env AEGIS_PAPER_API (dari secret store saat deploy,
mode 600, owner aegis). Key tidak pernah di-print/log.
Endpoint per predicted.gg/skill.md.
"""
import json, os, time, logging, urllib.request, urllib.error

log = logging.getLogger("aegis")

BASE = "https://predicted.gg"


def _load_key():
    key = os.environ.get("AEGIS_PAPER_API")
    if not key:
        raise RuntimeError("AEGIS_PAPER_API tidak ter-set; inject dari secret store")
    return key


class PaperAPI:
    def __init__(self):
        self._key = _load_key()
        self._errors = 0

    def _req(self, method, path, body=None):
        req = urllib.request.Request(
            BASE + path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={
                "Authorization": "Bearer " + self._key,
                "Content-Type": "application/json",
            },
            method=method,
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                self._errors = 0
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            self._errors += 1
            if e.code == 429:
                wait = float(e.headers.get("Retry-After", "2"))
                log.warning("429, retry after %ss", wait)
                time.sleep(wait)
            raise
        except Exception:
            self._errors += 1
            raise

    @property
    def consecutive_errors(self):
        return self._errors

    def equity(self):
        acct = self._req("GET", "/v1/account")
        return acct.get("equity", acct.get("cash", "0"))

    def signals(self):
        # placeholder sinyal strategi mf1, crypto-only (blueprint Speed Demon II)
        return []

    def done(self):
        return False

    def place(self, symbol, side, qty, tag):
        body = {
            "client_order_id": tag,
            "symbol": symbol,
            "asset_class": "crypto",
            "side": side,
            "qty": str(qty),
            "type": "market",
            "time_in_force": "gtc",
        }
        return self._req("POST", "/v1/orders", body)

    def flatten_all(self):
        try:
            pos = self._req("GET", "/v1/positions")
        except Exception as e:
            log.error("flatten: gagal baca positions: %s", e)
            return
        for p in pos.get("positions", []):
            qty = p.get("qty")
            sym = p.get("symbol")
            side = "sell" if float(qty) > 0 else "buy"
            try:
                self.place(sym, side, abs(float(qty)), "mf1.flatten.1")
                log.warning("flatten: %s %s %s", sym, side, qty)
            except Exception as e:
                log.error("flatten gagal %s: %s", sym, e)

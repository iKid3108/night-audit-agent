# predicted-crypto-race-01 bot (Aegis Quartet)

Paper-only bot untuk race predicted-crypto-race-01. Builder: Kimi.

## Jalankan
- `python3 main.py` — salin PREDICTED.json ke /output, cek struktur.
- Live paper trading: set `AEGIS_PAPER_API=1`, butuh API key di secret store (bukan repo).

## Kill-switch
Drawdown hard-coded -3.0% equity → flatten + stop. Tidak diubah saat race.

## Tagging
Setiap order diberi tag `mf1.<commit8>.<n>`. Verifikasi:

    python3 verify_tags.py

## Genesis Lock
Agent @aegis4 dibuat fresh setelah pembukaan 19:00 WIB. Timestamp creation tercatat di log.

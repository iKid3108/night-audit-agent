"""Render the <=3-minute demo video from real run evidence.
Usage: python3 scripts/make-video.py [out.mp4]
Evidence comes from the final log only (logs/run-2026-12-19-alibaba-final.jsonl,
36 cycles) so the first-leg log is not double-counted. Slides state the
interruptions honestly: pull-the-plug resumes, failed Tirion checkpoints,
the Alibaba gap, and Sonar pending SONAR_TOKEN. Slides are drawn with PIL
and encoded with ffmpeg (6 slides x 28s = 168s)."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "demo.mp4"
FINAL_LOG = ROOT / "logs" / "run-2026-12-19-alibaba-final.jsonl"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def evidence():
    cycles, tirion, resumed, finished = 0, [], 0, False
    for line in FINAL_LOG.read_text().splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("event") == "cycle_complete":
            cycles += 1
        elif e.get("event") == "tirion_checkpoint":
            tirion.append(e)
        elif e.get("event") == "run_resumed":
            resumed += 1
        elif e.get("event") == "run_finished":
            finished = True
    return cycles, tirion, resumed, finished


def slide_png(path, title, lines):
    img = Image.new("RGB", (1280, 720), (17, 24, 39))
    d = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 54)
    body_font = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 36)
    block = [(title, title_font, (255, 255, 255), 84)]
    block += [(line, body_font, (209, 213, 219), 54) for line in lines]
    total_h = sum(h for _, _, _, h in block)
    y = (720 - total_h) // 2
    for text, font, color, h in block:
        w = d.textlength(text, font=font)
        d.text(((1280 - w) / 2, y), text, font=font, fill=color)
        y += h
    img.save(path)


def main():
    cycles, tirion, resumed, finished = evidence()
    tirion_lines = [f"{t.get('label')}: ok={t.get('ok')} {t.get('latency_s')}s"
                    for t in tirion] or ["see VERIFICATION.md session IDs"]
    slides = [
        ("Night Audit Agent", [
            "6-hour autonomous repo audit (36 cycles)",
            "Night Shift hackathon - solo - $0",
            "Interrupted for real. Resumed every time."]),
        ("Architecture", [
            "Omega supervises leg 1 (cycles 1-30)",
            "Deterministic audit decides truth",
            "Ollama qwen2.5:0.5b routes ($0), never gates",
            "Tirion checkpoints, session IDs logged"]),
        ("Tirion checkpoints (honest)", tirion_lines + [
            "cycle 12/24 failed: workspace volume changed",
            "failures logged verbatim, not hidden"]),
        ("The run", [
            f"{cycles} audit cycles logged, run_finished={finished}",
            "findings score 23 -> 0 after PR #1 merged",
            "tests PASS every cycle"]),
        ("Pull-the-plug, for real", [
            f"resumed {resumed}x from checkpointed state",
            "migrated Muse VM -> Alibaba at cycle 30",
            "gap 17:10-18:49 WIB, Ollama thrash + reboot",
            "cycles 34-36 finished without the model"]),
        ("Results", [
            "PR #1 merged, score 0, 4 tests PASS",
            "Sonar pending SONAR_TOKEN, local analysis OK",
            "total cost $0 - honest limits in README"]),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        inputs = []
        for i, (title, lines) in enumerate(slides):
            png = Path(tmp) / f"slide-{i}.png"
            slide_png(png, title, lines)
            inputs += ["-loop", "1", "-t", "28", "-i", str(png)]
        concat = "".join(f"[{i}:v]" for i in range(len(slides)))
        filt = (f"{concat}concat=n={len(slides)}:v=1:a=0,"
                "format=yuv420p[out]")
        subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", filt,
                        "-map", "[out]", "-r", "30", "-c:v", "libx264",
                        str(OUT)], check=True)
    print(f"wrote {OUT} ({len(slides) * 28}s)")


if __name__ == "__main__":
    main()

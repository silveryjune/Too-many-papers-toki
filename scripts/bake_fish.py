#!/usr/bin/env python3
"""Pre-generate Fish Audio voice for every line and store it inside the script JSON.

Run this on your own computer (it needs internet access to api.fish.audio):
  export FISH_API_KEY=...            # Windows: set FISH_API_KEY=...
  python3 bake_fish.py script.json script_voiced.json
  python3 build.py script_voiced.json out.html

The built HTML then plays the voice with no API key and no internet.
Voice id / model / speed come from config.json (tts section) unless given as options.
"""
import argparse, base64, json, os, pathlib, re, sys, time, urllib.request, urllib.error

ROOT = pathlib.Path(__file__).resolve().parent.parent
MATH = re.compile(r"[=∇∑∫‖|_^{}\\≈α-ωΑ-Ω₀-₉⁰-⁹]")


def speakable(t):  # mirrors speakable() in player.html
    t = re.sub(r"\$\$?[^$]*\$\$?", " ", t)
    t = re.sub(r"\(([^()]*[A-Za-z][^()]*)\)", "", t)
    t = " ".join(w for w in t.split() if not MATH.search(w))
    t = re.sub(r"(\S)\s*(→|->|⇒)\s*", r"\1에서 ", t).replace("←", " ")
    t = t.replace("×", " 곱하기 ").replace("±", " 플러스마이너스 ")
    t = re.sub(r"(\d)\s*~\s*(\d)", r"\1에서 \2", t).replace("~", "")
    t = re.sub(r"[「」『』“”‘’\"'`*#<>\[\]]", "", t)
    t = re.sub(r"[·•…]", " ", t)
    t = re.sub(r"\s+([,.!?])", r"\1", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def spoken_texts(d):
    """Exactly the strings the player passes to speak()."""
    out = []
    for sc in d["scenes"]:
        for f in sc.get("faq", []):
            out.append(f["a"])
        for l in sc["lines"]:
            if l["type"] in ("say", "narrate"):
                out.append(l["text"])
            elif l["type"] == "quiz":
                out.append(l["question"])
                for r in ("correct", "wrong"):
                    out.append(l[r]["text"] + ("\n" + l["explain"] if l.get("explain") else ""))
    return list(dict.fromkeys(out))


def tts(text, key, ref, model, speed):
    body = json.dumps({"text": text, "reference_id": ref, "format": "mp3", "mp3_bitrate": 128,
                       "latency": "normal", "prosody": {"speed": speed}}).encode()
    req = urllib.request.Request("https://api.fish.audio/v1/tts", data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "model": model})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code in (429, 500, 502, 503) and attempt < 2:
                time.sleep(3 * (attempt + 1)); continue
            sys.exit(f"Fish Audio error {e.code}: {msg}")


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8")).get("tts", {})
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out", nargs="?")
    ap.add_argument("--estimate", action="store_true", help="요금 계산만 하고 끝낸다")
    ap.add_argument("--ref", default=cfg.get("reference_id"))
    ap.add_argument("--model", default=cfg.get("model", "s3-pro"))
    ap.add_argument("--speed", type=float, default=cfg.get("speed", 1.0))
    a = ap.parse_args()
    if a.estimate:
        d = json.loads(pathlib.Path(a.script).read_text(encoding="utf-8"))
        t = [speakable(x) for x in spoken_texts(d)]
        b = sum(len(x.encode()) for x in t)
        usd = b / 1e6 * 15
        print(f"대사 {len(t)}개, {sum(len(x) for x in t)}자, {b} UTF-8 바이트")
        print(f"무료 모델(s3-pro-free): 0원 / 유료 모델(s3-pro, 100만 바이트당 $15): 약 ${usd:.3f} (약 {round(usd*1450, -1):.0f}원)")
        return
    if not a.out:
        sys.exit("출력 파일 경로가 필요합니다.")
    key = os.environ.get("FISH_API_KEY")
    if not key:
        sys.exit("FISH_API_KEY 환경변수를 먼저 설정하세요.")
    if not a.ref:
        sys.exit("voice id가 없습니다 (config.json tts.reference_id 또는 --ref).")

    d = json.loads(pathlib.Path(a.script).read_text(encoding="utf-8"))
    audio = d.get("audio", {})
    texts = spoken_texts(d)
    for i, t in enumerate(texts, 1):
        if t in audio:
            continue
        say = speakable(t)
        if not say:
            continue
        mp3 = tts(say, key, a.ref, a.model, a.speed)
        audio[t] = "data:audio/mpeg;base64," + base64.b64encode(mp3).decode()
        print(f"[{i}/{len(texts)}] {say[:40]}")
    d["audio"] = audio
    pathlib.Path(a.out).write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    print(f"done: {len(audio)} clips -> {a.out}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate a Too Many Papers-Toki script JSON and build a single self-contained HTML player.

usage:
  python3 build.py script.json out.html [--sprites DIR] [--name 이름] [--char 폴더이름] [--mode auto|cutout|portrait]

Defaults (character, sprite folder, TTS) come from config.json at the skill root.

--sprites DIR : folder of images named by expression (normal.png, happy.svg, think.jpg, ...)
                used for the first character. Defaults to assets/sprites/<char>.
"""
import argparse, base64, json, mimetypes, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXPRS = {"normal", "happy", "think", "surprised", "pout", "nod"}
BGS = {"classroom", "library", "night", "lab"}


def fail(errs):
    print("SCRIPT INVALID:", file=sys.stderr)
    for e in errs:
        print("  -", e, file=sys.stderr)
    sys.exit(1)


def validate(d):
    errs = []
    for k in ("meta", "characters", "scenes"):
        if k not in d:
            errs.append(f"missing top-level '{k}'")
    if errs:
        fail(errs)
    chars = set(d["characters"])
    if not chars:
        errs.append("characters is empty")
    if not d["meta"].get("paper", {}).get("title"):
        errs.append("meta.paper.title is required")
    nq = 0
    for si, sc in enumerate(d["scenes"]):
        where = f"scenes[{si}]"
        if not sc.get("title"):
            errs.append(f"{where}.title missing")
        if sc.get("background", "classroom") not in BGS:
            errs.append(f"{where}.background must be one of {sorted(BGS)}")
        for fi, f in enumerate(sc.get("faq", [])):
            w = f"{where}.faq[{fi}]"
            if not f.get("q") or not f.get("a"):
                errs.append(f"{w} needs q and a")
            elif len(f["a"]) > 220:
                errs.append(f"{w}.a is {len(f['a'])} chars; keep it under 220")
            if "expr" in f and f["expr"] not in EXPRS:
                errs.append(f"{w}.expr '{f['expr']}' not in {sorted(EXPRS)}")
        for li, l in enumerate(sc.get("lines", [])):
            w = f"{where}.lines[{li}]"
            t = l.get("type")
            if t not in ("say", "narrate", "quiz", "board"):
                errs.append(f"{w}.type '{t}' unknown"); continue
            if t in ("say", "quiz") and l.get("speaker") not in chars:
                errs.append(f"{w}.speaker '{l.get('speaker')}' not in characters")
            for ek in ("expr",):
                if ek in l and l[ek] not in EXPRS:
                    errs.append(f"{w}.expr '{l[ek]}' not in {sorted(EXPRS)}")
            if t in ("say", "narrate") and not l.get("text"):
                errs.append(f"{w}.text missing")
            if t in ("say", "narrate") and len(l.get("text", "")) > 140:
                errs.append(f"{w}.text is {len(l['text'])} chars; split it (max 140)")
            if t == "quiz":
                nq += 1
                ch = l.get("choices", [])
                if not (2 <= len(ch) <= 4):
                    errs.append(f"{w}.choices needs 2-4 items")
                if not isinstance(l.get("answer"), int) or not (0 <= l["answer"] < len(ch)):
                    errs.append(f"{w}.answer must index into choices")
                for r in ("correct", "wrong"):
                    if not l.get(r, {}).get("text"):
                        errs.append(f"{w}.{r}.text missing")
                if not l.get("source"):
                    errs.append(f"{w}.source missing (quiz answers must cite the source)")
                import re as _re
                for r in ("correct", "wrong"):
                    if _re.search(r"(첫|두|세|네) ?번째|[1-4]번(?! ?째)|맨 ?(위|아래)|위에서|아래에서", l.get(r, {}).get("text", "") + l.get("explain", "")):
                        errs.append(f"{w}.{r}: choices are shuffled at play time, so don't refer to positions like '첫 번째'")
    if nq == 0:
        errs.append("no quiz found; include at least one per major section")
    if errs:
        fail(errs)
    return nq


def data_url(p):
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def load_sprites(folder):
    out = {}
    for p in sorted(pathlib.Path(folder).iterdir()):
        if p.stem in EXPRS and p.suffix.lower() in (".svg", ".png", ".jpg", ".jpeg", ".webp", ".gif"):
            out[p.stem] = data_url(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out")
    ap.add_argument("--sprites"); ap.add_argument("--char")
    ap.add_argument("--name", help="display name for the first character")
    ap.add_argument("--mode", default=None, choices=["auto", "cutout", "portrait"])
    a = ap.parse_args()

    d = json.loads(pathlib.Path(a.script).read_text(encoding="utf-8"))
    nq = validate(d)
    cfgp = ROOT / "config.json"
    cfg = json.loads(cfgp.read_text(encoding="utf-8")) if cfgp.exists() else {}
    ccfg = cfg.get("character", {})
    first = next(iter(d["characters"]))
    name = a.name or (None if a.char else ccfg.get("name"))
    if name:
        d["characters"][first]["name"] = name
    if a.sprites:
        folder = pathlib.Path(a.sprites)
    elif a.char:
        folder = ROOT / "assets" / "sprites" / a.char
    else:
        folder = ROOT / ccfg.get("sprites", "assets/sprites/tokki")
    expr = load_sprites(folder)
    if not expr:
        fail([f"no sprite images found in {folder}"])
    mode = a.mode or ("cutout" if all(v.startswith("data:image/svg") for v in expr.values()) else "auto")
    sprites = {first: {"mode": mode, "expr": expr}}

    tpl = (ROOT / "assets" / "player.html").read_text(encoding="utf-8")
    safe = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    tts = dict(cfg.get("tts", {"provider": "browser"}))
    tts.pop("api_key", None)  # 키는 절대 HTML에 넣지 않는다
    html = (tpl.replace("/*__SCRIPT_DATA__*/", safe(d))
               .replace("/*__SPRITES__*/", safe(sprites))
               .replace("/*__CONFIG__*/", safe({"tts": tts, "author": cfg.get("author", "SilveryJune")})))
    pathlib.Path(a.out).write_text(html, encoding="utf-8")
    nl = sum(len(s["lines"]) for s in d["scenes"])
    na = len(d.get("audio", {}))
    print(f"built {a.out}: {len(d['scenes'])} scenes, {nl} lines, {nq} quizzes, sprites={sorted(expr)} from {folder}, tts={tts.get('provider')}, baked audio={na}")


if __name__ == "__main__":
    main()

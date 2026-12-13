#!/usr/bin/env python3
"""Generate MP3 pronunciations for everything the Wortschatz app reads aloud.

Reads vocab_words.tsv, vocab_cases.tsv and vocab_expressions.tsv, synthesises
each German text once with a Piper voice, and writes:

  audio/<id>.mp3     one file per distinct text (only new texts are generated)
  audio/index.json   {"voice": ..., "files": {"<exact text>": "<id>.mp3", ...}}

The app looks texts up in index.json by their exact string, so the texts
collected here must match what the app passes to say().

Usage (normally run by .github/workflows/audio.yml):
  python tools/make_audio.py --model .voice/de_DE-thorsten-high.onnx
  python tools/make_audio.py --fake      # silent files, for testing the pipeline
"""
import argparse, csv, hashlib, io, json, re, subprocess, sys, tempfile, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUDIO = ROOT / "audio"
EXTRAS = [  # phrases the app speaks from its settings panel
    "Das kommt darauf an, ob ich heute rechtzeitig fertig werde.",
    "Hallo! So klinge ich.",
    "Das kommt darauf an.",
]


def read_tsv(name):
    path = ROOT / name
    if not path.exists():
        return []
    lines = [l for l in path.read_text(encoding="utf-8").replace("\r", "").split("\n") if l.strip() and not l.startswith("#")]
    if not lines:
        return []
    head = [h.strip() for h in lines[0].split("\t")]
    return [{h: (c[i].strip() if i < len(c) else "") for i, h in enumerate(head)} for c in (l.split("\t") for l in lines[1:])]


def collect():
    texts = []
    roots = [Path(".")] + sorted(p for p in Path("months").glob("*") if p.is_dir())
    for root in roots:
        for r in read_tsv(root / "vocab_words.tsv"):
            if r.get("german") and r.get("english"):
                texts += [r["german"], r.get("example_de", "")]
        for r in read_tsv(root / "vocab_cases.tsv"):
            if r.get("sentence") and r.get("answer") and "___" in r["sentence"]:
                texts.append(r["sentence"].replace("___", r["answer"], 1))
        for r in read_tsv(root / "vocab_expressions.tsv"):
            if r.get("german") and r.get("english"):
                texts += [r["german"], r.get("example_de", "")]
    texts += EXTRAS
    seen, out = set(), []
    for t in texts:
        if t and t not in seen:
            seen.add(t)
            out.append(t)
    return out


def speakable(text):
    """What the voice actually reads: dialogue dashes become pauses."""
    t = re.sub(r"([.!?…])\s+[–—-]\s+", r"\1 ", text)   # "Kommst du? – Ja." -> "Kommst du? Ja."
    t = re.sub(r"\s+[–—]\s+", ", ", t)
    t = re.sub(r"\s*…", ".", t).replace("„", "").replace("“", "")
    if not re.search(r"[.!?]$", t):
        t += "."                                         # single words get a natural falling end
    return t


def file_id(voice, text):
    return hashlib.sha1(f"{voice}|{text}".encode("utf-8")).hexdigest()[:12] + ".mp3"


def to_mp3(wav_bytes, dest):
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        tmp.write(wav_bytes)
        tmp.flush()
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp.name, "-ac", "1", "-b:a", "48k", str(dest)], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", help="Piper .onnx voice model")
    ap.add_argument("--fake", action="store_true", help="write short silent files instead of speech")
    ap.add_argument("--length-scale", type=float, default=1.05, help=">1 speaks a little slower")
    args = ap.parse_args()
    if not args.fake and not args.model:
        ap.error("--model is required (or --fake)")

    voice_name = "fake" if args.fake else Path(args.model).stem
    AUDIO.mkdir(exist_ok=True)
    index_path = AUDIO / "index.json"
    old = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    old_files = old.get("files", {}) if old.get("voice") == voice_name else {}

    texts = collect()
    voice = syn = None
    if not args.fake:
        try:
            from piper_tts import PiperVoice
            from piper_tts.config import SynthesisConfig
        except ImportError:
            from piper import PiperVoice
            from piper.config import SynthesisConfig
        voice = PiperVoice.load(args.model)
        syn = SynthesisConfig(length_scale=args.length_scale, sentence_silence=0.25)

    files, made = {}, 0
    for n, text in enumerate(texts, 1):
        name = old_files.get(text) or file_id(voice_name, text)
        dest = AUDIO / name
        if not dest.exists():
            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                if args.fake:
                    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(22050); wf.writeframes(b"\0\0" * 2205)
                else:
                    voice.synthesize_wav(speakable(text), wf, syn_config=syn)
            to_mp3(buf.getvalue(), dest)
            made += 1
            if made % 50 == 0:
                print(f"  {made} new files ({n}/{len(texts)})", flush=True)
        files[text] = name

    keep = set(files.values())
    removed = 0
    for f in AUDIO.glob("*.mp3"):
        if f.name not in keep:
            f.unlink()
            removed += 1
    index_path.write_text(json.dumps({"voice": voice_name, "files": files}, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{len(texts)} texts · {made} generated · {removed} removed · voice {voice_name}")


if __name__ == "__main__":
    sys.exit(main())

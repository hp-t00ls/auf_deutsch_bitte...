---
name: auf-deutsch-bitte
description: >-
  Use this skill when maintaining or updating the Auf Deutsch, bitte PWA,
  adding monthly vocabulary packs under months/YYYY-MM/, or modifying TSV
  corpora, audio generation, or service worker caching.
---

# Auf Deutsch, bitte — Repo Workflow

## Architecture
- **Drills (`index.html`)**: Fetches `b1c1_corpus.tsv`, `sentence_corpus.tsv`, and `plural_nouns.tsv`.
- **Wortschatz (`wortschatz.html`)**: Fetches `vocab_words.tsv`, `vocab_cases.tsv`, and `vocab_expressions.tsv`, plus `months/index.json` for the **Archiv** switcher. All batches are unlocked; no level gating.
- **Offline / PWA (`sw.js`, `manifest.webmanifest`)**: `sw.js` precaches HTML, icons, and root drill TSVs, and caches fetched TSVs and `.mp3` recordings.

## Monthly Vocab Workflow
1. Create `months/YYYY-MM/` containing `vocab_words.tsv`, `vocab_cases.tsv`, `vocab_expressions.tsv` (and optionally `b1c1_corpus.tsv`, `sentence_corpus.tsv`, `plural_nouns.tsv`) following `DATA_FORMAT.md`.
2. Add `"YYYY-MM"` to `months/index.json` so it appears in the **Archiv** section of `wortschatz.html`.
3. Both apps automatically check `months/YYYY-MM/` for the current calendar month before falling back to root TSVs.

## Audio & Verification
- `.github/workflows/audio.yml` runs `tools/make_audio.py` on changes to `vocab_*.tsv` or `months/*/vocab_*.tsv`.
- Verify `make_audio.collect()` locally with:
  ```bash
  python3 -c 'import sys; sys.path.insert(0, "tools"); import make_audio; print(len(make_audio.collect()))'
  ```

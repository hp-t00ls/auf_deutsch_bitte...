# Project Recap

## What Changed

1. **Compact `index.html` (no embedded TSVs)**
   - Removed the inline `<script type="text/plain" id="tsv-...">` blocks and `embedded` / `BUILT` fallback.
   - Restored `sentence_corpus.tsv` (180 sentences) so all 3 drill tabs (*Lücken*, *Fälle*, *Plural*) load from external TSVs.
   - Added `Adjektiv-gemischt`, `Adjektiv-schwach`, and `Adjektiv-stark` to `WORD_TYPES` in `index.html` so `b1c1_corpus.tsv` parses without skipped rows.
   - Switched `fetchText()` to try `./` before `raw.githubusercontent.com` when hosted over HTTP(S), and added `Lade Korpus…` / offline handling for empty `localStorage`.
   - Added `./b1c1_corpus.tsv`, `./sentence_corpus.tsv`, and `./plural_nouns.tsv` to `PRECACHE` in `sw.js`.

2. **Monthly Vocab & Archive (`months/YYYY-MM/`)**
   - Moved the existing vocab into `months/2026-11/` (`vocab_words.tsv`, `vocab_cases.tsv`, `vocab_expressions.tsv`) and created `months/index.json` (`["2026-11"]`).
   - Removed the empty `vocab/2026-11.tsv` leftover.
   - Updated `index.html` and `wortschatz.html` to check `months/YYYY-MM/<file>` first on startup and **Sync**, falling back to the root TSVs and showing `"Für YYYY-MM gibt es noch keinen Monatsordner – Standard-Korpus aktiv."` on manual Sync if no monthly folder exists yet.
   - Removed level-locking (`Stufe 1, 2, ...`) in `wortschatz.html` so all batches for the active month are open, and added an **Archiv** section driven by `months/index.json`.
   - Updated `tools/make_audio.py` and `.github/workflows/audio.yml` to also scan `months/*/vocab_*.tsv`.

3. **Palette & Bretzel Icons**
   - Updated `:root` in `index.html` and `wortschatz.html`: kept orange (`#f0a64a`) and lila (`#c58bd8`), replaced dirty-white/olive with blue (`#64b5f6`), turquoise (`#4dd0c4`), and green (`#68d391`).
   - Replaced the `"dä"` icons (`icon-512.png`, `icon-maskable-512.png`, `icon-192.png`, `apple-touch-icon.png`) with an orange two-loop bretzel on `#2a2233` with asymmetric purple/turquoise pose-estimation keypoints and black skeleton lines.

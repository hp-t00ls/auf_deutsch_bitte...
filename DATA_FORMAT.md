# Wortschatz data format

`wortschatz.html` reads three tab-separated files (TSV). The first line of each is the header. Columns are separated by **one tab**. Empty cells are allowed. Lines starting with `#` are ignored.

## Structure

- Every **50 rows** of `vocab_words.tsv` make one word batch (*Wörter N*).
- The rows of `vocab_cases.tsv` whose `word` matches a word from that batch make its case batch (*Fälle N*). It unlocks once *Wörter N* is mastered.
- Every **50 rows** of `vocab_expressions.tsv` make one expression batch (*Ausdrücke N*).
- One level (*Stufe N*) = *Wörter N* + *Fälle N* + *Ausdrücke N*. The next level unlocks when all three are mastered.
- **Always add new rows at the bottom.** Inserting rows in the middle shifts later words into other batches. Progress is saved per word or sentence, so it is never lost.

## vocab_words.tsv

| column | required | content | example |
|---|---|---|---|
| `type` | yes | `n` noun, `v` verb, `adj`, `adv`, `konj`, `präp` | `n` |
| `german` | yes | Nouns **with article** (`der/die/das`). Reflexive verbs with `sich`. Unique. | `die Entscheidung` |
| `plural` | nouns | Plural with article; empty if none | `die Entscheidungen` |
| `english` | yes | Short English meaning. Use a parenthesis to disambiguate. | `decision` |
| `alt` | no | Other German answers that also count, separated by `;` | `die Chance` |
| `info` | no | Government and forms: preposition + case, past forms, word order | `für + Akk · entschied, hat entschieden` |
| `example_de` | yes | One natural sentence, most common usage | `Diese Entscheidung ist mir nicht leichtgefallen.` |
| `example_en` | yes | Translation of the example | `This decision wasn't easy for me.` |

## vocab_cases.tsv

One row per word (more than one is allowed). The gap must contain a declined article, pronoun or adjective, so the case is visible.

| column | required | content | example |
|---|---|---|---|
| `word` | yes | Exactly the `german` value from `vocab_words.tsv` | `der Grund` |
| `sentence` | yes | Sentence with exactly one gap `___` | `Aus ___ komme ich später.` |
| `hint` | yes | Base form (Nominative) shown in the gap | `dieser Grund` |
| `answer` | yes | Declined form that fills the gap | `diesem Grund` |
| `case` | yes | `Nom`, `Akk`, `Dat` or `Gen` | `Dat` |
| `why` | yes | The trigger: preposition, verb or rule | `aus + Dat` |
| `english` | yes | Translation of the full sentence | `For this reason I'll come later.` |

## vocab_expressions.tsv

An English phrase and its most common German equivalent: an idiomatic equivalent, not a word-for-word translation.

| column | required | content | example |
|---|---|---|---|
| `german` | yes | The most common German equivalent, full sentence with punctuation | `Ich verstehe nur Bahnhof.` |
| `english` | yes | The English expression | `It's all Greek to me.` |
| `alt` | no | Other accepted German versions, separated by `;` | `Das ist mir Wurst.` |
| `note` | yes | How it's used: register, typical continuation, grammar | `Oft weiter mit „ob …“ (Verb am Ende).` |
| `example_de` | yes | A short context, ideally a mini-dialogue with „–“, showing the expression in use | `Kommst du mit? – Das kommt darauf an, ob ich rechtzeitig fertig werde.` |
| `example_en` | yes | Translation of the context | `Are you coming? – That depends on whether I finish in time.` |

## Turning your own notes into these files

Give Claude your raw material in any form: course handouts, word lists, photos of notes, sentences from class. Then ask it to "convert this to the Wortschatz TSV format in DATA_FORMAT.md, appending after the existing rows". Claude should:

1. Normalise nouns to `article + singular` and add the plural.
2. Fill `info` with preposition + case for verbs and adjectives.
3. Write one natural example sentence and one case sentence for each word, and a short dialogue context plus usage note for each expression (gap with a declined article, pronoun or adjective, mixing all four cases).
4. Drop duplicates of words already in the files.
5. Output complete TSV rows, ready to paste at the bottom of each file. Keep words and their case rows in matching batches of 50.

## Audio

`.github/workflows/audio.yml` runs `tools/make_audio.py` whenever a `vocab_*.tsv` file changes. It records every word, example sentence, case sentence and expression with the Piper voice „Thorsten“ (German, high quality) and commits the MP3s plus `audio/index.json` to `audio/`. Only new or changed texts are recorded, and files for deleted rows are removed. The app plays these recordings and falls back to the device voice for texts that aren't recorded yet. You can also start the job by hand: GitHub → Actions → *Generate audio* → *Run workflow*.

## Installed app

The repo is a small installable web app (PWA): `manifest.webmanifest`, `sw.js` and the icons. Hosted with GitHub Pages (Settings → Pages → Deploy from a branch → `claude/phone-app`, folder `/`), it can be added to the home screen. On every start with internet, and on **Sync**, it loads the newest pages, word lists and audio index from GitHub, and it keeps a copy for offline use (recordings are saved once played).

## prep_corpus.tsv (Grammatik → Präpositionen)

One row per card. The gap `___` holds the preposition plus article (contracted when usual: `zum`, `im`, `ans`).

| column | meaning |
|---|---|
| `id` | short unique id (`a01`, `w07` …) |
| `group` | `Akkusativ`, `Dativ`, `Genitiv`, `Wechsel: wo?`, `Wechsel: wohin?`, `Wo/Wohin/Woher`, `Zeit` |
| `german` | sentence with `___` |
| `answer` | accepted answers separated by ` \| `, the usual form first (`zum \| zu dem`) |
| `prep` | the preposition (`zu`) |
| `case` | `Akk`, `Dat`, `Gen` |
| `noun` | noun in the nominative, shown in brackets (`der Zahnarzt`, `die Kinder (Pl.)`), empty if none |
| `english` | translation (always shown: it gives the meaning) |
| `why` | one-line rule shown after answering; for `Wo/Wohin/Woher` start with `wo?`, `wohin?` or `woher?` |

The same tab also uses `adjective_corpus.tsv` (same `{…}` gap format as `b1c1_corpus.tsv`) for the declension cards.

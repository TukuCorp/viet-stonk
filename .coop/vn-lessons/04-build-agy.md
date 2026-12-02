# Build S3 (agy)

Owner: agy · File edited: `_vnlessons/copy.md` (unslopped from `_vnlessons/copy-draft.md`).
All `## <id>` headings, `title:`/`body:`/`rule:`/`layer:`/`watch:` keys, numbers, `[n]` citations, and `IF ... THEN` rule structures preserved. Removed AI-scent vocabulary (`leverage`), three-beat slogans (`Seven drawdowns, four stages, one cycle.`), staccato pairs, and internal phrasing (`from the same research folder`). Zero em dashes, zero curly quotes.

## `fact_guard.py` output
```text
$ python -X utf8 C:/Users/tukum/.claude/skills/unslop/scripts/fact_guard.py _vnlessons/copy-draft.md _vnlessons/copy.md
no fact drift
EXIT:0
```

## `lexicon_scan.py` & punctuation check
```text
$ python -X utf8 C:/Users/tukum/.gemini/config/skills/unslop/scripts/lexicon_scan.py _vnlessons/copy.md
no lexicon hits
EXIT:0

$ Select-String -Path _vnlessons/copy.md -Pattern '—|[“”‘’]'
(0 matches)
```

## `build_lessons.py` output
```text
$ python -X utf8 _vnlessons/build_lessons.py
WARN sources never cited: [17, 22, 23, 24, 26, 28, 30, 32, 47, 48, 49, 50, 53, 61, 62, 79, 100, 102, 105, 106, 107, 108, 118, 119]
wrote C:\Users\tukum\Downloads\viet-stonk\.lavish\2026-11-28-vietnam-lessons.html 70110 bytes; 19 rules; 54 sources cited; scoreboard True
EXIT:0
```

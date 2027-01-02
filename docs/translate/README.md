# ملفات الترجمة / Translation files

`src/` is made from the program itself (`L10N.missing`, `ERT_HELP`): do not look for phrases in `index.html`, these files are complete.

| Source | Languages | Deliver as |
|---|---|---|
| `new-*.json`, `new-help-*.json` | fr es de tr ru zh ja ko pt it nl pl id uk vi el hi th fa ur | `out/<xx>/new-01.json` ... |
| `vi-*.json` | vi | `out/vi/vi-01.json` |
| `el-*.json`, `el-help-*.json` | el | `out/el/...` |
| `hi-*.json`, `hi-help-*.json` | hi | `out/hi/...` |
| `full-*.json`, `full-help-*.json` | th, then fa, then ur | `out/th/full-01.json` ... |

- Phrase files: the key is the English phrase, write the translation as the value. Help files: the key stays, replace the English value.
- Translate whole sentences by meaning. Never word by word, never "translation: <English>", never a sentence that is half English.
- Keep `{}`, numbers (digits 0-9 only), signs at the start, and the English names of arrays, companies, file formats, NMEA, USB, API, GPS.
- Before delivery: `python3 tools/check_translation.py docs/translate/src/<file> docs/translate/out/<xx>/<file> <xx>` must end with `bad 0`. Write that line in the comment.

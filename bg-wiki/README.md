# Text from BG Wiki

This folder is for text copied from [BG Wiki](https://www.bg-wiki.com/ffxi/). That text is **not** under this repository's GPL-3.0. It stays under BG Wiki's own Creative Commons licence: Attribution, NonCommercial, ShareAlike. BG Wiki does not endorse this project.

There is no text here yet. The app shows none until `licence.json` has the address of the licence, with its version, as BG Wiki's copyright notice gives it.

## One file per quest
Named like the file in `quests/`, for example `better-part-of-valor.json`:

```json
{
  "page": "Name of the wiki page",
  "taken": "2026-12-27",
  "changed": "",
  "steps": ["The wiki's words for step 1", ""]
}
```
- `steps`: one text for each step in the quest file, in the same order. Empty when the wiki says nothing about it; the app then shows its own text. A new line is `\n`.
- `changed`: empty for the exact words, without wiki markup. Otherwise say what was changed; the app shows it.
- No images and no game dialogue.

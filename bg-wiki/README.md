# Text from BG Wiki

This folder is for text copied from [BG Wiki](https://www.bg-wiki.com/ffxi/). That text is **not** under this repository's GPL-3.0. It stays under BG Wiki's own Creative Commons licence: Attribution, NonCommercial, ShareAlike. BG Wiki does not endorse this project.

The texts are not in this repository yet: they are published once `licence.json` has the address of the licence, with its version, as BG Wiki's copyright notice gives it.

`tools/build_wiki.py` makes them from the pages in the Windower add-on [Chronicle](https://github.com/jintawk/ffxi-chronicle), which carries BG Wiki's walkthroughs with every visible word kept. Which lines go with which step is in its `PICK` table.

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
- `steps`: one text for each step in the quest file, in the same order. Empty when the wiki says nothing about it; the app then shows its own text. A new line is `\n`, a list item starts with `•`, and an em space before it is one level deeper.
- `changed`: what was changed besides taking out the wiki's markup, empty for nothing; the app shows it.
- No images and no game dialogue.

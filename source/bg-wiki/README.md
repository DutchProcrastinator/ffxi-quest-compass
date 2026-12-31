# Text from BG Wiki

This folder is for text copied from [BG Wiki](https://www.bg-wiki.com/ffxi/). That text is **not** under this repository's GPL-3.0. It stays under BG Wiki's own Creative Commons licence: [Attribution, NonCommercial, ShareAlike 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). BG Wiki does not endorse this project.

`tools/build_wiki.py` makes them from a local copy of BG Wiki ([wiki-dumps](https://github.com/ffxi-dev/wiki-dumps)). The first 18 come from the pages in the Windower add-on [Chronicle](https://github.com/jintawk/ffxi-chronicle), which carries BG Wiki's walkthroughs with every visible word kept. Which lines go with which step is in its tables `LOCAL` and `PICK`; a quest with one step gets the whole page.

## Items quests and upgrades ask for
`items/uses.json`: for each item, the names of the quests and upgrades that ask for it, from BG Wiki's "used in quests" tables and quest headers, for the Upgrades page's "Don't sell" lists. Changed: only those names are kept. Made by `tools/build_uses.py` in quest-companion, which writes it for both projects.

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

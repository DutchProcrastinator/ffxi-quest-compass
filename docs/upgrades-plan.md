# Plan: the Upgrades page

Asked by the owner (2026-12-29): a new sidebar icon for character upgrades, "stuff like gobbie bag upgrades, skills you don't have etc.", with research and a plan first. The plan below was shown to the owner; nothing is built yet. Delete this file once the page is done, and move what was found out to `notes.md`.

## The page
"Upgrades", behind an arrow-up icon in the sidebar. It shows what the character can still get, with the next step for each. Each entry: done or not done, what you need, and a link that opens the quest in the app or on BG Wiki.

| Section | Shows | From |
|---|---|---|
| Storage | Next Gobbiebag part and its items, ticking the ones carried; Mog Safe, Mog Safe 2, Mog Sack, Mog Locker | `items.json` bag sizes, quest logs |
| Jobs | Locked jobs, limit breaks, whether merit points, job points and master levels are unlocked | `profile.json`, quest logs, key items |
| Weapon skills | Quested weapon skills not unlocked | quest logs |
| Skills | Combat and magic skills below the cap for the job and level; craft levels | `profile.json` `skills`, a new cap table |
| Spells | Spells the jobs can learn at their level that are not known | add-on 0.13, Windower `res/spells.lua` (`levels`) |
| Trusts, mounts, maps | The missing ones | `profile.json` `trusts`, key items (`res/key_items.lua`, categories `Mounts` and `Magical Maps`) |

Paid extras (Mog Wardrobes 3 to 8) and the Mog Satchel (needs two-factor login) don't count as missing.

"Skills you don't have" was read as weapon skills, skill levels and spells.

## Stages
1. No add-on change: icon and page, storage, jobs, weapon skills, Trusts, mounts, maps, craft levels.
2. Skill caps: a new `tools/build_skills.py` makes the table from LandSandBoat's `data/skills.yaml` (branch `base`; `skills.ranks` is skill to job to rank, `skills.caps` is level to rank to cap). The old `sql/skill_*.sql` files are gone.
3. Spells: add-on 0.13 also writes the known spells (now only teleport spells and Trusts). The Windower pull request is for 0.12: leave it alone unless the owner wants it updated.

Each stage: tests, and a look in demo mode (`questcompass/demo.py` needs made-up data for the page), never a window on the owner's desktop.

## Found out
- The unlock quests are nearly all in `quests/` already, mostly one-step stubs: the ten Gobbiebag parts, `give-a-moogle-a-break`, `moogles-in-the-wild`, `flower-child` and the other two for Mog Safe 2, the limit breaks, the job unlocks, `chocobos-wounds`. Weapon skill quests were only spot-checked; `Inheritor` (name tried) has no file.
- Storage rules and prices: BG Wiki *Inventory 101* (local copy). Gobbiebag: 30 slots to 80 in steps of 5, or a Goblin Stew 880 per part. Mog Satchel matches the Gobbiebag by itself; a Mog Sack smaller than the inventory needs a free upgrade at an Artisan Moogle. Mog Safe: 50, 60, 70, 80; Safe 2 mirrors it. Mog Locker: after ToAU mission 2, 30 to 80 slots, paid in Imperial pieces. Mog Case and Wardrobes 1 and 2 start at 80.
- Weapon skill quests are listed on BG Wiki *Weapon Skills*; some weapon skills come from merit points.
- `profile.json` `jobs` has every job; level 0 is taken to mean locked (not confirmed).
- Mog Safe sizes can be missing from `items.json` when not in the Mog House: work them out from the finished quests.
- Some maps are temporary ones for instances (BG Wiki *Category:Magical Maps* lists them): leave them out.
- The sidebar buttons and pages are in `ui/index.html`; the page names are `PAGES` in `ui/app.js` and `questcompass/controller.py`; the character pages are made in `questcompass/profile.py`.

-- The Upgrades page: what the character can still get, with the next step for each (quest-compass's
-- questcompass/upgrades.py). A row's done is true, false, or nil while the game has not said.
local story = require('lib/story')
local db = require('lib/db')
local links = require('lib/links')

local upgrades = {}

-- Storage (BG Wiki, Inventory 101 and Mog Locker), the quests that unlock jobs and raise the level cap, the quested weapon
-- skills, and the maps that are only there in an instance.
local GOBBIEBAG = {{"i", {"Dhalmel Leather", "Steel Ingot", "Linen Cloth", "Peridot"}}, {"ii", {"Ram Leather", "Mythril Ingot", "Wool Cloth", "Turquoise"}}, {"iii", {"Tiger Leather", "Gold Ingot", "Velvet Cloth", "Painite"}}, {"iv", {"Cermet Chunk", "Darksteel Ingot", "Silk Cloth", "Goshenite"}}, {"v", {"Bugard Leather", "Paktong Ingot", "Moblinweave", "Rhodonite"}}, {"vi", {"Balloon Cloth", "Shakudo Ingot", "H.Q. Eft Skin", "Iolite"}}, {"vii", {"Lynx Leather", "Adaman Ingot", "Rainbow Cloth", "Deathstone"}}, {"viii", {"Smilodon Leather", "Electrum Ingot", "Cilice", "Angelstone"}}, {"ix", {"Orichalcum Ingot", "Peiste Leather", "Oil-Soaked Cloth", "Oxblood Orb"}}, {"x", {"Molybdenum Ingot", "Griffon Leather", "Foulard", "Angel Skin Orb"}}}
local MOG_SAFE = {{"give-a-moogle-a-break", {"Bronze Bed", "Power Bow", "Beetle Ring"}}, {"the-moogles-picnic", {"Mahogany Bed", "Shrimp Lure", "Selbina Butter"}}, {"moogles-in-the-wild", {"Noble's Bed", "Raptor Mantle", "Wool Hat"}}}
local SECOND_FLOOR = {{"growing-flowers", "Marguerite"}, {"a-ladys-heart", "Amaryllis"}, {"flower-child", "Lilac"}}
local LOCKER = {[30] = "4 Imperial Mythril Pieces", [40] = "2 Imperial Gold Pieces", [50] = "3 Imperial Gold Pieces", [60] = "5 Imperial Gold Pieces", [70] = "10 Imperial Gold Pieces"}
local ALIASES = {["Smilodon Leather"] = "Smildn. Leather", ["Oil-Soaked Cloth"] = "Oil-Soaked Clth."}
local JOB_QUESTS = {["PLD"] = "a-knights-test", ["DRK"] = "blade-of-darkness", ["BST"] = "path-of-the-beastmaster", ["BRD"] = "path-of-the-bard", ["RNG"] = "the-fanged-one", ["SAM"] = "forge-your-destiny", ["NIN"] = "ayame-and-kaede", ["DRG"] = "the-holy-crest", ["SMN"] = "i-can-hear-a-rainbow", ["BLU"] = "an-empty-vessel", ["COR"] = "luck-of-the-draw", ["PUP"] = "no-strings-attached", ["DNC"] = "lakeside-minuet", ["SCH"] = "a-little-knowledge", ["GEO"] = "dances-with-luopans", ["RUN"] = "children-of-the-rune"}
local SUPPORT_QUESTS = {"the-old-lady", "elder-memories"}
local LIMITS = {{55, "in-defiant-challenge"}, {60, "atop-the-highest-mountains"}, {65, "whence-blows-the-wind"}, {70, "riding-on-the-clouds"}, {75, "shattering-stars"}, {80, "new-worlds-await"}, {85, "expanding-horizons"}, {90, "beyond-the-stars"}, {95, "dormant-powers-dislodged"}, {99, "beyond-infinity"}}
local BREAKERS = {{606, "Merit Points", "Limit breaker", "From the Nomad Moogle in Ru'Lude Gardens, at level 75."}, {2544, "Job Points", "Job breaker", "From the same Nomad Moogle, at level 99, after the Limit breaker."}, {3262, "Master Levels", "Master breaker", "From the same Nomad Moogle, at level 99 with the job mastered (2100 job points)."}}
local WEAPON_SKILLS = {{"Asuran Fists", "the-walls-of-your-mind", "Hand-to-Hand", 250}, {"Evisceration", "cloak-and-dagger", "Dagger", 230}, {"Savage Blade", "old-wounds", "Sword", 240}, {"Ground Strike", "inheritance", "Great Sword", 250}, {"Decimation", "axe-the-competition", "Axe", 240}, {"Steel Cyclone", "the-weight-of-your-limits", "Great Axe", 240}, {"Spiral Hell", "souls-in-shadow", "Scythe", 240}, {"Impulse Drive", "methods-create-madness", "Polearm", 240}, {"Blade: Ku", "bugi-soden", "Katana", 250}, {"Tachi: Kasha", "the-potential-within", "Great Katana", 250}, {"Black Halo", "orastery-woes", "Club", 230}, {"Retribution", "blood-and-glory", "Staff", 230}, {"Empyreal Arrow", "from-saplings-grow", "Archery", 250}, {"Detonator", "shoot-first-ask-questions-later", "Marksmanship", 250}}
local MOUNT_QUESTS = {["Raptor companion"] = "full-speed-ahead"}
local TEMPORARY_MAPS = {["map of arrapago remnants"] = true, ["map of bhaflau remnants"] = true, ["map of cirdas caverns [u]"] = true, ["map of everbloom hollow"] = true, ["map of ghoyu's reverie"] = true, ["map of ilrusi atoll"] = true, ["map of lebros cavern"] = true, ["map of leujaoam sanctum"] = true, ["map of outer ra'kaznar [u]"] = true, ["map of periqia"] = true, ["map of rala waterways [u]"] = true, ["map of ruhotz silvermines"] = true, ["map of silver sea remnants"] = true, ["map of the training grounds"] = true, ["map of yorcia weald [u]"] = true, ["map of zhayolm remnants"] = true}
local SPELL_KINDS = {{"WhiteMagic", "White magic"}, {"BlackMagic", "Black magic"}, {"BardSong", "Songs"}, {"Ninjutsu", "Ninjutsu"}, {"SummonerPact", "Avatars and spirits"}, {"BlueMagic", "Blue magic"}, {"Geomancy", "Geomancy"}}

local TOP_LEVEL = 99

local function plain(text) return (text:lower():gsub('[^a-z0-9]', '')) end

-- BG Wiki jumps to the page of that name, or else lists what it found. For names that may have no page.
local function search(words)
    return 'https://www.bg-wiki.com/ffxi/Special:Search?search=' ..
        words:gsub('[^%w%-_.~]', function(c) return ('%%%02X'):format(c:byte()) end)
end

local function row(name, done, note, need, items, quest, wiki)
    return {name = name, done = done, note = note or '', need = not done and need or '', items = not done and items or {},
            quest = not done and quest or nil, wiki = wiki}
end

-- counted false for a list without done and missing, such as craft levels.
local function section(id, name, rows, note, counted)
    return {id = id, name = name, rows = rows, note = note, counted = counted ~= false}
end

-- What is known about the character, and the lookups the sections share. who: {res, progress, player, spells, bags,
-- masters}, see upgrades.page.
local function finished(who, id)
    local quest = story.by_id[id]
    if quest.mission then
        local done = story.completed(quest, who.progress)
        if done or story.active(quest, who.progress) ~= nil then return done end
        return nil
    end
    return story.has_bit(who.progress.quests, quest.done_log, quest.done_bit)
end

-- The quest to do now on the way to this one: the first of those it requires that is not finished.
local function next_quest(who, id)
    for _, need in ipairs(story.by_id[id].requires or {}) do
        local quest = story.by_id[need]
        if quest and quest.done_bit and finished(who, need) == false then return next_quest(who, need) end
    end
    return id
end

-- A row whose next step is this quest or, when first, one that it requires. Not first: the chain is already known.
local function quest_row(who, name, done, id, note, need, items, wiki, first)
    local now = first == false and id or next_quest(who, id)
    local quest = story.by_id[now]
    local said = 'Quest: ' .. quest.name .. (quest.name:find('[!?.]$') and '' or '.')
    return row(name, done, note, need and need ~= '' and said .. ' ' .. need or said, now == id and items or {}, now, wiki or quest.url)
end

local item_ids, items_of
local named, named_of      -- item name to every id of it

-- {item name, whether it is in the inventory}
local function carried(who, names)
    if items_of ~= who.res then        -- thousands of items: named once
        items_of, item_ids = who.res, {}
        for id, item in pairs(who.res.items) do
            for _, key in ipairs({'en', 'enl'}) do
                local word = plain(item[key] or '')
                item_ids[word] = item_ids[word] or id
            end
        end
    end
    local out = {}
    for index, name in ipairs(names) do
        local id = item_ids[plain(ALIASES[name] or name)] or item_ids[plain(name)]
        out[index] = {name, (who.progress.items[id] or 0) > 0}
    end
    return out
end

-- Slots of a bag, 0 when the character doesn't have it, nil when unknown.
local function size(who, bag) return who.bags and (who.bags[bag] or 0) end

local function count(list, value)
    local found = 0
    for index = 1, list.n do
        if list[index] == value then found = found + 1 end
    end
    return found
end

-- Whether each of these quests is finished: a list with n, so unknown ones count too.
local function each(who, ids)
    local out = {n = #ids}
    for index, id in ipairs(ids) do out[index] = finished(who, id) end
    return out
end

local function unknown(list)
    for index = 1, list.n do
        if list[index] == nil then return true end
    end
    return false
end

local function storage(who)
    local rows, inventory = {}, size(who, 'inventory')
    local ids = {}
    for index, part in ipairs(GOBBIEBAG) do ids[index] = 'the-gobbiebag-part-' .. part[1] end
    local done = each(who, ids)
    -- The size says it best: a Goblin Stew also does a part.
    local parts
    if inventory and inventory > 0 then parts = math.min(10, math.max(0, math.floor((inventory - 30) / 5)))
    elseif not unknown(done) then parts = count(done, true) end
    if not parts then
        rows[#rows + 1] = row('Gobbiebag', nil, nil, nil, nil, nil, links.url('Inventory 101'))
    else
        local part = GOBBIEBAG[math.min(parts, 9) + 1]
        rows[#rows + 1] = quest_row(who, 'Gobbiebag', parts == 10, 'the-gobbiebag-part-' .. part[1], ('%d of 80 slots'):format(30 + 5 * parts),
                                    'Give Bluffnix these, or a Goblin Stew 880 (150,000 gil).', carried(who, part[2]), nil, false)
    end

    ids = {}
    for index, safe in ipairs(MOG_SAFE) do ids[index] = safe[1] end
    done = each(who, ids)
    local safe, steps = size(who, 'safe'), nil       -- not always sent outside the Mog House
    if safe and safe > 0 then steps = math.min(3, math.max(0, math.floor((safe - 50) / 10)))
    elseif not unknown(done) then steps = count(done, true) end
    if not steps then
        rows[#rows + 1] = row('Mog Safe', nil, nil, nil, nil, nil, links.url('Inventory 101'))
    else
        local next_one = MOG_SAFE[math.min(steps, 2) + 1]
        rows[#rows + 1] = quest_row(who, 'Mog Safe', steps == 3, next_one[1], ('%d of 80 slots'):format(50 + 10 * steps),
                                    'The bed goes in your house.', carried(who, next_one[2]), nil, false)
    end

    ids = {}
    for index, flower in ipairs(SECOND_FLOOR) do ids[index] = flower[1] end
    done = each(who, ids)
    if unknown(done) then
        rows[#rows + 1] = row('Mog Safe 2', nil, nil, nil, nil, nil, links.url('Mog Safe 2'))
    else
        local left, flowers = {}, {}
        for index, flower in ipairs(SECOND_FLOOR) do
            if not done[index] then left[#left + 1], flowers[#flowers + 1] = flower, flower[2] end
        end
        rows[#rows + 1] = quest_row(who, 'Mog Safe 2', not left[1], (left[1] or SECOND_FLOOR[1])[1], ('%d of 3 flower quests'):format(3 - #left),
                                    'All three open the second floor of your Mog House.', carried(who, flowers))
    end

    local sack, wiki = size(who, 'sack'), links.url('Inventory 101')
    if not sack then
        rows[#rows + 1] = row('Mog Sack', nil, nil, nil, nil, nil, wiki)
    elseif sack == 0 then
        rows[#rows + 1] = row('Mog Sack', false, '', 'Buy it from any Artisan Moogle for 9,980 gil.', nil, nil, wiki)
    else
        local small = (inventory or 0) > 0 and sack < inventory
        rows[#rows + 1] = row('Mog Sack', not small, sack .. ' slots', 'Talk to an Artisan Moogle: the upgrade is free.', nil, nil, wiki)
    end

    local mission, locker = finished(who, 'immortal-sentries'), size(who, 'locker')
    wiki = links.url('Mog Locker')
    if locker == 80 then
        rows[#rows + 1] = row('Mog Locker', true, '80 slots', nil, nil, nil, wiki)
    elseif mission == false and (locker or 0) == 0 then
        rows[#rows + 1] = quest_row(who, 'Mog Locker', false, 'immortal-sentries', '', 'Then talk to Fubruhn in Aht Urhgan Whitegate.', nil, wiki)
    elseif mission == nil and (locker or 0) == 0 or not locker then
        rows[#rows + 1] = row('Mog Locker', nil, nil, nil, nil, nil, wiki)
    else
        local need = LOCKER[locker] and ('Give Fubruhn %s for 10 more slots.'):format(LOCKER[locker])
            or 'Lease it from Fubruhn with an Imperial Bronze Piece. Its size shows only while the lease runs.'
        rows[#rows + 1] = row('Mog Locker', false, locker > 0 and locker .. ' of 80 slots' or '', need, nil, nil, wiki)
    end
    return section('storage', 'Storage', rows, 'Mog Satchel and Mog Wardrobes 3 to 8 are left out: they need two-factor login or payment.')
end

local function sorted_ids(list)
    local ids = {}
    for id in pairs(list or {}) do
        if type(id) == 'number' then ids[#ids + 1] = id end
    end
    table.sort(ids)
    return ids
end

local function job_level(who, short) return who.levels and who.levels[plain(short)] end

local function jobs(who)
    local rows = {}
    for _, id in ipairs(sorted_ids(who.res.jobs)) do
        local job = who.res.jobs[id]
        local quest = JOB_QUESTS[job.ens]
        if quest then
            local level = job_level(who, job.ens)
            local have
            if level then have = level > 0 end
            rows[#rows + 1] = quest_row(who, job.en, have, quest, '', 'Unlocking a job needs level 30 on another one.', nil, links.url(job.en))
        end
    end
    local support = each(who, SUPPORT_QUESTS)
    local have = false
    if who.player.sub_job_id or support[1] or support[2] then have = true
    elseif unknown(support) then have = nil end
    table.insert(rows, 1, quest_row(who, 'Support job', have, SUPPORT_QUESTS[1], '', 'Elder Memories does the same.', nil, links.url('Support Job')))

    local top = 0
    for _, level in pairs(who.levels or {}) do top = math.max(top, level) end
    local ids = {}
    for index, limit in ipairs(LIMITS) do ids[index] = limit[2] end
    local done, cap = each(who, ids), 50
    for index, limit in ipairs(LIMITS) do
        -- A job past a cap proves the break, also when the log is missing.
        if done[index] or top > limit[1] - 5 and top > 50 then cap = math.max(cap, limit[1]) end
    end
    local after
    for _, limit in ipairs(LIMITS) do
        if limit[1] > cap then after = limit break end
    end
    if after and unknown(done) then
        rows[#rows + 1] = row('Level cap', nil, nil, nil, nil, nil, links.url('Level Cap'))
    else
        local limit = after or LIMITS[#LIMITS]
        rows[#rows + 1] = quest_row(who, 'Level cap', not after, limit[2], 'Level ' .. cap, ('Raises the cap to %d.'):format(limit[1]),
                                    nil, nil, false)
    end
    for _, breaker in ipairs(BREAKERS) do
        rows[#rows + 1] = row(breaker[2], who.progress.key_items[breaker[1]] == true, '',
                              ('Key item: %s. %s'):format(breaker[3], breaker[4]), nil, nil, links.url(breaker[2]))
    end
    return section('jobs', 'Jobs', rows)
end

local function weapon_skills(who)
    local rows = {}
    for _, skill in ipairs(WEAPON_SKILLS) do
        local name, quest, kind, needed = skill[1], skill[2], skill[3], skill[4]
        local have = who.skills[plain(kind)]
        rows[#rows + 1] = quest_row(who, name, finished(who, quest), quest, ('%s %d%s'):format(kind, needed, have and ', yours ' .. have or ''),
                                    'Also needs level 71.', nil, links.url(name))
    end
    return section('weaponskills', 'Weapon skills', rows,
                   'Only those from quests, one quest at a time. Merit, relic, mythic and other weapon skills are not listed.')
end

-- BG Wiki's gear sets for the main job once it is level 99, with which pieces are in any bag.
local function gear_sets(who)
    local job = who.player.main_job_id and who.res.jobs[who.player.main_job_id]
    if not job or (job_level(who, job.ens) or 0) < TOP_LEVEL then return nil end
    local found = db.wiki('gear_' .. job.ens)
    if not found then return nil end
    if named_of ~= who.res then      -- every id of a name: each stage of a weapon has its own
        named_of, named = who.res, {}
        for id, item in pairs(who.res.items) do
            for _, key in ipairs({'en', 'enl'}) do
                local word = plain(item[key] or '')
                named[word] = named[word] or {}
                table.insert(named[word], id)
            end
        end
    end
    local rows = {}
    for _, set in ipairs(found.sets) do
        local name, variant, note, items = set[1], set[2], set[3], set[4]
        local owned, have = {}, 0
        for index, item in ipairs(items) do
            -- What is in brackets, a weapon's stage or a cape's augment, is not part of the item's name.
            local there = false
            for _, id in ipairs(named[plain((item:gsub(' %(.*%)$', '')))] or {}) do
                if who.stored[id] then there = true break end
            end
            owned[index] = {item, there}
            if there then have = have + 1 end
        end
        local one = row(variant ~= '' and name .. ', ' .. variant or name, false, ('%d of %d'):format(have, #items), note, owned,
                        nil, links.url(found.page))
        one.gear, one.from = true, found.from
        rows[#rows + 1] = one
    end
    return section('gear', 'Gear sets: ' .. job.en, rows, "The item level 119 sets BG Wiki's contributors calculated for "
                   .. "the most damage, not for staying alive. Ticked: you have an item of that name in some bag; its augments "
                   .. "and stage are not checked. Change your main job to see another job's sets.", false)
end

-- Combat and magic skills of the job and support job that are below their cap. nil when unknown.
local function skill_caps(who)
    local player = who.player
    local main, sub = player.main_job_id, player.sub_job_id
    if not main or not next(who.skills) then return nil end
    local tables = db.read('skills')
    if not tables then return nil end
    local rows = {}
    for _, id in ipairs(sorted_ids(who.res.skills)) do
        local skill = who.res.skills[id]
        local ranks, cap = tables.ranks[skill.en], nil
        for _, job in ipairs(ranks and {{main, player.main_job_level}, sub and {sub, player.sub_job_level}} or {}) do
            local rank = ranks[who.res.jobs[job[1]] and who.res.jobs[job[1]].ens]
            local level = math.min(job[2] or 0, TOP_LEVEL)
            if rank and level > 0 then
                local top = tables.caps[rank][level] + (job[1] == main and who.master or 0)
                cap = math.max(cap or 0, top)
            end
        end
        if cap then
            local key = plain(skill.en)
            cap = cap + 2 * (who.merits[key] or who.merits[(key:gsub('magic$', ''))] or 0)
            local value = who.skills[key] or 0
            rows[#rows + 1] = row(skill.en, value >= cap, ('%d of %d'):format(value, cap), '', nil, nil, search(skill.en .. ' Skill'))
        end
    end
    local names = who.res.jobs[main].en .. (sub and who.res.jobs[sub] and ' and ' .. who.res.jobs[sub].en or '')
    return section('skills', 'Skills', rows, ('Caps for %s at the current level, with merits and master levels.'):format(names))
end

-- The character's jobs that can learn a spell now. A number over 99 is job points spent.
local function spell_jobs(who, levels)
    local out = {}
    for _, job in ipairs(sorted_ids(levels)) do
        local level = levels[job]
        local short = who.res.jobs[job] and who.res.jobs[job].ens or ''
        local mine = job_level(who, short) or 0
        local spent = who.spent[plain(short)] or 0
        if level <= TOP_LEVEL and mine >= level then out[#out + 1] = short .. ' ' .. level
        elseif level > TOP_LEVEL and mine >= TOP_LEVEL and spent >= level then out[#out + 1] = short .. ' ' .. level .. ' JP' end
    end
    return table.concat(out, ', ')
end

-- One section per kind of magic.
local function spells(who)
    local out = {}
    if not (who.spells and who.levels) then return out end
    local ids = sorted_ids(who.res.spells)
    for _, kind in ipairs(SPELL_KINDS) do
        local rows = {}
        for _, id in ipairs(ids) do
            local spell = who.res.spells[id]
            if spell.type == kind[1] and not spell.unlearnable then
                local can = spell_jobs(who, spell.levels or {})
                if can ~= '' or who.spells[id] then
                    local found = row(spell.en, who.spells[id] == true, can, '', nil, nil, links.url(spell.en))
                    local low
                    for _, level in pairs(spell.levels or {}) do low = math.min(low or level, level) end
                    found.order = low or 0
                    rows[#rows + 1] = found
                end
            end
        end
        table.sort(rows, function(a, b)
            if a.order ~= b.order then return a.order < b.order end
            return a.name < b.name
        end)
        if rows[1] then out[#out + 1] = section('spells-' .. kind[1], kind[2], rows) end
    end
    return out
end

local function trusts(who)
    local rows = {}
    if who.spells then
        for _, id in ipairs(sorted_ids(who.res.spells)) do
            local spell = who.res.spells[id]
            if spell.type == 'Trust' and not spell.unlearnable and (who.spells[id] or not spell.en:find('%(UC%)$')) then
                rows[#rows + 1] = row(spell.en, who.spells[id] == true, '', '', nil, nil, search('Cipher: ' .. spell.en))
            end
        end
    end
    table.sort(rows, function(a, b) return a.name < b.name end)
    return section('trusts', 'Trusts', rows, 'Missing Unity leaders are left out: you can have only the one of your Unity.')
end

local function key_item_rows(who, category)
    local out = {}
    for _, id in ipairs(sorted_ids(who.res.key_items or {})) do
        local item = who.res.key_items[id]
        if item.category == category then
            local name = item.en:gsub('\226\153\170', '')
            out[#out + 1] = {who.progress.key_items[id] == true, name:sub(1, 1):upper() .. name:sub(2)}
        end
    end
    return out
end

local function mounts(who)
    local rows = {}
    for _, found in ipairs(key_item_rows(who, 'Mounts')) do
        local done, name = found[1], found[2]
        rows[#rows + 1] = MOUNT_QUESTS[name] and quest_row(who, name, done, MOUNT_QUESTS[name])
            or row(name, done, '', '', nil, nil, search(name))
    end
    return section('mounts', 'Mounts', rows)
end

local map_sources      -- guide.db's maps: {zone, spot, note = price or how} of each map, by its name

local function maps(who)
    map_sources = map_sources or db.read('maps') or {}
    local rows = {}
    for _, found in ipairs(key_item_rows(who, 'Magical Maps')) do
        if not TEMPORARY_MAPS[found[2]:lower()] then
            rows[#rows + 1] = row(found[2], found[1], '', '', nil, nil, links.url(found[2]))
            if not found[1] then rows[#rows].places = map_sources[found[2]:lower()] end
        end
    end
    return section('maps', 'Maps', rows, 'Click a map for the way to the quickest one to get it from.')
end

local function crafts(who)
    local rows = {}
    for _, id in ipairs(sorted_ids(who.res.skills)) do
        local skill = who.res.skills[id]
        local level = who.skills[plain(skill.en)]
        if skill.category == 'Synthesis' and level then
            rows[#rows + 1] = row(skill.en, nil, 'level ' .. level, '', nil, nil, search(skill.en))
        end
    end
    return section('crafts', 'Craft levels', rows, nil, false)
end

local function keyed(values)
    local out = {}
    for name, value in pairs(values or {}) do out[plain(name)] = value end
    return out
end

local uses                -- bg-wiki/words.db's uses: what asks for each item, by its name

-- (unfinished quests and missions, upgrades) that ask for an item, and the first of those quests the guide has.
local function wanting(who, item)
    local found = item and (uses[plain(item.en or '')] or uses[plain(item.enl or '')])
    local asked, upgraded, quest = {}, {}, nil
    for _, use in ipairs(found or {}) do
        local asks = type(use[2]) == 'string' and story.by_id[use[2]]
        if use[2] == true then
            upgraded[#upgraded + 1] = use[1]
        elseif not (asks and story.completed(asks, who.progress)) then
            asked[#asked + 1] = use[1]
            quest = quest or asks and use[2]
        end
    end
    return asked, upgraded, quest
end

-- What you have that an unfinished quest or mission, or an upgrade, asks for, so you don't sell it or throw it
-- away. Two sections; an item both ask for is in both. who.places leaves out the inventory or the storage (every
-- other bag) when false.
local function keeping(who)
    if uses == nil then uses = db.wiki('uses') or false end
    if not uses then return {} end
    local quests, others = {}, {}
    local shown = who.places or {}
    for _, id in ipairs(sorted_ids(who.stored)) do
        local held = {}
        for _, place in ipairs(who.stored[id]) do
            if shown[place[1] == 'inventory' and 'inventory' or 'storage'] ~= false then held[#held + 1] = place end
        end
        local item = held[1] and who.res.items[id]
        local asked, upgraded, quest = wanting(who, item)
        local function add(rows, wanted, open)
            if not wanted[1] then return end
            local total, places = 0, {}
            for _, place in ipairs(held) do
                total, places[#places + 1] = total + place[2], place[1]
            end
            table.sort(wanted)
            local more = #wanted > 4 and (' and %d more'):format(#wanted - 4) or ''
            local need = ('For %s%s. In %s.'):format(table.concat(wanted, ', ', 1, math.min(#wanted, 4)), more,
                                                    table.concat(places, ', '))
            rows[#rows + 1] = row(item.en, false, 'x' .. total, need, nil, open, links.url(item.enl or item.en))
        end
        add(quests, asked, quest)
        add(others, upgraded)
    end
    local function by_name(a, b) return a.name < b.name end
    table.sort(quests, by_name)
    table.sort(others, by_name)
    return {section('keep', "Don't sell: quests and missions", quests, 'What you have that an unfinished quest or '
                    .. 'mission asks for. A finished one no longer counts, also one you can repeat.', false),
            section('keep-upgrades', "Don't sell: upgrades", others, 'What you have that an upgrade asks for, whether '
                    .. 'you still want that upgrade or not. Crafting is not looked at.', false)}
end

-- The bags anything can be put in, besides the inventory. Wardrobes take gear only, and temporary items stay put.
local STORAGE = {'Mog Satchel', 'Mog Sack', 'Mog Case', 'Mog Safe', 'Mog Safe 2', 'Storage', 'Mog Locker'}

-- Which storage bag to put every item in the Don't sell lists in, as a line for the page, nil when there is nothing to
-- say. game: {res, progress, slots}; slots: every bag as {name, size, items = {item id of each slot}}. The one with the
-- least else in it that has room for them all.
function upgrades.gather(game)
    story.list()
    if uses == nil then uses = db.wiki('uses') or false end
    if not uses or not game.slots then return end
    local known = {}
    local function kept(id)
        if known[id] == nil then
            local asked, upgraded = wanting(game, game.res.items[id])
            known[id] = asked[1] ~= nil or upgraded[1] ~= nil
        end
        return known[id]
    end
    local bags, loose, wardrobe = {}, 0, false
    for _, bag in ipairs(game.slots) do
        local inside = 0
        for _, id in ipairs(bag.items) do
            if kept(id) then inside = inside + 1 end
        end
        bags[bag.name] = {name = bag.name, inside = inside, others = #bag.items - inside, free = bag.size - #bag.items}
        if bag.name == 'inventory' then loose = loose + inside end
        if bag.name:find('^Wardrobe') and inside > 0 then wardrobe = true end
    end
    local stores = {}
    for _, name in ipairs(STORAGE) do
        if bags[name] then
            stores[#stores + 1] = bags[name]
            loose = loose + bags[name].inside
        end
    end
    if loose == 0 or not stores[1] then return end
    local best, most
    for _, bag in ipairs(stores) do
        local moves = loose - bag.inside
        if not most or bag.free > most.free then most = bag end
        if bag.free >= moves and (not best or bag.others < best.others
                                  or bag.others == best.others and moves < loose - best.inside) then
            best = bag
        end
    end
    if not best then
        local room = most.free > 0 and ('The %s has the most room: %d free.'):format(most.name, most.free) or 'They are all full.'
        return "No storage bag has room for everything in the Don't sell lists. " .. room
    end
    local moves = loose - best.inside
    local stay = wardrobe and ' Gear in your wardrobes can stay there.' or ''
    if moves == 0 then return ("Everything in the Don't sell lists is in the %s.%s"):format(best.name, stay) end
    local holds = best.others == 0 and 'nothing else' or ('%d other item%s'):format(best.others, best.others > 1 and 's' or '')
    return ("Keep what's in the Don't sell lists in one bag: move %d item%s to the %s, which has %s in it.%s")
        :format(moves, moves > 1 and 's' or '', best.name, holds, stay)
end

-- The sections of the page. game: {res, folder, progress, player, spells, bags, masters, master, stored, places}: bags are the
-- slots of inventory, safe, sack and locker by name, nil while zoning; stored is what is in all bags, by item id.
function upgrades.sections(game)
    story.list()
    local who = {}
    for key, value in pairs(game) do who[key] = value end
    who.levels = who.player.jobs and keyed(who.player.jobs)
    who.skills, who.merits = keyed(who.player.skills), keyed(who.player.merits)
    who.spent = {}
    for job, value in pairs(who.player.job_points or {}) do who.spent[plain(job)] = value.jp_spent or 0 end
    who.master = who.master or 0
    local out = {}
    local function add(found)
        if found and found.rows[1] then out[#out + 1] = found end
    end
    for _, found in ipairs(keeping(who)) do add(found) end
    add(storage(who))
    add(jobs(who))
    add(gear_sets(who))
    add(weapon_skills(who))
    add(skill_caps(who))
    for _, found in ipairs(spells(who)) do add(found) end
    add(trusts(who))
    add(mounts(who))
    add(maps(who))
    add(crafts(who))
    return out
end

return upgrades

-- The pages of quest-compass's window (ui/index.html and ui/app.js), each as a list of rows for ui.list.
-- app holds what they need: memory, view, res, go(page), open(quest), changed(), redraw().
local ui = require('lib/ui')
local story = require('lib/story')
local clock = require('lib/clock')

local pages = {}

local function head(text) return {text = text, size = 12} end
local function note(text) return {text = text, color = 'mute', size = 9} end
local function gap() return {text = '', size = 4} end

local function number(value)
    local text = tostring(value)
    repeat
        local n
        text, n = text:gsub('^(-?%d+)(%d%d%d)', '%1,%2')
    until n == 0
    return text
end

local function entry(app, list, id)
    local found = app.res and app.res[list] and app.res[list][id]
    return found and found.en
end

local function zone_name(app, id)
    return entry(app, 'zones', id) or 'zone ' .. id
end
pages.zone_name = zone_name

local function named(app, text)
    return (text:gsub('{(%d+)}', function(id) return zone_name(app, tonumber(id)) end))
end

local function plain(key)
    return key:lower():gsub('[^a-z0-9]', '')
end

-- A part that folds open and shut.
local function fold(app, key, text, right, rows, content, open_by_default)
    local open = app.view.open[key]
    if open == nil then open = open_by_default or false end
    local function toggle()
        app.view.open[key] = not open
        app.redraw()
    end
    rows[#rows + 1] = {text = (open and '- ' or '+ ') .. text, right = right, back = 'panel', call = toggle}
    if open then content() end
end

local function add(rows, ...)
    for _, row in ipairs({...}) do rows[#rows + 1] = row end
end

-- The quest under the map: the step, the picker, the steps and their ticks (#todo and #quest).
function pages.quest(app)
    local rows, memory, view = {}, app.memory, app.view
    local quest = story.current(memory)
    local details = quest and story.details(quest)
    if not details then return {note('The quest data is missing.')} end
    local current = story.steps_done(quest, memory)
    local peek = view.peek and view.peek < #details.steps and view.peek ~= current and view.peek or nil
    local shown = peek or current
    local step = details.steps[shown + 1]

    if peek then
        add(rows, {text = ('Reading step %d of %d. Your progress stays as it is.'):format(peek + 1, #details.steps), color = 'me',
                   back = 'panel', buttons = {
            {'Continue from here', function() memory.ticks[quest.id], view.peek = peek, nil app.changed() end},
            {'Back', function() view.peek = nil app.redraw() end}}})
    end
    if step then
        if step.zone and step.zone ~= app.zone then
            add(rows, {text = 'Go to ' .. zone_name(app, step.zone) .. '. Routes are not in the add-on yet.', color = 'me'})
        end
        if step.wait then add(rows, {text = 'Needs a new ' .. (step.wait == 'game' and 'game day' or 'real day') .. '.', color = 'claim', back = 'panel'}) end
        local words = story.words(quest)
        local quoted = words and words.steps[shown + 1] or ''
        if step.text ~= '' and not (memory.wording == 'wiki' and quoted ~= '') then
            add(rows, {text = step.text, color = 'mute'})
        elseif quoted ~= '' then
            for line in quoted:gmatch('[^\n]+') do
                -- The wiki's indents are em spaces, its bullets dots.
                add(rows, {text = line:gsub('\226\128\131', '   '), back = 'panel', tight = true})
            end
            rows[#rows].tight = nil
            add(rows, {text = ('From BG Wiki: %s, CC BY-NC-SA 3.0.%s'):format(words.page, words.changed and ' Changed: ' .. words.changed .. '.' or ' Not changed.'),
                       color = 'mute', size = 9, call = function() app.open_url(words.url) end})
        else
            add(rows, note('No text for this step.'))
        end
        for _, bring in ipairs(details.bring) do
            if current <= bring['until'] then
                local held = app.count_item(bring.item)
                add(rows, {text = 'Bring: ' .. bring.name, right = held > 0 and held .. ' in your inventory' or 'not in your inventory',
                           right_color = held > 0 and 'ok' or 'mute'})
            end
        end
    else
        add(rows, head('Quest complete'), {text = details.finished, color = 'mute'})
    end

    add(rows, gap(), {text = 'Show: ' .. (memory.quest and 'your choice' or 'next in the story'), color = 'mute',
                      buttons = {{'Choose', function() app.go('choose') end}}})
    add(rows, head(quest.label .. ': ' .. quest.name))
    for index, item in ipairs(details.steps) do
        local done, now = index <= current, index == current + 1
        add(rows, {text = ('%s. %s'):format(done and 'x' or tostring(index), item.title), color = done and 'mute' or now and 'ink' or 'mute',
                   back = (peek == index - 1 and 'line') or (now and 'raise') or nil,
                   call = function()
                       view.peek = view.peek ~= index - 1 and index - 1 or nil
                       view.scroll.quest = 0
                       app.redraw()
                   end})
    end
    local buttons = {}
    if current > 0 then
        buttons[#buttons + 1] = {'Undo tick', function() memory.ticks[quest.id] = current - 1 app.changed() end}
    end
    if current < quest.steps and not peek then
        buttons[#buttons + 1] = {'Tick this step', function()
            memory.ticks[quest.id] = current + 1
            view.scroll.quest = 0
            app.changed()
        end}
    end
    if #buttons > 0 then add(rows, {buttons = buttons}) end
    add(rows, note(details.about), {text = 'Open BG Wiki', color = 'me', call = function() app.open_url(quest.url) end})
    local nation = quest.exp == 'original' and 'nation' or quest.exp == 'wotg' and 'campaign'
    if nation then
        local buttons = {}
        for _, choice in ipairs({{'sandoria', "San d'Oria"}, {'bastok', 'Bastok'}, {'windurst', 'Windurst'}}) do
            buttons[#buttons + 1] = {choice[2], function()
                memory[nation], memory.quest, view.peek = choice[1], nil, nil
                app.changed()
            end, (memory[nation] or 'bastok') == choice[1]}
        end
        add(rows, {text = 'Nation', buttons = buttons})
    end
    add(rows, note('The add-on does not read your quest logs yet: tick steps yourself.'))
    return rows
end

function pages.choose(app)
    local memory = app.memory
    local quest = story.current(memory)
    local rows = {{text = 'Next in the story', back = 'panel', call = function() app.open(nil) end}}
    for _, other in ipairs(story.list()) do
        if other.exp == quest.exp and story.mine(other, memory) then
            add(rows, {text = (story.done(other, memory) and 'x ' or '') .. other.label .. ': ' .. other.name,
                       color = other.id == quest.id and 'go' or story.done(other, memory) and 'mute' or 'ink',
                       call = function() app.open(other.id) end})
        end
    end
    return rows, 'Show'
end

function pages.find(app)
    local words = (app.view.find or ''):lower()
    local rows = {note('Type //qcm find <part of a name>. It searches quests and missions; zones, monsters and NPCs are not in yet.')}
    if words == '' then return rows, 'Search' end
    for _, quest in ipairs(story.list()) do
        if (quest.label .. ' ' .. quest.name):lower():find(words, 1, true) then
            add(rows, {text = quest.name .. ' (' .. quest.label .. ')', call = function() app.open(quest.id) end})
            if #rows > 100 then break end
        end
    end
    if #rows == 1 then add(rows, note('Nothing found.')) end
    return rows, 'Search'
end

function pages.expansions(app)
    local memory, rows = app.memory, {}
    local on = story.current(memory).exp
    local function choose(id)
        memory.expansion, memory.quest, app.view.peek = id, nil, nil
        app.changed()
        app.go('quest')
    end
    add(rows, {text = 'The whole story', color = memory.expansion and 'ink' or 'go', call = function() choose(nil) end})
    for _, expansion in ipairs(story.ports().expansions) do
        local done, total = 0, 0
        for _, quest in ipairs(story.list()) do
            if quest.exp == expansion.id and story.mine(quest, memory) then
                total = total + 1
                if story.done(quest, memory) then done = done + 1 end
            end
        end
        add(rows, {text = expansion.name, right = done .. '/' .. total, color = expansion.id == on and 'go' or 'ink', back = 'panel',
                   call = function() choose(expansion.id) end}, gap())
    end
    return rows, 'Expansions'
end

function pages.ports(app)
    local memory, data, rows = app.memory, story.ports(), {}
    local marks = memory.marks
    add(rows, note('Your own marks. The add-on does not read your teleporters from the game yet.'))
    add(rows, {text = 'Fastest missing teleports route', buttons = {{'Open', function() app.go('tour') end}}})
    local warp = 'Not set'
    for _, home in ipairs(data.homes) do
        if home.id == memory.warp then warp = named(app, home.name) end
    end
    add(rows, {text = 'Warp takes me to: ' .. warp, buttons = {{'Change', function() app.go('warp') end}}})
    for _, group in ipairs(data.groups) do
        local have, open = 0, 0
        for _, row in ipairs(group.rows) do
            if marks[row.id] then have = have + 1 elseif marks[row.id] == nil then open = open + 1 end
        end
        fold(app, 'ports ' .. group.kind, group.name, ('%d of %d%s'):format(have, #group.rows, open > 0 and ', ' .. open .. ' not marked' or ''), rows, function()
            add(rows, note(group.about))
            local function all(value)
                return function()
                    for _, row in ipairs(group.rows) do marks[row.id] = value end
                    app.changed()
                end
            end
            if #group.rows > 1 then add(rows, {buttons = {{'Have all', all(true)}, {'Have none', all(false)}, {'Clear marks', all(nil)}}}) end
            local sorted = {}
            for _, row in ipairs(group.rows) do sorted[#sorted + 1] = {named(app, row.name), row.id} end
            table.sort(sorted, function(a, b) return a[1] < b[1] end)
            for _, row in ipairs(sorted) do
                local name, id = row[1], row[2]
                local function mark(value)
                    return function()
                        if marks[id] == value then marks[id] = nil else marks[id] = value end
                        app.changed()
                    end
                end
                add(rows, {text = name, indent = 10, buttons = {{'Have', mark(true), marks[id] == true}, {"Don't have", mark(false), marks[id] == false}}})
            end
        end)
    end
    return rows, 'My teleporters'
end

function pages.warp(app)
    local function choose(id)
        return function()
            app.memory.warp = id
            app.changed()
            app.go('ports')
        end
    end
    local rows = {{text = 'Not set', call = choose(nil)}}
    local homes = {}
    for _, home in ipairs(story.ports().homes) do homes[#homes + 1] = {named(app, home.name), home.id} end
    table.sort(homes, function(a, b) return a[1] < b[1] end)
    for _, home in ipairs(homes) do add(rows, {text = home[1], color = app.memory.warp == home[2] and 'go' or 'ink', call = choose(home[2])}) end
    return rows, 'Warp takes me to'
end

function pages.tour()
    return {
        {text = 'The quickest order to claim the teleporters you do not have yet.', color = 'mute'},
        {text = 'Not ported yet: it needs the travel times of Quest Compass (questcompass/travel.py).', color = 'claim'},
    }, 'Missing teleports route'
end

function pages.upgrades()
    return {
        {text = 'What your character can still get.', color = 'mute'},
        {text = 'Not ported yet (questcompass/upgrades.py).', color = 'claim'},
    }, 'Upgrades'
end

local GUIDES = {
    {'Levelling', {
        {'New Player Leveling Guide', 'New_Player_Leveling_Guide', 'From installing the game to level 99.'},
        {"Returning to Vana'diel", "Returning_to_Vana'diel", 'What changed, for players who come back after a long break.'},
        {'Fantastic EXPs and Where to Find Them', 'Fantastic_EXPs_and_Where_to_Find_Them', 'Where to get experience, capacity and exemplar points.'},
        {'Level Cap Playguide', 'Level_Cap_Playguide', 'Play the story in order, with old content near its old level cap.'}}},
    {'At level 99', {
        {'Fresh 99: 119 gear', 'Fresh_99/RoE_Intermediate_Quest/119_Gear_Guide', 'A fast way to item level 119 through Records of Eminence.'},
        {'Endgame Progression Guide', 'Endgame_Progression_Guide', 'What to do from your first minute at 99, mostly solo.'}}},
    {'Good to know', {
        {'Story-focused beginner guide', 'Beginner_story-focused_hermit_guide', 'For players who are here for the stories.'},
        {'Daily, weekly and monthly content', 'Daily,_Weekly,_and_Monthly_Content_Guide', 'What resets when.'},
        {'Inventory 101', 'Inventory_101', 'All the places you can keep your things.'},
        {'What to buy with login points', 'Monthly_Stop_Asking_What_to_Buy_with_Login_Points_Guide', "This month's rewards, and which are worth it."}}},
    {'More', {
        {'Job guides', 'Category:Job_Guides', 'Guides for each job.'},
        {'Craft guides', 'Category:Craft_Guides', 'Guides for crafting.'},
        {'All guides', 'Category:Guides', "BG Wiki's own list."}}},
}

function pages.guides(app)
    local rows = {note("Players' guides on BG Wiki. They open in your browser.")}
    for _, group in ipairs(GUIDES) do
        add(rows, gap(), head(group[1]))
        for _, guide in ipairs(group[2]) do
            add(rows, {text = guide[1], color = 'me', tight = true, call = function() app.open_url('https://www.bg-wiki.com/ffxi/' .. guide[2]) end}, note(guide[3]))
        end
    end
    return rows, 'Guides'
end

function pages.settings(app)
    local memory = app.memory
    local function wording(value)
        return function()
            memory.wording = value
            app.changed()
        end
    end
    return {
        {text = 'Step text', buttons = {{'Own', wording(nil), memory.wording ~= 'wiki'}, {"BG Wiki's words", wording('wiki'), memory.wording == 'wiki'}}},
        gap(),
        note('Not ported yet: a notification when a new day starts, and dangerous monsters on the map.'),
        note("Quest Compass's offline maps and game folder have no use here: the add-on runs inside the game."),
    }, 'Settings'
end

local function unseen()
    return {note('Nothing from the game yet. Log in first.')}
end

function pages.profile(app)
    local player = windower.ffxi.get_player()
    if not player then return unseen(), 'Character' end
    local rows = {head(player.name or '')}
    local items = windower.ffxi.get_items() or {}
    if items.gil then add(rows, {text = 'Gil', right = number(items.gil), right_color = 'ink'}) end
    add(rows, gap(), head('Jobs'))
    for id = 1, 22 do
        local job = app.res and app.res.jobs and app.res.jobs[id]
        local level = job and player.jobs and player.jobs[job.ens]
        if level and level > 0 then
            local now = player.main_job_id == id and ' (main)' or player.sub_job_id == id and ' (support)' or ''
            local points = player.job_points and player.job_points[job.ens:lower()]
            local spent = points and points.jp_spent and points.jp_spent > 0 and ', ' .. points.jp_spent .. ' JP spent' or ''
            add(rows, {text = job.en .. now, right = level .. spent, right_color = 'ink'})
        end
    end
    local have = {}
    for key, value in pairs(player.skills or {}) do have[plain(key)] = value end
    for _, group in ipairs({{'Combat', 'Combat skills'}, {'Magic', 'Magic skills'}, {'Synthesis', 'Craft skills'}, {'Puppet', 'Automaton skills'}}) do
        local found = {}
        for id, skill in pairs(app.res and app.res.skills or {}) do
            local value = skill.category == group[1] and have[plain(skill.en)]
            if value and value > 0 then found[#found + 1] = {id, skill.en, value} end
        end
        table.sort(found, function(a, b) return a[1] < b[1] end)
        if #found > 0 then
            fold(app, 'skills ' .. group[1], group[2], tostring(#found), rows, function()
                for _, skill in ipairs(found) do add(rows, {text = skill[2], right = tostring(skill[3]), indent = 10}) end
            end)
        end
    end
    local merits = {}
    for key, value in pairs(player.merits or {}) do
        if value > 0 then merits[#merits + 1] = {(key:gsub('_', ' '):gsub('^%l', string.upper)), value} end
    end
    table.sort(merits, function(a, b) return a[1] < b[1] end)
    if #merits > 0 then
        fold(app, 'merits', 'Merits', tostring(#merits), rows, function()
            for _, merit in ipairs(merits) do add(rows, {text = merit[1], right = tostring(merit[2]), indent = 10}) end
        end)
    end
    add(rows, gap(), note('Not ported yet: nation and rank, play time, master levels, alter egos and Trust Ascension, which come from packets.'))
    return rows, 'Character'
end

local BAGS = {{'inventory', 'Inventory'}, {'satchel', 'Mog Satchel'}, {'sack', 'Mog Sack'}, {'case', 'Mog Case'}, {'wardrobe', 'Mog Wardrobe'},
              {'wardrobe2', 'Mog Wardrobe 2'}, {'wardrobe3', 'Mog Wardrobe 3'}, {'wardrobe4', 'Mog Wardrobe 4'}, {'wardrobe5', 'Mog Wardrobe 5'},
              {'wardrobe6', 'Mog Wardrobe 6'}, {'wardrobe7', 'Mog Wardrobe 7'}, {'wardrobe8', 'Mog Wardrobe 8'}, {'safe', 'Mog Safe'},
              {'safe2', 'Mog Safe 2'}, {'storage', 'Storage'}, {'locker', 'Mog Locker'}, {'temporary', 'Temporary items'}}
local SLOTS = {{'main', 'Main'}, {'sub', 'Sub'}, {'range', 'Range'}, {'ammo', 'Ammo'}, {'head', 'Head'}, {'neck', 'Neck'},
               {'left_ear', 'Left ear'}, {'right_ear', 'Right ear'}, {'body', 'Body'}, {'hands', 'Hands'}, {'left_ring', 'Left ring'},
               {'right_ring', 'Right ring'}, {'back', 'Back'}, {'waist', 'Waist'}, {'legs', 'Legs'}, {'feet', 'Feet'}}

local function item_name(app, id)
    return entry(app, 'items', id) or 'Item ' .. id
end

-- A row for an item; a click shows its description below it.
local function item_row(app, rows, key, id, row)
    local text = entry(app, 'item_descriptions', id)
    row.call = text and function()
        app.view.open[key] = not app.view.open[key]
        app.redraw()
    end
    add(rows, row)
    if text and app.view.open[key] then add(rows, {text = text, color = 'mute', size = 9, indent = 20, back = 'panel'}) end
end

function pages.inventory(app)
    local all, rows = windower.ffxi.get_items(), {}
    for _, names in ipairs(BAGS) do
        local bag = all and all[names[1]]
        local size = bag and (bag.max or all['max_' .. names[1]]) or 0
        if size > 0 and all['enabled_' .. names[1]] ~= false then
            local held = {}
            for slot = 1, size do
                local item = bag[slot]
                if type(item) == 'table' and item.id and item.id > 0 then held[#held + 1] = item end
            end
            fold(app, 'bag ' .. names[1], names[2], #held .. ' of ' .. size, rows, function()
                for slot, item in ipairs(held) do
                    item_row(app, rows, 'item ' .. names[1] .. slot, item.id,
                             {text = item_name(app, item.id), right = item.count > 1 and tostring(item.count) or nil, indent = 10})
                end
            end)
        end
    end
    if #rows == 0 then return unseen(), 'Inventories' end
    return rows, 'Inventories'
end

function pages.equipment(app)
    local all = windower.ffxi.get_items()
    if not all or not all.equipment then return unseen(), 'Equipment' end
    local rows = {}
    for _, slot in ipairs(SLOTS) do
        local index = all.equipment[slot[1]]
        local item = index and index > 0 and windower.ffxi.get_items(all.equipment[slot[1] .. '_bag'] or 0, index)
        if item and item.id and item.id > 0 then
            item_row(app, rows, 'worn ' .. slot[1], item.id, {text = slot[2], right = item_name(app, item.id), right_color = 'ink'})
        else
            add(rows, {text = slot[2], right = '-'})
        end
    end
    return rows, 'Equipment'
end

function pages.currencies(app)
    local table_, seen = story.currencies(), app.memory.currencies
    local rows = {note('The game sends these only when you open the menu: in the game, open Status, then Currencies and Currencies 2.')}
    if not table_ then return rows, 'Currencies' end
    for menu, title in ipairs({'Currencies', 'Currencies 2'}) do
        add(rows, note(title .. ': ' .. (seen[menu] and 'seen ' .. os.date('%d %B, %H:%M', seen[menu].at) or 'not seen yet')))
    end
    add(rows, {buttons = {{'Show what you have none of', function()
        app.view.all_currencies = not app.view.all_currencies
        app.redraw()
    end, app.view.all_currencies}}})
    for group, name in ipairs(table_.groups) do
        local found = {}
        for menu, key in ipairs({'1', '2'}) do
            for _, row in ipairs(table_.menus[key]) do
                local amount = seen[menu] and seen[menu].amounts[row[3]]
                if row[4] == group - 1 and amount and (app.view.all_currencies or amount ~= 0) then found[#found + 1] = {row[3], amount} end
            end
        end
        if #found > 0 then
            add(rows, gap(), head(name))
            for _, row in ipairs(found) do add(rows, {text = row[1], right = number(row[2]), right_color = 'ink'}) end
        end
    end
    return rows, 'Currencies'
end

function pages.times()
    local now = os.time()
    local today = clock.today(now)
    local days, moons, resets = clock.coming(now)
    local rows = {{text = today.day .. ' ' .. today.date, size = 12, color = today.color},
                  {text = today.moon .. ' ' .. today.percent .. '%'}, {text = days[1].name .. ' starts in ' .. days[1]['in'] .. '.', color = 'mute'}}
    local function tabled(title, list)
        add(rows, gap(), head(title))
        for _, row in ipairs(list) do
            add(rows, {text = row.name .. (row.moon and ' ' .. row.moon or ''), color = row.color, right = row['in'] .. ', ' .. row.at})
        end
    end
    tabled('Coming days', days)
    tabled('Next moons', moons)
    tabled('Real time', resets)
    add(rows, gap(), note("Worked out from your computer's clock, set by the game's."))
    return rows, "Vana'diel " .. clock.time(now)
end

return pages

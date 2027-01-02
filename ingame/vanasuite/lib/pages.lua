-- The pages of vana-suite's window (ui/index.html and ui/app.js), each as a list of rows for ui.list.
-- app holds what they need: memory, progress, quest, view, res, go(page), open(quest), changed(), redraw().
local ui = require('lib/ui')
local db = require('lib/db')
local skin = require('lib/skin')
local story = require('lib/story')
local waits = require('lib/waits')
local search = require('lib/search')
local upgrades = require('lib/upgrades')
local banners = require('lib/banners')
local clock = require('lib/clock')
local travel = require('lib/travel')
local tour = require('lib/tour')
local cutscenes = require('lib/cutscenes')
local pace = require('lib/pace')
local links = require('lib/links')
local records = require('lib/records')
local field = require('lib/field')
local report = require('lib/report')

local pages = {}

local function head(text) return {text = text, size = 12} end
local function note(text) return {text = text, color = 'mute', size = 9} end
local function gap() return {text = '', size = 4} end

-- A row whose names are links: before it, a text of which every name is one.
local function linked(app, row, before)
    local text, calls = app.linked(row.text)
    row.text, row.links = (before or '') .. text, calls
    return row
end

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

-- A step in BG Wiki's words, and where they are from.
local function wiki_rows(app, rows, words, quoted)
    for line in quoted:gmatch('[^\n]+') do
        -- The wiki's indents are em spaces, its bullets dots.
        add(rows, linked(app, {text = (line:gsub('\226\128\131', '   ')), back = 'panel', tight = true}))
    end
    rows[#rows].tight = nil
    add(rows, {text = ('From BG Wiki: %s, CC BY-NC-SA 3.0.%s'):format(words.page, words.changed and ' Changed: ' .. words.changed .. '.' or ' Not changed.'),
               color = 'mute', size = 9, call = function() app.open_url(words.url) end})
end

local NATION_CHOICES = {{'sandoria', "San d'Oria"}, {'bastok', 'Bastok'}, {'windurst', 'Windurst'}}

-- The buttons above an expansion's list: whose quests in Wings of the Goddess, or whose missions in the original story.
local function nation_buttons(app, exp)
    local memory, progress = app.memory, app.progress
    local followed = exp == 'wotg' and story.campaign(memory, progress)
        or exp == 'original' and story.nation(memory, progress)
    if not followed then return end
    local buttons = {}
    for _, choice in ipairs(NATION_CHOICES) do
        local name = choice[1]
        buttons[#buttons + 1] = {choice[2], function()
            app.view.peek, memory.running = nil, nil
            tour.stop_route(memory)
            if exp == 'wotg' then
                memory.campaign, memory.quest, memory.expansion = name, nil, 'wotg'
            else
                memory.home = nil
                if name ~= story.nation(memory, progress) then memory.home = name end
                local after
                for _, other in ipairs(story.list()) do
                    if other.mission and other.series == name then
                        after = other
                        if not story.completed(other, progress) then break end
                    end
                end
                memory.quest, memory.expansion = after and after.id, 'original'
            end
            app.view.exp, app.view.scroll.choose = exp, nil      -- stay on the list, at the new line's quest
            app.changed()
        end, followed == name}
    end
    return {text = 'Nation', buttons = buttons}
end

-- Zones with a way into them whose name holds the words: {id, name}, an exact name and then the shortest first.
function pages.zones_like(app, words)
    words = words:lower()
    local found = {}
    for _, id in ipairs(travel.zones()) do
        local name = entry(app, 'zones', id)
        if name and name:lower():find(words, 1, true) then found[#found + 1] = {id = id, name = name} end
    end
    table.sort(found, function(a, b)
        local x, y = a.name:lower() == words, b.name:lower() == words
        if x ~= y then return x end
        if #a.name ~= #b.name then return #a.name < #b.name end
        return a.name < b.name
    end)
    return found
end

local function have_buttons(app, id, have, game)
    local marks = app.memory.marks
    local function mark(value)
        return function()
            -- Pressing your own answer again takes it back.
            if have == value and not game then marks[id] = nil else marks[id] = value end
            app.changed()
        end
    end
    return {{'Have', mark(true), have == true}, {"Don't have", mark(false), have == false}}
end

-- On/Off: whether routes may go by this kind of travel. Off stays off until you switch it on again.
local function use_row(app, text, kind)
    local memory = app.memory
    local function switch(off)
        return function()
            memory.unused = memory.unused or {}
            memory.unused[kind] = off or nil
            app.changed()
        end
    end
    local off = (memory.unused or {})[kind] == true
    return {text = text, wrap = true, buttons = {{'On', switch(false), not off, 40}, {'Off', switch(true), off, 40}}}
end

-- The way there and what to claim here (drawTravel and drawClaims in ui/app.js).
local function travel_rows(app, rows)
    local view, plan = app.view, app.current_plan()
    local on = app.memory.tour and app.memory.tour.on
    local function leave() app.go_to(nil) end
    if view.destination then
        add(rows, {text = 'Your own route' .. (plan and plan.label and ': ' .. plan.label or ''), color = 'me', back = 'panel',
                   buttons = {{on and 'Back to the teleports route' or 'Back to the quest', leave}}})
        local bought = view.destination.item and plan and plan.bought
        if bought then       -- an item's route: the other way of getting it, and its page
            local buttons = {}
            local other = links.other(app.res, bought.item, bought.note)
            if other then buttons[1] = {other.label, function() app.go_to({item = bought.item, places = other.places}) end} end
            buttons[#buttons + 1] = {'BG Wiki', function() app.open_url(links.address(bought.item)) end}
            add(rows, {buttons = buttons, back = 'panel'})
        end
    elseif on and not view.peek then
        local stop = tour.stop()
        add(rows, {text = 'Fastest missing teleports route', color = 'me', back = 'panel', tight = true},
            {text = stop.text, color = 'mute', size = 9, back = 'panel', tight = true})
        if stop.next then add(rows, {text = stop.next, back = 'panel', tight = true}) end
        local buttons = {}
        if stop.mark then buttons[1] = {'I have it', function() app.memory.marks[stop.own] = true app.changed() end} end
        if stop.id then
            buttons[#buttons + 1] = {'Skip', function() app.memory.tour.skip[stop.id] = true app.changed() end}
        end
        buttons[#buttons + 1] = {'List', function() app.go('tour') end}
        buttons[#buttons + 1] = {'Back to the quest', function() tour.stop_route(app.memory) app.changed() end}
        add(rows, {buttons = buttons, back = 'panel'})
    end
    if not plan then
        local step = story.step_at(app.quest, app.memory, app.progress, view.peek or story.step(app.quest, app.memory, app.progress))
        if app.destination() or step and step.zone and step.zone ~= app.zone then add(rows, note('Finding the way...')) end
        return
    end
    if plan.note then add(rows, {text = plan.note, color = 'me', back = 'panel'}) end
    local t = plan.travel
    if t then
        add(rows, head((view.routes and 'Ways to ' or 'Way to ') .. t.to))
        if not t.options[1] then add(rows, note(t.locked or next(app.memory.unused or {}) and 'No route with what you have switched on.'
            or 'No route known from here yet.')) end
        for index, way in ipairs(t.options) do
            local chosen = index == t.chosen
            if chosen then
                for _, leg in ipairs(way.legs) do
                    add(rows, linked(app, {text = leg.from .. ': ' .. leg.text, back = 'panel', tight = true}))
                    if leg.command then
                        add(rows, {text = leg.command, color = 'me', indent = 10, back = 'panel', tight = true,
                                   buttons = app.memory.superwarp_button ~= false
                                       and {{'Superwarp', function() app.superwarp(leg.command) end}} or nil})
                    end
                end
                if not way.legs[1] then add(rows, {text = way.name, back = 'panel', tight = true}) end
                add(rows, note(way.note .. '. ' .. way.cost .. '.'))
            elseif view.routes then
                add(rows, {text = way.name, back = 'raise', tight = true, call = function() app.choose_way(way.id) end},
                    {text = way.note .. '. ' .. way.cost .. '.', color = 'mute', size = 9, call = function() app.choose_way(way.id) end})
            end
            if way.ask and (chosen or view.routes) then
                local buttons = have_buttons(app, way.ask.id, nil, false)
                buttons[#buttons + 1] = {'?', function()
                    view.help = view.help ~= way.ask.id and way.ask.id or nil
                    app.redraw()
                end, view.help == way.ask.id}
                add(rows, {text = 'Do you have ' .. way.ask.name .. '?', color = 'claim', buttons = buttons})
                if view.help == way.ask.id then
                    add(rows, note('Let the add-on check: ' .. way.ask.check[1]), note('Check it yourself: ' .. way.ask.check[2]))
                end
            end
        end
        if t.wait then add(rows, {text = t.wait, color = 'claim'}) end
        if t.warp then add(rows, {text = t.warp, color = 'claim', buttons = {{'Set it', function() app.go('warp') end}}}) end
        local buttons = {}
        if #t.options > 1 then
            buttons[1] = {view.routes and 'Fewer routes' or ('More routes (%d)'):format(#t.options - 1),
                          function() view.routes = not view.routes app.redraw() end}
        end
        buttons[#buttons + 1] = {'My teleporters', function() app.go('ports') end}
        add(rows, {buttons = buttons})
    end
    if plan.claims[1] then
        add(rows, head(plan.claims[2] and 'Claim these teleporters while you are here' or 'Claim this teleporter while you are here'))
        for _, claim in ipairs(plan.claims) do
            local buttons = {}
            if claim.point then
                local going = view.destination and view.destination.spot == claim.point
                buttons[1] = {'Route', function() app.go_to(not going and {zone = app.zone, spot = claim.point} or nil) end, going}
            end
            if claim.mark then buttons[#buttons + 1] = {'I have it', function() app.memory.marks[claim.id] = true app.changed() end} end
            add(rows, {text = claim.name, color = 'claim', buttons = buttons, tight = true}, note(claim.how))
        end
    end
end

-- The quest under the map: the step, the picker, the steps and their ticks (#todo and #quest).
-- Where a Bring line's item is: places as app.holdings gives them, whether that is enough, the words for each and,
-- when any of several will do ("others", {id = name}), the name of the one you have.
local function brought(app, bring)
    local names = {[bring.item] = bring.name}
    for id, name in pairs(bring.others or {}) do names[tonumber(id)] = name end
    local ids = {}
    for id in pairs(names) do ids[#ids + 1] = id end
    table.sort(ids, function(a, b)
        if (a == bring.item) ~= (b == bring.item) then return a == bring.item end
        return a < b
    end)
    local found = {}
    for _, id in ipairs(ids) do
        for _, place in ipairs(app.stored and app.stored[id] or {}) do found[#found + 1] = {place[1], place[2], names[id]} end
    end
    table.sort(found, function(a, b) return a[1] == 'inventory' and b[1] ~= 'inventory' end)     -- the inventory first
    local where, ready = {}, false
    for _, place in ipairs(found) do
        local bag = place[1] == 'inventory' and 'your inventory' or place[1]
        where[#where + 1] = (bring.others and place[3] or place[2]) .. ' in ' .. bag
        -- Something you equip: a wardrobe is as good as your inventory.
        if bring.others and (place[1] == 'inventory' or place[1]:find('^Wardrobe')) then ready = true end
    end
    if not bring.others then
        -- Only what is in the inventory can be traded; a single tool that can break is not enough yet.
        ready = found[1] ~= nil and found[1][1] == 'inventory' and (not bring.several or found[1][2] > 1)
    end
    return {where = where, ready = ready, have = bring.others and found[1] and found[1][3] or nil}
end

function pages.quest(app)
    local rows, memory, view, progress = {}, app.memory, app.view, app.progress
    local quest = app.quest
    local details = story.details(quest)
    if not details then return {note('The quest data is missing.')} end
    local current, done = story.step(quest, memory, progress)
    local peek = view.peek and view.peek < #details.steps and view.peek ~= current and view.peek or nil
    local shown = peek or current
    local step = details.steps[shown + 1]
    local completed = story.completed(quest, progress)

    if peek then
        local buttons = {{'Back', function() view.peek = nil app.redraw() end}}
        if not completed then
            table.insert(buttons, 1, {'Continue from here', function()
                story.rewind(quest, memory, progress, peek)
                view.peek = nil
                app.changed()
            end})
        end
        add(rows, {text = ('Reading step %d of %d. Your progress stays as it is.'):format(peek + 1, #details.steps), color = 'me',
                   back = 'panel', buttons = buttons})
    end
    if app.finished and app.finished ~= quest then
        add(rows, {text = app.finished.name .. ' is finished. ' .. story.details(app.finished).finished, color = 'ok', back = 'panel'})
    end
    travel_rows(app, rows)
    local advised = false       -- this step says FastCS gets in its way
    -- A route of your own, or the teleports route, takes the step's words' place; what you need for the step stays.
    local away = app.destination()
    if step then
        if not away then
            if current == 0 and (quest.mission or not story.active(quest, progress)) then
                local needs = story.needs(quest, memory, progress)
                if #needs > 0 then
                    local names, calls = {}, {}
                    for index, name in ipairs(needs) do
                        local text, does = app.named(name, true)
                        names[index], calls[index] = text, does[1]
                    end
                    add(rows, {text = 'First: ' .. table.concat(names, ', ') .. '.', links = calls, color = 'claim', back = 'panel'})
                end
            end
            local warning, more, dawned = waits.warning(quest, shown, memory, os.time())
            if warning then
                add(rows, {text = warning, color = dawned and 'ok' or 'claim', back = 'panel', tight = true})
                -- How long is left says nothing about a step read ahead.
                if more ~= '' and (dawned or not peek) then add(rows, {text = more, color = 'mute', size = 9, back = 'panel'}) end
            end
            local text = story.told(story.words_of(step, progress).text, quest, memory, progress)
            local words = story.words(quest)
            local quoted = words and words.steps[shown + 1] or ''
            -- Somewhere else, the route's heading takes the step's: it is said here.
            local plan = app.current_plan()
            local heading = story.words_of(step, progress).head
            local there = plan and plan.travel and plan.travel.options[1] and (plan.head or ''):find('^Go to ') and heading
                and heading .. ' there.'
            if text ~= '' and not (memory.wording == 'wiki' and quoted ~= '') then
                add(rows, linked(app, {text = there and there .. ' ' .. text or text, color = 'mute'}))
                if memory.wording == 'wiki' then add(rows, note("No BG Wiki text for this step. This is Vana'Suite's own.")) end
            elseif quoted ~= '' then
                if there then add(rows, linked(app, {text = there, color = 'mute'})) end
                wiki_rows(app, rows, words, quoted)
            else
                add(rows, note('No text for this step.'))
            end
            advised = (text .. ' ' .. quoted):lower():find('fast ?cs') ~= nil
        end
        -- The count is of the step you are on, also while you read another.
        local tally = (details.steps[current + 1] or step).tally
        if tally then
            local count = memory[tally.key]
            local line = not count and 'not seen yet. The game tells the total in chat after the next one.'
                or count < tally.need and ('%d of %d needed.'):format(count, tally.need) or ('%d, enough to hand in.'):format(count)
            add(rows, {text = tally.name .. ': ' .. line, color = count and count >= tally.need and 'ok' or 'claim', wrap = true})
        end
        if step.talk then
            add(rows, head('Who to talk to'))
            for _, entry in ipairs(step.talk) do
                local spot = (story.places()[step.zone] or {})[entry.spot]
                if spot then
                    local function go() app.go_to_talk(step.zone, entry.spot) end
                    add(rows, {text = spot.label .. ', ' .. entry.gives, buttons = {{'Route', go}}, call = go, wrap = true,
                               tight = entry.say ~= nil or entry.needs ~= nil})
                    -- Any one of these is what they take.
                    for number, need in ipairs(entry.needs or {}) do
                        local where, inventory = {}, 0
                        for _, place in ipairs(app.stored and app.stored[need.item] or {}) do
                            if place[1] == 'inventory' then inventory = place[2] end
                            where[#where + 1] = place[2] .. ' in ' .. (place[1] == 'inventory' and 'your inventory' or place[1])
                        end
                        local name, calls = app.named(need.name)
                        add(rows, {text = (need.count and need.count .. ' × ' or '') .. name .. ': ' ..
                                          (#where > 0 and table.concat(where, ', ') or 'not in any of your bags'), links = calls,
                                   color = #where == 0 and 'mute' or inventory >= (need.count or 1) and 'ok' or 'claim',
                                   size = 9, indent = 10, wrap = true, tight = number < #entry.needs or entry.say ~= nil})
                    end
                    for index, say in ipairs(entry.say or {}) do
                        add(rows, {text = say, color = 'mute', size = 9, indent = 10, tight = index < #entry.say})
                    end
                end
            end
        end
        if step.scan and not away then
            add(rows, note('Run around with the map open. Green squares are gathering points near you, faint ones spots where you saw one before. The circle is how far it sees.'))
        end
        local length = cutscenes.length(step, quest.stub)
        if length and not away then add(rows, note(length)) end
        for _, bring in ipairs(details.bring) do
            if current <= bring['until'] then
                local found = brought(app, bring)
                local name, calls = app.named(found.have or bring.name)
                local many = bring.several and 'Bring several: '
                local before = many or bring.either and 'Bring one of: ' or 'Bring: '
                if bring.any then before = 'Bring any ' .. bring.any .. (#found.where > 0 and ': ' or '. To get one: ') end
                add(rows, {text = before .. name, links = calls, wrap = bring.any and true or nil})
                -- A line of its own: bag names are long.
                add(rows, {text = #found.where > 0 and table.concat(found.where, ', ') or 'not in any of your bags',
                           color = #found.where == 0 and 'mute' or found.ready and 'ok' or 'claim', size = 9,
                           wrap = bring.any and true or nil})
                if many then add(rows, note(bring.several)) end
            end
        end
    elseif not away then
        add(rows, head('Quest complete'), linked(app, {text = story.told(details.finished, quest, memory, progress), color = 'mute'}))
        -- A stub's BG Wiki words are still there to read.
        local words = quest.stub and story.words(quest)
        if words and words.steps[1] and words.steps[1] ~= '' then wiki_rows(app, rows, words, words.steps[1]) end
    end
    -- Stays until you load it again, also when the step that asked for it is done.
    if app.fastcs_off then
        add(rows, {text = 'FastCS is unloaded.', color = 'claim', buttons = {{'Load FastCS', function() app.fastcs(false) end}}})
    elseif advised and memory.fastcs_button ~= false and app.has_addon('fastcs') then
        add(rows, {buttons = {{'Unload FastCS', function() app.fastcs(true) end}}})
    end
    -- What is left to do after the quest: shown from the start, ticked only once it is finished.
    local extras, ticked = details.extras or {}, story.extras_ticked(quest, memory)
    local finished = story.done(quest, memory, progress)
    local function tick_extra(count)
        story.tick_extra(quest, memory, count)
        view.scroll.quest = 0
        app.changed()
    end
    if finished and not peek and extras[ticked + 1] then
        add(rows, head('Optional, now it is finished'), linked(app, {text = extras[ticked + 1].text, color = 'mute'}))
    end

    add(rows, gap())
    if memory.quest then
        add(rows, {text = 'Your choice', color = 'mute', buttons = {{'Back to the story', function()
            memory.expansion = nil
            app.open(nil)
        end}}})
    end
    local function tick()
        memory.ticks[quest.id] = current + 1
        view.scroll.quest = 0
        app.changed()
    end
    local can_tick = current < #details.steps and not peek
    -- With extra step icons on, signs beside each step: another zone than the step before (the step you are on:
    -- than the one you are in), a battle, something to bring, a wait, and how long the cutscene takes.
    local before
    -- The bag for what step number asks you to carry: ready once it is all in your inventory.
    local function bag(number)
        local all, any, either = true, false, false
        local asked = false
        for _, entry in ipairs(details.bring) do
            if entry['until'] == number then
                local ready = brought(app, entry).ready
                asked, either = true, either or entry.either
                all, any = all and ready, any or ready
            end
        end
        if not asked then return nil end
        if either then all = any end
        return all and 'bag-ready' or 'bag'
    end
    local function signs(item, index, now)
        if memory.step_icons ~= true then return end
        local from = before
        if now and app.zone ~= 0 then from = app.zone end
        if item.zone or item.places then before = item.zone end
        local found = {travel = item.zone and from and item.zone ~= from or false, fight = item.fight,
                       time = cutscenes.short(item)}
        if not done[index] then     -- what is behind you needs nothing more
            found.bag = bag(index - 1)
            local wait = quest.waits and quest.waits[index - 1]
            if wait and not waits.dawned(quest, index - 1, memory, os.time()) then
                found.wait = wait.from and ('%d:00'):format(wait.from) or wait.day == 'game' and 'game day' or 'real day'
            end
        end
        if found.travel or found.fight or found.bag or found.wait or found.time then return found end
    end
    -- A stub without a place has nothing of its own to say: no list of one empty step.
    local bare = quest.stub and not (details.steps[1] or {}).zone and not extras[1] and not app.destination()
    for index, item in ipairs(bare and {} or details.steps) do
        local now = index == current + 1
        local wait = quest.waits and quest.waits[index - 1]
        local mark = ''
        if wait and not done[index] and not waits.dawned(quest, index - 1, memory, os.time()) then
            mark = wait.from and (' (from %d:00)'):format(wait.from) or wait.day == 'game' and ' (new game day)' or ' (new real day)'
        end
        local signed = signs(item, index, now)
        if signed and signed.wait then mark = '' end     -- the hourglass says it
        local row = {text = item.title .. mark, signs = signed, back = peek == index - 1 and 'line' or nil,
                     call = function()
                         view.peek, view.peek_of = view.peek ~= index - 1 and index - 1 or nil, quest.id
                         view.floor = nil      -- the map of that step
                         view.scroll.quest = 0
                         app.redraw()
                     end}
        skin.step(row, done[index] and 'done' or now and 'now' or 'todo', index)
        if now and can_tick then row.buttons, row.wrap = {{tick, check = true}}, true end
        add(rows, row)
        -- A step's short note, except under the one whose words stand above.
        if item.note and item.note ~= '' and index ~= (peek or current) + 1 and not (quest.stub and item.note == 'BG Wiki says what to do.') then
            add(rows, linked(app, {text = item.note, color = 'mute', size = 9, indent = 10}))
        end
    end
    for index, item in ipairs(extras) do
        local state = index <= ticked and 'done' or finished and index == ticked + 1 and 'now' or 'todo'
        local row = linked(app, {text = item.title}, 'Optional: ')
        skin.step(row, state, #details.steps + index)
        if state == 'now' and not peek then
            row.buttons, row.wrap = {{function() tick_extra(ticked + 1) end, check = true}}, true
        elseif state == 'done' then     -- a click on a ticked one goes back to it
            row.call = function() tick_extra(index - 1) end
        end
        add(rows, row)
        if not finished then add(rows, linked(app, {text = item.text, color = 'mute', size = 9, indent = 10})) end
    end
    add(rows, gap())
    local ahead = waits.ahead(quest, current, memory, progress)
    if ahead then add(rows, linked(app, {text = ahead, color = 'claim', size = 9})) end
    add(rows, note(story.told(details.about, quest, memory, progress)), {text = 'Open BG Wiki', color = 'me', call = function() app.open_url(quest.url) end})
    if story.active(quest, progress) == nil and not completed then
        add(rows, note(quest.series == 'tvr' and 'The game does not tell how far you are in this one: tick steps yourself.'
            or 'The game has not sent this quest log yet: change zones once.'))
    end
    return rows
end

-- What a name in a text offers (openMenu in vana-suite's ui/app.js).
function pages.link(app)
    local found, progress = app.view.link, app.progress
    local name, rows = found.name, {}
    local function row(text, call) add(rows, {text = text, back = 'panel', call = call}, gap()) end
    for _, to in ipairs(found.as_quest and links.quests(name, app.quest.id) or {}) do
        story.list()
        local quest = story.by_id[to.id]
        if quest then
            local state = story.completed(quest, progress) and ' (completed)' or story.active(quest, progress) and ' (you are on it)' or ''
            row('Open ' .. to.label .. state, function() app.open(to.id) end)
        end
    end
    local routes = links.routes(app.res, name)
    for _, to in ipairs(routes) do
        row('Route to ' .. links.label(app.res, to), function() app.go_to({zone = to.zone, spot = to.spot}) end)
    end
    if routes[1] then
        row('View map', function()
            app.back()
            app.view_map(name, found.step)
        end)
    end
    row('Open BG Wiki', function()
        app.open_url(links.address(name))
        app.back()
    end)
    return rows, name
end

-- The quests and missions of the expansion clicked on the Expansions page.
function pages.choose(app)
    local memory, progress, quest = app.memory, app.progress, app.quest
    local exp, title = app.view.exp or quest.exp, nil
    for _, expansion in ipairs(story.ports().expansions) do
        if expansion.id == exp then title = expansion.name end
    end
    -- Picking in another expansion than the one shown keeps the story there.
    local function open(id)
        if exp ~= quest.exp then memory.expansion = exp end
        app.open(id)
    end
    local rows = {{text = 'Next in the story', back = 'panel', call = function() open(nil) end}}
    for _, other in ipairs(story.list()) do
        if other.exp == exp and story.mine(other, memory, progress) then
            local done = story.done(other, memory, progress)
            local mark = done and ui.done .. ' ' or story.active(other, progress) and '> ' or ''
            local wait = not done and waits.waits_for(other, memory, os.time()) and ' (wait)' or ''
            add(rows, {text = mark .. other.label .. ': ' .. other.name .. wait, focus = other.id == quest.id,
                       color = other.id == quest.id and 'go' or done and 'mute' or 'ink',
                       call = function() open(other.id) end})
        end
    end
    return rows, title, nation_buttons(app, exp)      -- the third: a row that stays above the list
end

function pages.find(app)
    local words = app.view.find or ''
    local typing = field.focused()
    local box = {text = typing and words .. '_' or words ~= '' and words or 'Click here and type a name',
                 color = (typing or words ~= '') and 'ink' or 'mute', back = typing and 'raise' or 'panel',
                 wrap = true, call = app.type_search}
    if words ~= '' then
        box.buttons = {{'Clear', function()
            app.view.find = ''
            app.type_search()
        end}}
    end
    local rows = {box, note(typing and 'The game gets no keys until you press Enter or Esc, or click.'
                            or 'Quests, missions, zones, monsters and NPCs. Or type //qcm find <name>.')}
    if words == '' then return rows, 'Search' end
    local KEY = {monster = true, person = true}
    for _, row in ipairs(search.find(words, app.zone)) do
        local key = row.kind .. ' ' .. row.name
        if row.kind == 'quest' then
            add(rows, {text = row.name .. ' (' .. row.quest.label .. ')', call = function() app.open(row.quest.id) end})
        elseif row.kind == 'zone' then
            local zone = search.zones(row, app.zone)[1].zone
            add(rows, {text = row.name, buttons = {{'Map', function() app.show_found(row, zone) end},
                                                   {'Route', function() app.go_to({zone = zone}) end}}})
        elseif KEY[row.kind] then
            local zones = search.zones(row, app.zone)
            add(rows, {text = row.name, tight = true, call = function()
                if #zones == 1 then return app.show_found(row, zones[1].zone) end
                app.view.found = app.view.found ~= key and key or nil
                app.redraw()
            end}, note(row.note))
            if app.view.found == key then
                for _, at in ipairs(zones) do
                    add(rows, {text = at.name, right = at.count > 0 and tostring(at.count) or 'place not known', indent = 10,
                               call = function() app.show_found(row, at.zone) end})
                end
            end
        end
    end
    if #rows == 2 then add(rows, note('Nothing found.')) end
    return rows, 'Search'
end

function pages.expansions(app)
    local memory, rows = app.memory, {}
    local on, progress = app.quest.exp, app.progress
    local function choose(id)
        memory.expansion, memory.quest, memory.running, app.view.peek = id, nil, nil, nil
        app.view.destination = nil
        tour.stop_route(memory)
        app.changed()
        app.go('quest')
    end
    add(rows, {text = 'The whole story', color = memory.expansion and 'ink' or 'go', call = function() choose(nil) end})
    local function list(id)
        app.view.exp = id
        app.go('choose')
    end
    for _, expansion in ipairs(story.ports().expansions) do
        local done, total = 0, 0
        for _, quest in ipairs(story.list()) do
            if quest.exp == expansion.id and story.mine(quest, memory, progress) then
                total = total + 1
                if story.done(quest, memory, progress) then done = done + 1 end
            end
        end
        -- Green all over when everything is done or its story is over; the one you are on then stands out by its background.
        local full = total > 0 and done == total or story.finished(expansion.id, memory, progress)
        local banner = banners.get(expansion.id, windower.addon_path .. 'data/')
        add(rows, {text = expansion.name, tight = banner ~= nil, right = done .. '/' .. total, right_color = full and 'ok' or nil,
                   color = full and 'ok' or expansion.id == on and 'go' or 'ink', back = expansion.id == on and 'raise' or 'panel',
                   call = function() list(expansion.id) end})
        if banner then add(rows, {image = banner, back = 'panel', call = function() list(expansion.id) end}) end
        add(rows, gap())
    end
    return rows, 'Expansions'
end

function pages.ports(app)
    local memory, rows = app.memory, {}
    local data = travel.listing(app.progress, memory.marks)
    add(rows, note(app.progress.teleports and 'Most are read from the game, some only after you open the teleporter\'s menu once. Your own marks count first.'
        or 'The game has not sent your teleporters yet. Change zones once, or mark them yourself.'))
    local warp = 'Not set'
    for _, home in ipairs(data.homes) do
        if home.id == memory.warp then warp = home.name end
    end
    add(rows, {text = 'Warp Ring takes me to: ' .. warp, buttons = {{'Change', function() app.go('warp') end}}})
    add(rows, use_row(app, 'Use Warp in routes (ring, spell or scroll)', 'warp'))
    for _, group in ipairs(data.groups) do
        local have, open = 0, 0
        for _, row in ipairs(group.rows) do
            if row.have then have = have + 1 elseif row.have == nil then open = open + 1 end
        end
        local count = ('%d of %d%s'):format(have, #group.rows, open > 0 and ', ' .. open .. ' unknown' or '')
        if (memory.unused or {})[group.kind] then count = 'off, ' .. count end
        fold(app, 'ports ' .. group.kind, group.name, count, rows, function()
            add(rows, note(group.about), use_row(app, 'Use in routes', group.kind))
            if group.kind == 'home' then add(rows, note('"Warp" marks the home point your Warp Ring, spell or scroll takes you to.')) end
            local function all(value)
                return function()
                    for _, row in ipairs(group.rows) do memory.marks[row.id] = value end
                    app.changed()
                end
            end
            if #group.rows > 1 then add(rows, {buttons = {{'Have all', all(true)}, {'Have none', all(false)}, {'Clear marks', all(nil)}}}) end
            for _, row in ipairs(group.rows) do
                local buttons = have_buttons(app, row.id, row.have, row.game)
                if group.kind == 'home' then
                    local on = memory.warp == row.id
                    buttons[#buttons + 1] = {'Warp', function()
                        if on then memory.warp = nil else memory.warp = row.id end
                        app.changed()
                    end, on}
                end
                add(rows, {text = row.name, indent = 10, buttons = buttons})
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
    for _, home in ipairs(travel.listing(app.progress, app.memory.marks).homes) do
        add(rows, {text = home.name, color = app.memory.warp == home.id and 'go' or 'ink', call = choose(home.id)})
    end
    return rows, 'Warp Ring takes me to'
end

function pages.tour(app)
    local memory = app.memory
    local data, choice = tour.page(memory, app.progress), tour.choice(memory)
    local rows = {{text = 'The quickest order to claim the teleporters you do not have yet.', color = 'mute'}}
    for _, kind in ipairs(data.kinds) do
        local unknown = kind.unknown > 0 and (', %d not read from the game yet'):format(kind.unknown) or ''
        add(rows, {text = ('%s: %d missing%s'):format(kind.name, kind.missing, unknown), tight = true,
                   buttons = {{kind.on and 'Included' or 'Left out', function()
                       choice.kinds[kind.kind] = not kind.on
                       app.changed()
                   end, kind.on}}}, note(kind.how))
    end
    local summary
    if not data.chosen then summary = 'Choose at least one kind.'
    elseif data.busy then summary = 'Planning the route...'
    elseif data.rows[1] then summary = ('%d %s, about %s of travel.'):format(#data.rows, #data.rows > 1 and 'stops' or 'stop', data.total)
    elseif data.lost[1] or data.skipped[1] then summary = 'No stops left with a known way.'
    elseif data.unread then summary = 'Nothing known to be missing yet. Change zones once, so the game sends your teleporters.'
    else summary = 'You have all of these.' end
    add(rows, gap(), {text = summary, back = 'panel'})
    local buttons = {}
    if data.on or data.rows[1] then
        buttons[1] = {data.on and 'Stop this route' or 'Start', function()
            choice.on = not data.on
            app.view.destination = nil
            app.changed()
            if choice.on then
                app.view.scroll.quest, app.view.peek = 0, nil
                app.go('quest')
            end
        end, not data.on}
    end
    if data.rows[1] then
        buttons[#buttons + 1] = {'Plan again', function() tour.again() app.changed() end}
    end
    if buttons[1] then add(rows, {buttons = buttons}) end

    local function line(found, action, call)
        add(rows, {text = found.name, tight = true, buttons = {{action, call}}},
            note(found.time and found.kind .. ', ' .. found.time or found.kind))
        if found.why then add(rows, note(found.why)) end
    end
    local function skip(id) return function() choice.skip[id] = true app.changed() end end
    for _, found in ipairs(data.rows) do line(found, 'Skip', skip(found.id)) end
    local function box(list, title, about, action, call)
        if not list[1] then return end
        add(rows, gap(), head(('%s (%d)'):format(title, #list)), note(about))
        for _, found in ipairs(list) do line(found, action, call(found.id)) end
    end
    box(data.lost, 'No known way', 'The add-on knows no way there with the teleporters you have. It tries again after each one you claim.',
        'Skip', skip)
    box(data.skipped, 'Skipped', 'Not in the route until you put them back.', 'Put back',
        function(id) return function() choice.skip[id] = nil app.changed() end end)
    return rows, 'Teleports route'
end

-- The quests and missions under way, as the game's logs say, by expansion.
local function log_quests(app, rows)
    local progress = app.progress
    if not next(progress.quests) then
        add(rows, note('The game has not sent your quest logs yet: change zones once.'))
        return
    end
    story.list()
    local found = 0
    for _, expansion in ipairs(story.ports().expansions) do
        local first = true
        -- Missions first. A quest stays in the game's log after it is completed: those are left out.
        for _, missions in ipairs({true, false}) do
            for _, quest in ipairs(story.list()) do
                if quest.exp == expansion.id and (quest.mission ~= nil) == missions and story.active(quest, progress)
                        and not story.completed(quest, progress) then
                    if first then add(rows, gap(), head(expansion.name)) first = false end
                    found = found + 1
                    add(rows, {text = quest.name, right = quest.mission and 'mission' or nil, back = 'panel', tight = true,
                               call = function() app.open(quest.id) end})
                end
            end
        end
    end
    if found == 0 then add(rows, note('Nothing under way.')) end
end

local BASICS, COMBAT = 48, 50     -- categories of records, as Windower's roe_categories numbers them

-- A table of Windower's resources, nil where this Windower has none.
local function resource(app, name)
    local ok, found = pcall(function() return app.res[name] end)
    return ok and found or nil
end

local function reward(record)
    local parts = {}
    for _, kind in ipairs({{'sparks', 'sparks'}, {'exp', 'experience'}, {'accolades', 'accolades'}}) do
        local amount = record[kind[1]] or 0
        if amount > 0 then parts[#parts + 1] = number(amount) .. ' ' .. kind[2] end
    end
    if #parts == 0 then return nil end
    return 'Reward: ' .. table.concat(parts, ', ') .. (record.repeatable and '. Can be done again.' or '.')
end

-- What records wait for (guide.db's locks), read when first asked.
local locks
local function lock_data()
    if not locks then
        locks = db.read('locks') or {gates = {}, hidden = {}}
    end
    return locks
end

local function locked(app, id) return records.locked(app.memory, lock_data().gates[id]) end

-- Why the game doesn't offer a record.
local function reason(all, lock)
    if lock.kind == 7 then return 'Locked: it is for another Unity.' end
    if lock.kind == 6 then return 'Locked: the game does not offer it to you now.' end
    local hidden = lock_data().hidden[lock.value]
    if hidden then return 'Locked. To open it: ' .. hidden end
    local before = all[lock.value]
    return 'Locked: first complete ' .. (before and before.en or 'record ' .. lock.value) .. '.'
end

-- A record as a part that folds open to say what to do and what it gives.
local function record_row(app, rows, record, id, right, lock, all)
    fold(app, 'record ' .. id, record and record.en or 'Record ' .. id, right, rows, function()
        if not record then return end
        if lock then add(rows, {text = reason(all, lock), color = 'mute', size = 9, wrap = true, indent = 10}) end
        for line in (record.endesc or ''):gmatch('[^\n]+') do add(rows, {text = line, indent = 10, tight = true}) end
        local gives = reward(record)
        if gives then add(rows, note(gives)) end
    end)
end

local FOUND = 40         -- records a search shows

local function plain(text) return (text:lower():gsub("[^%w ]", '')) end

-- The records with all of the words in their name, with how each stands for you.
local function found_records(app, rows, all, on, words)
    local wanted, hidden = {}, lock_data().hidden
    for word in plain(words):gmatch('%S+') do wanted[#wanted + 1] = word end
    local found = {}
    for id, record in pairs(all) do
        if type(id) == 'number' and record.en and record.en ~= '' and not hidden[id] then
            local name, match = plain(record.en), #wanted > 0
            for _, word in ipairs(wanted) do match = match and name:find(word, 1, true) ~= nil end
            if match then found[#found + 1] = id end
        end
    end
    table.sort(found, function(a, b)
        if all[a].en ~= all[b].en then return all[a].en < all[b].en end
        return a < b
    end)
    if #found == 0 then add(rows, note('No record is called that.')) end
    for index = 1, math.min(#found, FOUND) do
        local id = found[index]
        local done = records.done(app.memory, id)
        local lock = not on[id] and not done and locked(app, id) or nil
        record_row(app, rows, all[id], id, on[id] and 'active' or done and 'done' or lock and 'locked' or nil, lock, all)
    end
    if #found > FOUND then add(rows, note(('%d more: type more of the name.'):format(#found - FOUND))) end
end

local function log_records(app, rows)
    local memory = app.memory
    local active = records.active(memory)
    local all, categories = resource(app, 'roe_objectives'), resource(app, 'roe_categories')
    if not all then add(rows, note('Windower has no list of records: update Windower.')) end
    all = all or {}
    if not active then add(rows, note('The game has not sent your records yet: change zones once.')) end

    local claim, set, on = {}, {}, {}
    for _, slot in ipairs(active or {}) do
        on[slot.id] = true
        local goal = all[slot.id] and all[slot.id].count
        local list = goal and slot.count >= goal and claim or set
        list[#list + 1] = slot
    end

    local words = app.view.record or ''
    local typing = field.focused()
    local box = {text = typing and words .. '_' or words ~= '' and words or 'Click here to search all records',
                 color = (typing or words ~= '') and 'ink' or 'mute', back = typing and 'raise' or 'panel',
                 wrap = true, call = app.type_record}
    if words ~= '' then
        box.buttons = {{'Clear', function()
            app.view.record = ''
            app.type_record()
        end}}
    end
    add(rows, box)
    if typing then add(rows, note('The game gets no keys until you press Enter or Esc, or click.')) end
    if words ~= '' then return found_records(app, rows, all, on, words) end

    local function listed(title, list, about)
        if not list[1] then return end
        add(rows, gap(), head(('%s (%d)'):format(title, #list)))
        if about then add(rows, note(about)) end
        for _, slot in ipairs(list) do
            local record = all[slot.id]
            local goal = record and record.count
            local count = goal and number(math.min(slot.count, goal)) .. '/' .. number(goal) or number(slot.count)
            record_row(app, rows, record, slot.id, (slot.timed and 'limited time, ' or '') .. count)
        end
    end
    listed('Complete, not claimed', claim, "Claim these in the game's Records of Eminence menu.")
    listed('Active', set)
    if active and not set[1] and not claim[1] then add(rows, note('No record is active.')) end

    -- Recommendations: the first steps you never took, and combat records that fill up while you play.
    local function offered(title, about, category, wanted)
        local found = {}
        local ids = categories and categories[category] and categories[category].objectives or {}
        for _, id in ipairs(ids) do
            if all[id] and not on[id] and records.done(memory, id) ~= nil and wanted(all[id], id) and not locked(app, id) then
                found[#found + 1] = id
            end
        end
        if not found[1] then return end
        add(rows, gap(), head(('%s (%d)'):format(title, #found)), note(about))
        for _, id in ipairs(found) do
            local sparks = all[id].sparks or 0
            record_row(app, rows, all[id], id, sparks > 0 and number(sparks) .. ' sparks' or nil)
        end
    end
    offered('Easy ones not done yet', 'From Basics, the game\'s first records: most are quick.', BASICS,
            function(_, id) return not records.done(memory, id) end)
    offered('Fill up while you fight', 'Repeatable combat records you have not set. Set them in the game.', COMBAT,
            function(record) return record.repeatable end)
end

local LOGS = {{'quests', 'Quests'}, {'records', 'Records'}}

-- What you have under way: quests and missions, or Records of Eminence.
function pages.log(app)
    local view = app.view
    local shown = view.log or 'quests'
    local buttons = {}
    for _, choice in ipairs(LOGS) do
        buttons[#buttons + 1] = {choice[2], function()
            view.log, view.scroll.log = choice[1], 0
            app.redraw()
        end, shown == choice[1]}
    end
    local rows = {{buttons = buttons}}
    if shown == 'records' then log_records(app, rows) else log_quests(app, rows) end
    return rows, 'Log'
end

local BAG_IDS = {inventory = 0, safe = 1, locker = 4, sack = 6}

-- What upgrades.sections needs of the game, nil when nobody is logged in.
local function character_now(app)
    local player = windower.ffxi.get_player()
    if not player then return end
    local bags = {}
    for name, id in pairs(BAG_IDS) do
        local bag = windower.ffxi.get_bag_info(id)
        bags[name] = bag and (bag.enabled == false and 0 or bag.max) or 0
    end
    if bags.inventory == 0 then bags = nil end      -- while zoning
    return {res = app.res, progress = app.progress, player = player,
            spells = windower.ffxi.get_spells and windower.ffxi.get_spells(), bags = bags, master = app.memory.master,
            stored = app.holdings(), slots = bags and app.slots()}
end

-- The way to who has a piece: the map window of that name, in the zone BG Wiki gives.
local function show_source(app, kind, name, zone)
    for _, row in ipairs(search.find(name, app.zone)) do
        if row.kind == kind and row.name == name then
            local zones = search.zones(row, app.zone)
            local at = zones[1] and zones[1].zone
            for _, known in ipairs(zones) do
                if known.name == zone then at = known.zone end
            end
            if at then return app.show_found(row, at) end
        end
    end
end

-- Where a piece comes from: each source, with the quest or the map.
local function source_rows(app, rows, name, sources)
    for _, source in ipairs(sources or {}) do
        local said, why, kind, key, zone = source[1], source[2], source[3], source[4], source[5]
        add(rows, {text = said, size = 9, indent = 30, tight = true})
        if why ~= '' then add(rows, {text = why, color = 'mute', size = 9, indent = 30, tight = true}) end
        if kind == 'quest' then
            add(rows, {buttons = {{'Open quest', function() app.open(key) end}}})
        elseif kind ~= '' then
            add(rows, {buttons = {{'Where and how to get there', function() show_source(app, kind, key, zone) end}}})
        end
    end
    if not sources then add(rows, {text = "Where it comes from is not in the guide's data.", color = 'mute', size = 9, indent = 30}) end
    add(rows, {buttons = {{'BG Wiki', function() app.open_url(links.url(name)) end}}})
end

local function gear_rows(app, rows, found)
    if found.need ~= '' then add(rows, {text = found.need, color = 'mute', size = 9, indent = 20, tight = true}) end
    for _, item in ipairs(found.items) do
        local name, base = item[1], (item[1]:gsub(' %(.*%)$', ''))
        local key = 'piece ' .. found.name .. ' ' .. name
        add(rows, {text = (app.view.open[key] and '- ' or '+ ') .. name, right = item[2] and 'have' or '',
                   color = item[2] and 'ok' or 'mute', size = 9, indent = 20, tight = true, call = function()
            app.view.open[key] = not app.view.open[key]
            app.redraw()
        end})
        if app.view.open[key] then source_rows(app, rows, base, found.from[base]) end
    end
    add(rows, {buttons = {{'BG Wiki', function() app.open_url(found.wiki) end}}})
end

local function upgrade_rows(app, rows, found, all)
    local head_row = {text = found.name, right = found.note, indent = 10, tight = true,
                      color = found.done and 'ok' or found.done == nil and 'mute' or 'ink'}
    if found.places then      -- a map you miss: its name leads to where it is got
        head_row.text = ui.linked(found.name, {{1, #found.name}})
        head_row.links = {function() app.find_item(found.name, found.places) end}
    end
    add(rows, head_row)
    if found.need ~= '' then add(rows, {text = found.need, color = 'mute', size = 9, indent = 20, tight = true}) end
    for _, item in ipairs(found.items) do
        add(rows, {text = item[1], right = item[2] and 'carried' or '', color = item[2] and 'ok' or 'mute', size = 9, indent = 20, tight = true})
    end
    local buttons = {}
    if found.quest then buttons[1] = {'Open quest', function() app.open(found.quest) end} end
    if found.wiki then buttons[#buttons + 1] = {'BG Wiki', function() app.open_url(found.wiki) end} end
    if buttons[1] then add(rows, {buttons = buttons}) end
end

function pages.upgrades(app)
    local view = app.view
    local game = app.progress and character_now(app)
    if not game then return {note('Log in to see what your character can still get.')}, 'Upgrades' end
    local function show_all(value)
        return function()
            view.all_upgrades = value
            app.redraw()
        end
    end
    local rows = {{text = 'Show', buttons = {{'Missing', show_all(false), not view.all_upgrades}, {'All', show_all(true), view.all_upgrades == true}}}}
    local function place(label, key)
        local on = app.memory[key] ~= false
        return {function()
            app.memory[key] = not on
            app.changed()
        end, check = true, on = on, label = label}
    end
    if story.has_words() then add(rows, {text = "Don't sell", buttons = {place('In inventory', 'keep_inventory'), place('In storage', 'keep_storage')}}) end
    game.places = {inventory = app.memory.keep_inventory ~= false, storage = app.memory.keep_storage ~= false}
    if not next(app.progress.quests) then add(rows, note('The game has not sent your quest log yet: change zones once.')) end
    local gather = upgrades.gather(game)
    if gather then add(rows, note(gather)) end
    for _, found in ipairs(upgrades.sections(game)) do
        local have, open = 0, 0
        for _, row in ipairs(found.rows) do
            if row.done then have = have + 1 elseif row.done == nil then open = open + 1 end
        end
        local count = ''
        if found.counted then
            count = open == #found.rows and 'not known yet' or ('%d of %d%s'):format(have, #found.rows, open > 0 and ', ' .. open .. ' not known' or '')
        end
        fold(app, 'up ' .. found.id, found.name, count, rows, function()
            if found.note then add(rows, note(found.note)) end
            local shown = 0
            for _, row in ipairs(found.rows) do
                if view.all_upgrades or not found.counted or not row.done then
                    shown = shown + 1
                    if row.gear then      -- closed to its name and how many pieces you have
                        fold(app, 'gear ' .. row.name, row.name, row.note, rows, function() gear_rows(app, rows, row) end)
                    else
                        upgrade_rows(app, rows, row)
                    end
                end
            end
            if shown == 0 then add(rows, note('Nothing missing.')) end
        end)
    end
    return rows, 'Upgrades'
end

function pages.settings(app)
    local memory = app.memory
    local function choose(key, value)
        return function()
            memory[key] = value
            app.changed()
        end
    end
    -- A setting that is on unless switched off. after: what else switching it does.
    local function toggle(text, key, after)
        local function switch(value)
            return function()
                memory[key] = value
                if after then after() end
                app.changed()
            end
        end
        return {text = text, wrap = true, buttons = {{'On', switch(true), memory[key] ~= false, 40},
                                                     {'Off', switch(false), memory[key] == false, 40}}}
    end
    local styles = {}
    for _, choice in ipairs(skin.list) do
        styles[#styles + 1] = {choice[2], choose('style', choice[1]), skin.name == choice[1]}
    end
    local sizes = {{}, {}}      -- two rows: all of them don't fit in the narrowest window
    for index, scale in ipairs(ui.sizes) do
        table.insert(sizes[index <= 3 and 1 or 2], {('%d%%'):format(scale * 100 + 0.5), function() app.set_scale(scale) end,
                                                    ui.scale == scale, 48})
    end
    local speed, timed, least = pace.measured()
    local own = pace.own(memory.reading_wpm)
    local timing
    if own then
        local measured = memory.timing ~= false and speed and (' Measured: %d.'):format(speed + 0.5) or ''
        timing = ('Reading times count %d words a minute, as you set.'):format(own) .. measured
    elseif memory.timing == false then timing = 'Off: reading times count 200 words a minute.'
    elseif speed then timing = ('Your speed: %d words a minute, from your last %d cutscenes.'):format(speed + 0.5, timed)
    else timing = ('%d of %d cutscenes timed. Until then reading times count 200 words a minute.'):format(timed, least) end
    local function limits() pace.options(memory.reading_wpm, memory.count_slow, memory.count_fast) end
    -- A setting that is off unless switched on.
    local function opt_in(text, key)
        local function switch(value)
            return function()
                memory[key] = value
                limits()
                app.changed()
            end
        end
        return {text = text, wrap = true, buttons = {{'On', switch(true), memory[key] == true, 40},
                                                     {'Off', switch(nil), not memory[key], 40}}}
    end
    local typing = field.focused()
    local typed = typing and (app.view.wpm or '') .. '_' or own and tostring(own) or 'Measured'
    local speed_row = {text = 'Your reading speed', wrap = true, buttons = {{typed, app.type_speed, typing, 90}}}
    if own and not typing then
        speed_row.buttons[2] = {'Clear', function()
            memory.reading_wpm = nil
            limits()
            app.changed()
        end}
    end
    local rows = {
        head('Window'),
        {text = 'Style', buttons = styles},
        {text = 'Size', buttons = sizes[1], tight = true},
        {text = '', buttons = sizes[2]},
        gap(),
        head('Quests'),
        {text = 'Extra step icons', wrap = true,
         buttons = {{'On', choose('step_icons', true), memory.step_icons == true, 40},
                    {'Off', choose('step_icons', nil), not memory.step_icons, 40}}},
        note("In the list of steps: two arrows for another zone, swords for a battle, a bag for something to bring (green once you have it), an hourglass for a wait and a clock with the cutscene's length."),
        toggle('Time cutscenes for reading times', 'timing', function() pace.set(memory.timing ~= false) end),
        note(timing),
        speed_row,
        opt_in('Count cutscenes slower than 50 words a minute', 'count_slow'),
        opt_in('Count cutscenes faster than 400 words a minute', 'count_fast'),
        note(typing and 'Words a minute, 10 to 2000. The game gets no keys until you press Enter or Esc, or click.'
             or 'Type your speed, or have very slow or fast reading counted too.'),
    }
    if story.has_words() then
        for index, row in ipairs(rows) do
            if row.text == 'Extra step icons' then
                table.insert(rows, index, {text = 'Step text', buttons = {{'Own', choose('wording', nil), memory.wording ~= 'wiki'},
                             {"BG Wiki's words", choose('wording', 'wiki'), memory.wording == 'wiki'}}})
                break
            end
        end
    end
    add(rows,
        -- Always there, as in the app: what is saved but outside the limits isn't counted, and is reset too.
        {text = '', buttons = {{'Reset read speed', function()
            pace.reset()
            app.changed()
        end}}},
        gap(),
        head('Map'),
        {text = 'Zoom map to your route', wrap = true,
         buttons = {{'On', choose('zoom_route', true), memory.zoom_route == true, 40},
                    {'Off', choose('zoom_route', nil), not memory.zoom_route, 40}}},
        note('Shows only the part with you, the goal and the way between. The mouse wheel still zooms, until the goal changes.'))
    if memory.zoom_route then
        add(rows,
            {text = 'Keep zooming in as you get closer', wrap = true,
             buttons = {{'On', choose('zoom_close', true), memory.zoom_close == true, 40},
                        {'Off', choose('zoom_close', nil), not memory.zoom_close, 40}}},
            note('Zooms in further, in smaller steps, the nearer you are to the goal: up to eight times.'))
    end
    add(rows,
        toggle('Show dangers on map', 'dangers'),
        {text = "Only show monsters on map where you can't ride", wrap = true,
         buttons = {{'On', choose('dangers_on_foot', true), memory.dangers_on_foot == true, 40},
                    {'Off', choose('dangers_on_foot', nil), not memory.dangers_on_foot, 40}}},
        note('Notorious Monsters (purple) and monsters above your level (orange). Point at one for its name. Positions come from a server emulator.'),
        gap(),
        head('Warnings'),
        toggle('Warn on new day when waiting', 'notify'),
        toggle('Warn when rings run out', 'rings', function() memory.lost = {} end),
        toggle('Warn when Warp Ring is still equipped', 'warp_ring'),
        gap(),
        head('Add-on buttons'),
        toggle('Superwarp button at teleports', 'superwarp_button'),
        toggle('Unload FastCS button at cutscenes', 'fastcs_button'),
        note('Shown only if you have that add-on.'),
        gap(),
        head('Data gathering'),
        note('Help check the guide: send the quests you have completed. The list is saved, and a new issue opens on GitHub for you to submit; it is public, under your GitHub account. No character name or id is in it.'),
        {text = '', buttons = {{'Report completed quests', app.report}}})
    if app.report_note then add(rows, note(app.report_note)) end
    local function link(text, url) return {text, function() app.open_url(url) end} end
    add(rows,
        gap(),
        head('About'),
        note(("Vana'Suite in game, version %s. Free software under the GPL-3.0 licence."):format(_addon.version)),
        note("Step texts marked as BG Wiki's are from BG Wiki, some with changes, under CC BY-NC-SA 3.0. BG Wiki does not endorse this project."),
        {text = '', buttons = {link('BG Wiki', 'https://www.bg-wiki.com/ffxi/Main_Page'),
                               link('Its licence', 'https://creativecommons.org/licenses/by-nc-sa/3.0/')}},
        {text = '', buttons = {link('Project page', report.project), link('Report a problem', report.bug)}})
    return rows, 'Settings'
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

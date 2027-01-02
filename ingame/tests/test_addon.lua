-- Runs the add-on against a stand-in for Windower and a made-up game folder (no game data): luajit tests/test_addon.lua
local repo = arg[0]:match('^(.*)tests/') or './'
local addon = repo .. 'vanasuite/'
package.path = addon .. '?.lua;' .. package.path
local sqlite3 = dofile(repo .. 'tests/sqlite3.lua')
package.preload.sqlite3 = function() return sqlite3 end

local root = os.tmpname()
os.remove(root)
assert(os.execute('mkdir -p "' .. root .. '/game/ROM/0" "' .. root .. '/addon"'))
assert(os.execute('cp "' .. addon .. 'guide.db" "' .. root .. '/addon/"'))
-- NO_WIKI=1 runs it as Windower's copy, which has no bg-wiki/.
local wiki = not os.getenv('NO_WIKI')
if wiki then assert(os.execute('cp -r "' .. addon .. 'bg-wiki" "' .. root .. '/addon/"')) end

local function le16(n) return string.char(n % 256, math.floor(n / 256) % 256) end
local function le32(n) return le16(n % 65536) .. le16(math.floor(n / 65536)) end
local function put(path, data)
    local file = assert(io.open(root .. '/game/' .. path, 'wb'))
    file:write(data)
    file:close()
end

-- Zones 87 and 88 with one map each, scales 0.8 and 0.2, the middle of the zone in the middle of the map. Zone 87's image is file 5312.
local function entry(zone, index) return le16(zone) .. '\0\1\1\1' .. le16(0) .. le16(index) .. le16(65280) .. le16(65280) end
local anchor = '\87\0\0\1\1\4' .. ('\0'):rep(2) .. le16(0) .. le16(65280) .. le16(65280)
put('FFXiMain.dll', ('\0'):rep(32) .. anchor .. entry(88, 1) .. entry(82, 1) .. ('\0'):rep(32))
-- Files 5907 and 6507 are zone 87's event scripts and dialog.
put('VTABLE.DAT', ('\0'):rep(5312) .. '\1\1' .. ('\0'):rep(593) .. '\1' .. ('\0'):rep(599) .. '\1')
put('FTABLE.DAT', ('\0'):rep(5312 * 2) .. le16(3) .. le16(6) .. ('\0'):rep(593 * 2) .. le16(4) .. ('\0'):rep(599 * 2) .. le16(5))
-- One actor with event 1, which says line 0 (0x1D with constant 0) and ends, and event 2, which first
-- waits a minute (0x1C with constant 1, 3600 ticks). Event 3 first waits for animation 'cam1' of file 5012 + 301.
local say = '\29' .. le16(32768) .. '\0'
local script = le32(5) .. le32(3) .. le16(0) .. le16(4) .. le16(11) .. le16(1) .. le16(2) .. le16(3)
    .. le32(3) .. le32(0) .. le32(3600) .. le32(301)
    .. le32(30) .. say .. '\28' .. le16(32769) .. say .. '\160' .. le16(32770) .. le32(5) .. le32(5) .. 'cam1' .. say
put('ROM/0/4.DAT', le32(1) .. le32(#script) .. script)
local dialog = le32(4) .. ('word '):rep(400)
put('ROM/0/5.DAT', le32(#dialog) .. dialog:gsub('.', function(c) return string.char((c:byte() + 128) % 256) end))
local palette = ('\10\20\30\128'):rep(256)
local pixels = ('\5'):rep(16)
put('ROM/0/3.DAT', 'm_087_00' .. le32(40) .. le32(4) .. le32(4) .. ('\0'):rep(28) .. ('\0'):rep(4) .. palette .. pixels)

put('ROM/0/6.DAT', 'm_082_00' .. le32(40) .. le32(4) .. le32(4) .. ('\0'):rep(28) .. ('\0'):rep(4) .. palette .. pixels)

local events, prims, texts, said, opened = {}, {}, {}, nil, nil
local sent = {}       -- commands given to Windower
local logged_in = {id = 7, name = 'Tester', main_job = 'WAR', main_job_id = 1, main_job_level = 75, jobs = {WAR = 75},
                   skills = {sword = 200}, merits = {max_hp = 3}}
local bag = {max = 80, {id = 500, count = 12}}
local stores = {}       -- the other bags, by number
local key_items = {}
package.preload.resources = function()
    return {zones = {[87] = {en = 'Test Zone'}}, items = {[500] = {en = 'Test Item'}}, item_descriptions = {[500] = {en = 'Made up.'}},
            jobs = {{en = 'Warrior', ens = 'WAR'}}, skills = {{en = 'Sword', category = 'Combat'}},
            key_items = {[385] = {en = 'map of Davoi', category = 'Magical Maps'}}}
end
_addon = {}
windower = {
    addon_path = root .. '/addon/', ffxi_path = root .. '/game/', windower_path = root .. '/none/',
    register_event = function(name, call) events[name] = call end,
    add_to_chat = function(_, text) said = text end,
    open_url = function(url) opened = url end,
    send_command = function(line) sent[#sent + 1] = line end,
    packets = {last_incoming = function(id)
        if id == 0x056 then return ('\0'):rep(36) .. '\80\0' end                  -- the log of one kind of quest
        if id == 0x063 then return '\0\0\0\0\6\0\0\0' .. ('\1'):rep(64) end          -- your teleporters
    end},
    dir_exists = function() return false end,
    create_dir = function(path) os.execute('mkdir -p "' .. path .. '"') end,
    get_windower_settings = function() return {ui_x_res = 1920, ui_y_res = 1080} end,
    ffxi = {
        get_info = function() return {zone = 87, time = 720} end,
        get_mob_by_target = function() return {x = 100, y = -100, facing = 0} end,
        get_player = function() return logged_in end,
        get_bag_info = function() return {count = 1, max = 80} end,
        get_key_items = function() return key_items end,
        get_spells = function() return {} end,
        get_items = function(which, index)
            if index then return bag[index] end
            if which == 0 then return bag end
            if which then return stores[which] or {} end
            return {gil = 1234567, inventory = bag, equipment = {main = 1, main_bag = 0}}
        end,
    },
}
local made_count = 0
local function objects(made)
    return setmetatable({}, {__index = function(_, call)
        return function(name, ...)
            if call == 'create' then
                assert(not made[name], name)
                made_count = made_count + 1
                made[name] = {order = made_count}
            elseif call == 'delete' then made[name] = nil
            else made[name][call] = {...} end
        end
    end})
end
windower.prim, windower.text = objects(prims), objects(texts)
dofile(addon .. 'vanasuite.lua')
local own_story = package.loaded['lib/story']       -- the add-on's own: a later test loads it anew

local function command(...) events['addon command'](...) end
local function mouse(kind, x, y, delta) return events.mouse(kind, x, y, delta or 0, false) end
local function frames(count)     -- a route is planned over a number of frames
    for _ = 1, count or 2000 do events.prerender() end
end
local function click(x, y)
    assert(mouse(1, x, y) == true)
    assert(mouse(2, x, y) == true)
end
local function visible(object) return not object.set_visibility or object.set_visibility[1] end
local function words(object)     -- as read, without the colours of links
    return (object.set_text[1]:gsub('\\cs%([%d,]+%)', ''):gsub('\\cr', ''))
end
local function text(wanted)     -- the highest on the screen, so a run is always the same
    local found
    for _, object in pairs(texts) do
        if words(object):find(wanted, 1, true) and visible(object) then
            local at, best = object.set_location, found and found.set_location
            if not best or at[2] < best[2] or at[2] == best[2] and at[1] < best[1] then found = object end
        end
    end
    return found
end
local function labelled(wanted)      -- a text that is exactly this
    for _, object in pairs(texts) do
        if words(object) == wanted and visible(object) then return object end
    end
end
local function need(wanted) return assert(text(wanted), 'no text: ' .. wanted) end
local function press(wanted)
    local at = need(wanted).set_location
    click(at[1] + 2, at[2] + 5)
end
local function tick()    -- the step's checkbox
    local box
    for _, object in pairs(prims) do
        if object.set_texture and object.set_texture[1]:find('icons/check.png', 1, true) and visible(object) then box = object end
    end
    local at = assert(box, 'no box').set_position
    click(at[1] + 2, at[2] + 2)
end
local function image(ending)
    for _, object in pairs(prims) do
        if object.set_texture and object.set_texture[1]:sub(-#ending) == ending then return object end
    end
end
-- The window's own rectangles: the background and the title bar.
local function window()
    local back, title = prims.vanasuite_1, prims.vanasuite_2
    return back.set_position[1], back.set_position[2], back.set_size[1], back.set_size[2], title
end
local function wheel(times)
    local x, y, w, h = window()
    for _ = 1, times do assert(mouse(10, x + w / 2, y + h - 60, -1) == true) end
    events.prerender()      -- the first notch is drawn at once, the rest at the next frame
end

events.load()
-- What the game sent before a reload is kept right away.
assert(require('lib/store').load(root .. '/addon/data/memory-7.lua').teleports == ('01'):rep(64))
-- The window opens by itself once you are in a zone.
assert(not next(prims))
events.prerender()
local x, y, w, h = window()
assert(w == 440 and h == 720 and x == 1920 - 440 - 20 and y == 40, said)

-- Under the map: how long the way takes.
frames()
need('ETA ')
-- The map: converted, with you on it.
local shown_map = assert(image('87-1.bmp'), 'no map')
local file = assert(io.open(shown_map.set_texture[1], 'rb'))
local data = file:read('*a')
file:close()
assert(data:sub(1, 2) == 'BM' and #data == 1078 + 16 and data:sub(55, 58) == '\10\20\30\0' and data:sub(-16) == pixels)
local arrow, scale = assert(image('me4.png'), 'arrow facing east'), shown_map.set_size[1] / 512
assert(math.abs(arrow.set_position[1] + 10 - shown_map.set_position[1] - 336 * scale) < 0.01)
command('h-7')
local square
for _, object in pairs(prims) do
    if object.set_color[1] == 90 then square = object end
end
assert(square and math.abs(square.set_position[1] - image('87-1.bmp').set_position[1] - 240.5 * scale) < 0.01)

-- The mouse over the map lights up the square under it and names it; away from the map it is gone.
do
    local at = image('87-1.bmp').set_position
    mouse(0, at[1] + 240.5 * scale + 2, at[2] + 240.5 * scale + 2)
    assert(labelled('H-8') or labelled('H-7'), 'no name for the square under the mouse')
    mouse(0, at[1] - 5, at[2] - 5)
    assert(not labelled('H-8') and not labelled('H-7'))
end

-- The wheel over the map shows a part of it, around the point under the mouse; you and the square stay on their places.
do
    local function centre() local at = image('me4.png').set_position return at[1] + 10, at[2] + 10 end
    local function turn(x, y, delta)
        assert(mouse(10, x, y, delta) == true)
        events.prerender()
    end
    local function shown(name)
        local of
        for _, object in pairs(prims) do
            if object.set_texture and object.set_texture[1]:find(name, 1, true) then of = object end
        end
        assert(of, 'no ' .. name)
        local file = assert(io.open(of.set_texture[1], 'rb'))
        local data = file:read('*a')
        file:close()
        return data, of
    end
    local me_x, me_y = centre()
    turn(me_x, me_y, 1)
    local part = shown('87-1-2x-')
    assert(part:sub(1, 2) == 'BM' and #part == 1078 + 4)
    local x2, y2 = centre()
    assert(math.abs(x2 - me_x) < 17 * scale and math.abs(y2 - me_y) < 17 * scale, 'the point under the mouse moved')
    turn(me_x, me_y, 1)
    assert(#shown('87-1-4x-') == 1078 + 1)
    turn(me_x, me_y, 1) turn(me_x, me_y, 1)         -- eight times is the closest
    shown('87-1-8x-')
    for _ = 1, 4 do turn(me_x, me_y, -1) end
    assert(image('87-1.bmp'), 'not whole again')
    local back_x, back_y = centre()
    assert(math.abs(back_x - me_x) < 0.01 and math.abs(back_y - me_y) < 0.01)

    -- The top left quarter: the top rows, which a BMP has last. You are east of it.
    local at = shown_map.set_position
    turn(at[1] + 1, at[2] + 1, 1)
    part = shown('87-1-2x-0-0')
    assert(part:sub(1079) == pixels:sub(9, 10) .. pixels:sub(13, 14))
    assert(image('me4.png').set_visibility[1] == false, 'you are outside the part in view')
    turn(at[1] + 1, at[2] + 1, -1)
    assert(image('me4.png').set_visibility[1] == true)

    -- A DDS is cut in blocks of 4 by 4 pixels, top row first.
    local map = require('lib/map')
    local function le32(value) return string.char(value % 256, math.floor(value / 256) % 256, 0, 0) end
    local blocks = {}
    for index = 1, 16 do blocks[index] = string.char(index):rep(16) end
    local dds = root .. '/addon/data/big.dds'
    local file = assert(io.open(dds, 'wb'))
    file:write('DDS ', le32(124), le32(0), le32(16), le32(16), le32(256), ('\0'):rep(104), table.concat(blocks))
    file:close()
    file = assert(io.open(map.crop(dds, 256, 256, 2), 'rb'))
    local cut = file:read('*a')
    file:close()
    assert(cut:sub(13, 24) == le32(8) .. le32(8) .. le32(64))
    assert(cut:sub(129) == blocks[11] .. blocks[12] .. blocks[15] .. blocks[16])
end

-- Where a picture's grid lines are is read from it: Remapster's map pack has them half a pixel from the game's.
do
    local map = require('lib/map')
    local function le32(value) return string.char(value % 256, math.floor(value / 256) % 256, 0, 0) end
    local grid_shift
    for number = 1, 20 do
        local name, value = debug.getupvalue(map.image, number)
        if name == 'grid_shift' then grid_shift = value end
    end
    local function bmp(at)      -- 512 by 512, dark lines through pixel at + 32n
        local row, rows = {}, {}
        for x = 0, 511 do row[x + 1] = (x - at) % 32 == 0 and '\1' or '\0' end
        row = table.concat(row)
        for line = 0, 511 do rows[line + 1] = (511 - line - at) % 32 == 0 and ('\1'):rep(512) or row end
        return 'BM' .. ('\0'):rep(16) .. le32(512) .. le32(512) .. ('\0'):rep(28) .. ('\200'):rep(4) .. ('\40'):rep(1020)
            .. table.concat(rows)
    end
    for at, shift in pairs({[16] = 0, [15] = -1}) do
        local found = grid_shift(bmp(at), 'bmp')
        assert(found[1] == shift and found[2] == shift, at .. ': ' .. found[1] .. ' ' .. found[2])
    end
end

-- Framing: the smallest part that holds the way, kept while it fits, and left alone after the wheel.
do
    local zoom = require('lib/zoom')
    local view = zoom.new()
    zoom.on(view, 'a')
    local function shows(side, x, y)
        assert(512 / view.times == side and view.x == x and view.y == y, ('%g %d %d'):format(512 / view.times, view.x, view.y))
    end
    assert(zoom.frame(view, 'goal', {{100, 100}, {260, 140}}))
    shows(256, 64, 0)
    assert(not zoom.frame(view, 'goal', {{130, 110}, {260, 140}}), 'moved at a step')
    assert(zoom.frame(view, 'goal', {{240, 130}, {260, 140}}), 'not closer')
    shows(128, 192, 64)
    assert(zoom.frame(view, 'goal', {{-20, 0}, {600, 512}}))        -- off the map counts as its edge
    shows(512, 0, 0)
    assert(zoom.frame(view, 'goal', {{300, 300}, {500, 500}}))
    shows(320, 192, 192)
    assert(zoom.turn(view, true, 0.5, 0.5))         -- the wheel's next size up, and no framing after it
    assert(view.times == 2 and not zoom.frame(view, 'goal', {{10, 10}, {20, 20}}))
    assert(zoom.frame(view, 'other', {{10, 10}, {20, 20}}), 'a new goal frames again')
    shows(128, 0, 0)
    assert(zoom.unframe(view), 'the whole map needs a redraw')
    assert(not zoom.unframe(view), 'already whole')
    shows(512, 0, 0)
    -- Keeping on zooming: smaller steps as you get closer, down to an eighth of the map; off goes back to a quarter.
    local goal = {260, 140}
    for _, at in ipairs({{100, 128}, {180, 96}, {200, 96}, {230, 64}, {260, 64}}) do
        zoom.frame(view, 'near', {{at[1], 140}, goal}, true)
        if at[1] > 100 then assert(512 / view.times == at[2], ('%d: %g'):format(at[1], 512 / view.times)) end
        local x, y, seen = zoom.point(view, goal[1], goal[2], 512)
        assert(seen, 'goal out of view')
    end
    assert(zoom.turn(view, false, 0.5, 0.5) and view.times == 4, 'the wheel from eight times')
    assert(zoom.turn(view, true, 0.5, 0.5) and view.times == 8, 'and back')
    -- A way of 44 of the map's pixels, coming from a quarter of the map: an eighth holds it.
    zoom.unframe(view)
    zoom.frame(view, 'way', {{260, 140}, {340, 140}}, true)
    zoom.frame(view, 'way', {{296, 154}, {340, 140}}, true)
    assert(view.times == 8, view.times)
    zoom.unframe(view)
    zoom.frame(view, 'near', {goal, goal}, true)
    shows(64, 232, 112)
    -- The corner of a zoomed map: your square and the squares whose middle is in view.
    assert(zoom.coords(view, 260, 140) == '(H-4) \194\183 H-I 4-5', zoom.coords(view, 260, 140))
    assert(zoom.coords(view) == 'H-I 4-5', zoom.coords(view))
    assert(zoom.coords({times = 4, x = 64, y = 64}, 4, 140) == 'B-F 2-6')     -- off the map: no square
    assert(zoom.coords({times = 1, x = 0, y = 0}, 260, 140) == nil, 'on the whole map')
    zoom.frame(view, 'near', {goal, goal})
    shows(128, 192, 64)
end

-- A zoomed map is dragged, within the map, and then no longer follows you or frames until another goal.
do
    local zoom = require('lib/zoom')
    local view = zoom.new()
    assert(not zoom.drag(view, 0, 0, 0.5, 0.5), 'the whole map moved')
    zoom.frame(view, 'goal', {{300, 300}, {310, 310}})
    local from_x, from_y = view.x, view.y
    assert(zoom.drag(view, from_x, from_y, 0.5, -0.5) and view.x == from_x - 64 and view.y == from_y + 64, view.x)
    assert(not zoom.follow(view, view.x + 1, view.y + 1) and not zoom.frame(view, 'goal', {{10, 10}}), 'moved back')
    zoom.drag(view, from_x, from_y, 9, 9)
    assert(view.x == 0 and view.y == 0, 'dragged off the map')
    assert(zoom.frame(view, 'other', {{300, 300}}), 'a new goal frames again')
end

-- //qcm next goes round the zone's maps, here with a second one made up.
do
    local maps = require('lib/map').zone(87)
    maps[2] = maps[1]
    for _, wanted in ipairs({'Map 2/2', 'Map 1/2', 'Map 2/2', 'Map 1/2'}) do
        command('next')
        need(wanted)
    end
    maps[2] = nil
    command('')
end

-- A click that ends the typing leaves the results scrolled where they were.
do
    command('find', 'the')
    press('the')
    events.prerender()
    wheel(5)
    assert(not text('The Basics ('))
    local x, y = window()
    click(x + 100, y + 10)
    events.prerender()
    assert(not text('The Basics ('), 'the list jumped to the top')
    command('go')
    for index = #sent, 1, -1 do sent[index] = nil end
end

-- No bar at the bottom.
assert(not text('WAR75') and not text('Bag '))

-- A quest: tick a step, read it back, undo, and keep it in the file.
-- With nothing done the whole story starts where it came out, not at Wings of the Goddess.
need('Smash the Orcish Scouts')
wheel(20) need('change zones once')
assert(not text('Your choice') and not text('Back to the story'))
local function quest_title()
    local story = require('lib/story')
    local saved = require('lib/store').load(root .. '/addon/data/memory-7.lua')
    return story, saved
end
local story = quest_title()
command('find', 'crystalline', 'prophecy')
press('A Crystalline Prophecy (Crystalline Prophecy 1)')
frames()
need('Go to ')
wheel(20)
tick()
local _, saved = quest_title()
assert(saved.ticks['a-crystalline-prophecy'] == 1 and saved.quest == 'a-crystalline-prophecy')
need('Quest complete')
wheel(20)
press(require('lib/story').details(story.by_id['a-crystalline-prophecy']).steps[1].title:sub(1, 12))
frames()
press('Continue from here')
assert(select(2, quest_title()).ticks['a-crystalline-prophecy'] == 0)
wheel(20)
press('Open BG Wiki')
assert(opened:find('bg-wiki.com', 1, true))

-- Every quest's data loads, and so does every page.
for _, quest in ipairs(story.list()) do
    local details = assert(story.details(quest), quest.id)
    assert(#details.steps == quest.steps, quest.id)
end
do      -- a mission's text names the quests of the chosen line
    local mission = story.by_id['in-the-name-of-the-father']
    local text = story.details(mission).steps[1].text
    local function told(campaign, words) return story.told(words, mission, {campaign = campaign}, {quests = {}}) end
    assert(told('bastok', text) == text)
    assert(told('sandoria', text):find('In a Haze of Glory must be finished first', 1, true))
    assert(told('windurst', text):find('A Feast for Gnats must be finished first', 1, true))
    assert(told('sandoria', "Bastok's quests come next") == "San d'Oria's quests come next")
    assert(story.told(text, story.by_id['fire-in-the-hole'], {campaign = 'sandoria'}, {quests = {}}) == text)
end
do      -- done with everything in Wings of the Goddess but the other nations' lines: never sent to those
    local theirs, bits, progress = {}, {}, {quests = {}, events = {}, key_items = {}, items = {}}
    for _, id in ipairs({'gifts-of-the-griffon', 'the-tigress-stirs'}) do theirs[story.by_id[id].campaign] = true end
    for _, quest in ipairs(story.list()) do
        if quest.exp == 'wotg' and quest.done_bit and not theirs[quest.campaign] then
            bits[quest.done_log] = bits[quest.done_log] or {}
            bits[quest.done_log][quest.done_bit] = true
        end
    end
    for log, set in pairs(bits) do
        local flags = {}
        for byte = 0, 127 do
            local value = 0
            for bit = 0, 7 do if set[byte * 8 + bit] then value = value + 2 ^ bit end end
            flags[#flags + 1] = ('%02x'):format(value)
        end
        progress.quests[tostring(log)] = table.concat(flags)
    end
    assert(story.completed(story.by_id['bonds-of-mythril'], progress))
    local memory = {expansion = 'wotg', ticks = {}}
    local nextq = story.next(memory, progress)
    assert(not theirs[nextq.campaign], nextq.id)
    assert(not story.mine(story.by_id['gifts-of-the-griffon'], memory, progress))
end
do      -- the next quest after one of your line is not another nation's, so its wait is told
    local waits = require('lib/waits')
    local valor = story.by_id['better-part-of-valor']
    local progress = {quests = {}, events = {}, key_items = {}, items = {}}
    local flags = {}
    for _, id in ipairs({'the-fighting-fourth', valor.id}) do
        local quest = story.by_id[id]
        local log, byte = tostring(quest.done_log), math.floor(quest.done_bit / 8)
        flags[log] = flags[log] or {}
        flags[log][byte] = (flags[log][byte] or 0) + 2 ^ (quest.done_bit % 8)
    end
    for log, bytes in pairs(flags) do
        local text = {}
        for byte = 0, 127 do text[#text + 1] = ('%02x'):format(bytes[byte] or 0) end
        progress.quests[log] = table.concat(text)
    end
    local memory = {ticks = {}}
    assert(story.after(valor, memory, progress).id == 'fires-of-discontent')
    local ahead = waits.ahead(valor, valor.steps - 1, memory, progress)
    assert(ahead == 'Wait ahead: after this quest, Fires of Discontent needs a new game day and a zone change.', ahead)
end
do      -- optional steps left over hold their quest only while its nation is the one followed
    local progress = {quests = {['65535'] = '01000000' .. ('00'):rep(28)}, events = {}, key_items = {}, items = {}}
    local memory = {ticks = {}, after = 'bonds-of-mythril'}
    assert(story.current(memory, progress).id == 'bonds-of-mythril')
    memory.campaign = 'sandoria'
    assert(story.current(memory, progress).id ~= 'bonds-of-mythril')
    memory.campaign = 'bastok'      -- and back: still there
    assert(story.current(memory, progress).id == 'bonds-of-mythril')
    memory.after = 'xarcabard-land-of-truths'       -- a Bastok mission
    assert(story.current(memory, progress).id == memory.after)
    memory.home = 'sandoria'
    assert(story.current(memory, progress).id ~= memory.after)
end
local pages = require('lib/pages')
local nothing = {quests = {}, events = {}, key_items = {}, items = {}}
local app = {memory = {ticks = {}, marks = {}, logs = {}, events = {}}, view = {open = {}, scroll = {}}, res = require('resources'),
             zone = 87, progress = nothing, quest = story.list()[1],
             current_plan = function() end, destination = function() end, holdings = function() return {} end, slots = function() return {} end,
             linked = function(words) return words, {} end, named = function(name) return name, {} end}
app.view.link = {name = 'Test Zone'}
for name, page in pairs(pages) do
    if name ~= 'zone_name' and name ~= 'zones_like' then assert(#page(app) > 0, name) end
end

-- Expansions: a completed one's line is green, name and count.
do
    local story = require('lib/story')
    local ticks = {}
    for _, quest in ipairs(story.list()) do
        if quest.exp == 'acp' then ticks[quest.id] = quest.steps end
    end
    app.memory.ticks = ticks
    local green = 0
    for _, row in ipairs(pages.expansions(app)) do
        if row.color == 'ok' then
            green = green + 1
            assert(row.text == 'A Crystalline Prophecy' and row.right_color == 'ok', row.text)
        end
    end
    assert(green == 1, green)
    app.memory.ticks = {}
end

-- The sidebar: each icon opens its page.
local function quest_button()
    local back = require('lib/skin')
    assert(back.name == 'mythril')
    local x, y = window()
    click(x + 20, y + 30 + 8 + 48 + 10)       -- second in the sidebar, under the search
end
local function icon(name)
    local at = assert(image(name .. '-mythril.png') or image(name .. '-mythril-on.png'), name).set_position
    click(at[1] + 5, at[2] + 5)
end
icon('tour') need('Teleports route')
icon('upgrades') need('Missing') need('Storage')
if wiki then      -- a gear set opens to its pieces, and a piece to where it comes from
    logged_in.jobs.WAR = 99
    icon('upgrades') icon('upgrades')
    press('+ Gear sets: Warrior')
    press('+ Disaster, Mid buff')
    press('+ Moonshade Earring')
    need('Quest or mission: Lest We Forget') need('Open quest')
    press('- Moonshade Earring')
    press('- Disaster, Mid buff')
    press('- Gear sets: Warrior')
    logged_in.jobs.WAR = 75
end
icon('settings')
if wiki then
    press("BG Wiki's words")
    assert(select(2, quest_title()).wording == 'wiki')
else
    assert(not labelled("BG Wiki's words"))
end
icon('find') need('Search')

-- The search field: a click blocks the keyboard for the game, typing searches, Enter gives it back.
do
    local function key(dik, down) return events.keyboard(dik, down, 0, false) end
    local function tap(dik)
        local taken = key(dik, true)
        key(dik, false)
        events.prerender()
        return taken
    end
    assert(not tap(0x22) and #sent == 0)                    -- not typing: the key is the game's
    command('find')
    press('Click here and type a name')
    events.prerender()
    assert(sent[1] == 'keyboard_blockinput 1' and #sent == 1)
    for _, dik in ipairs({0x22, 0x31, 0x18, 0x26, 0x12, 0x2D}) do assert(tap(dik)) end     -- gnolex
    assert(tap(0x0E))                                       -- Backspace
    need('gnole_') need('Gnole')
    press('gnole_')                                         -- a click in the field keeps the block
    events.prerender()
    assert(#sent == 1)
    assert(key(0x1C, true))                                 -- Enter: given back once it is up
    events.prerender()
    assert(#sent == 1 and key(0x1C, false) == true)
    events.prerender()
    assert(sent[2] == 'keyboard_blockinput 0' and #sent == 2)
    need('gnole')
    assert(not tap(0x22) and not text('gnole_'))
    -- A held key keeps the block waiting, a click elsewhere ends the typing, and losing focus lifts it at once.
    key(0x11, true)
    press('gnole')
    assert(#sent == 2)
    key(0x11, false)
    events.prerender()
    assert(sent[3] == 'keyboard_blockinput 1')
    events['lose focus']()
    assert(sent[4] == 'keyboard_blockinput 0')
    press('gnole')
    icon('upgrades')
    events.prerender()
    assert(sent[6] == 'keyboard_blockinput 0' and #sent == 6)
    press('Missing')
    events.prerender()
    assert(#sent == 6)
    icon('find')
    press('Clear')
    events.prerender()
    need('The game gets no keys')
    events['zone change'](87)
    events.prerender()
    assert(sent[#sent] == 'keyboard_blockinput 0')
end

-- A redraw takes over what is there: nothing is made again, so nothing flashes. What it ends up with looks
-- the same as a window drawn from nothing, also in what lies on what.
do
    local function look()
        local out, under = {}, {}
        for _, object in pairs(texts) do
            if visible(object) then
                local at, c = object.set_location, object.set_color
                out[#out + 1] = table.concat({object.set_text[1], at[1], at[2], c[2], c[3], c[4], tostring(object.set_bg_visibility[1])}, ' ')
            end
        end
        table.sort(out)
        local shown_prims = {}
        for _, object in pairs(prims) do
            if visible(object) and object.set_color[1] > 0 then shown_prims[#shown_prims + 1] = object end
        end
        table.sort(shown_prims, function(a, b) return a.order < b.order end)
        for _, o in ipairs(shown_prims) do
            local at, size = o.set_position, o.set_size
            local what = table.concat({o.set_texture and o.set_texture[1] or '', table.concat(o.set_color, ','), at[1], at[2], size[1], size[2]}, ' ')
            for x = math.ceil(at[1] / 8), math.floor((at[1] + size[1] - 0.01) / 8) do
                for y = math.ceil(at[2] / 8), math.floor((at[2] + size[2] - 0.01) / 8) do
                    under[x .. ',' .. y] = (under[x .. ',' .. y] or '') .. '|' .. what
                end
            end
        end
        local points = {}
        for point, stack in pairs(under) do points[#points + 1] = point .. stack end
        table.sort(points)
        return table.concat(out, '\n') .. '\n' .. table.concat(points, '\n')
    end
    local function fresh_is_the_same(what)
        local kept = look()
        command('off')
        command('')
        frames()
        assert(look() == kept, 'differs from a fresh window: ' .. what)
    end
    quest_button()
    frames()
    local made = made_count
    command('')
    assert(made_count == made, 'a redraw made objects again')
    local map_before = assert(image('87-1.bmp')).order
    wheel(3) fresh_is_the_same('scrolled down')
    wheel(20) fresh_is_the_same('at the end')
    local x, y, w, h = window()
    for _ = 1, 4 do mouse(10, x + w / 2, y + h - 60, 1) end
    frames(2) fresh_is_the_same('scrolled up')
    map_before = image('87-1.bmp').order
    wheel(5)
    assert(image('87-1.bmp').order == map_before, 'scrolling made the map again')
    command('a-1') fresh_is_the_same('another square marked')
    local arrow, square = assert(image('me4.png')), nil
    for _, object in pairs(prims) do
        if object.set_color[1] == 90 then square = object end
    end
    assert(arrow.order > square.order, 'the marked square lies over you')
    command('h-7') fresh_is_the_same('a square marked')
    icon('settings') fresh_is_the_same('another page')
    press('Crystal') fresh_is_the_same('another style')
    press('Cartographer') fresh_is_the_same('the third style')
    press('Mythril') fresh_is_the_same('back')
    quest_button()
    frames() fresh_is_the_same('the quest again')
end


-- My teleporters: fold a kind open and mark one.
icon('ports')
press('+ Home Points')
wheel(1)
local exact
for _, object in pairs(texts) do
    if object.set_text[1] == 'Have' and (not exact or object.set_location[2] < exact[2]) then exact = object.set_location end
end
click(exact[1] + 2, exact[2] + 5)
local marked = 0
for _, value in pairs(select(2, quest_title()).marks) do marked = marked + (value and 1 or 0) end
assert(marked == 1)

-- A kind of travel switched off stays off, and is switched on again.
press('Off')
assert(select(2, quest_title()).unused)
local off = 0
for _ in pairs(select(2, quest_title()).unused) do off = off + 1 end
assert(off == 1)
press('On')
assert(not next(select(2, quest_title()).unused))

-- Warp Ring: set at a home point, and taken back.
local function press_warp()
    local first
    for _, object in pairs(texts) do
        local at = object.set_location
        if object.set_text[1] == 'Warp' and (not first or at[2] < first[2]) then first = at end
    end
    click(first[1] + 2, first[2] + 5)
end
press_warp()
local at_home = select(2, quest_title()).warp
assert(at_home and at_home:find('home', 1, true), tostring(at_home))
press_warp()
assert(not select(2, quest_title()).warp)

-- The teleports route: planned over some frames, followed from the quest page, skipped and stopped.
icon('tour')
need('Planning the route...')
for _ = 1, 100000 do
    events.prerender()
    if not text('Planning the route...') then break end
end
read_more = function(wanted)
    for _ = 1, 400 do
        if text(wanted) then return end
        wheel(1)
    end
    error('no text: ' .. wanted)
end
read_more(' of travel.')
press('Start')
frames()
need('Fastest missing teleports route')
need(' left, about ')
need('Next: ')
local before = need(' left, about ').set_text[1]
press('Skip')
assert(next(select(2, quest_title()).tour.skip))
frames()
assert(need(' left, about ').set_text[1] ~= before)
press('List')
read_more('Skipped (1)')
read_more('Put back')
press('Put back')
assert(not next(select(2, quest_title()).tour.skip))
quest_button()
frames()
press('Back to the quest')
assert(not select(2, quest_title()).tour.on)
assert(not text('Fastest missing teleports route'))
icon('ports')

-- Routes: the way to the step's zone, with dots on the map, and a destination of your own.
local function dots()
    local out = {}
    for _, object in pairs(prims) do
        if object.set_color[2] == 194 and object.set_color[3] == 42 and visible(object) then out[#out + 1] = object end
    end
    return out
end
local function read_on(wanted)      -- scroll the quest page until a text shows
    for _ = 1, 40 do
        if text(wanted) then return text(wanted) end
        wheel(1)
    end
    error('no text: ' .. wanted)
end
command('go', 'nowhere at all')
assert(said:find('no zone', 1, true), said)
local travel = require('lib/travel')
travel.zone_name = function(id) return id == 230 and "Southern San d'Oria" or id == 87 and 'Test Zone' or 'zone ' .. id end
local resources = require('resources')
resources.zones[230] = {en = "Southern San d'Oria"}
command('go', 'southern', 'san')
frames()
need('Your own route')
need("Go to Southern San d'Oria")
read_on('Way to ')
read_on('About ')
assert(#dots() > 0, 'no way on the map')
if os.getenv('QC_DUMP') then
    local of = image('87-1.bmp')
    local out = assert(io.open(os.getenv('QC_DUMP'), 'w'))
    for index = 1, 5000 do
        local o = prims['vanasuite_' .. index]
        if o and visible(o) and o.set_size[1] <= 6 then
            out:write(('%d %d %d %d,%d,%d\n'):format(o.set_position[1] - of.set_position[1], o.set_position[2] - of.set_position[2],
                                                    o.set_size[1], o.set_color[2], o.set_color[3], o.set_color[4]))
        end
    end
    out:close()
end
for _, dot in ipairs(dots()) do
    local of = image('87-1.bmp')
    assert(dot.set_position[1] >= of.set_position[1] - 3 and dot.set_position[1] <= of.set_position[1] + of.set_size[1], 'a dot off the map')
end
do      -- the goal's name stands beside the way, not on it
    local goal, names, ui = image('goal.png'), 0, require('lib/ui')
    for _, object in pairs(texts) do
        local at = object.set_location
        if goal and visible(object) and object.set_bg_visibility[1] and math.abs(at[2] - goal.set_position[2]) < 45
                and words(object) ~= 'Notorious' and words(object) ~= 'Above your level' then
            names = names + 1
            local wide = ui.width(words(object), 9) + 6
            for _, dot in ipairs(dots()) do
                local x, y = dot.set_position[1] + 2, dot.set_position[2] + 2
                assert(not (x > at[1] and x < at[1] + wide and y > at[2] and y < at[2] + 16), 'the name covers the way')
            end
        end
    end
    print('goal names checked: ' .. names)
end
press('Back to the quest')
frames()
assert(not text('Your own route'))
command('go', 'southern', 'san')
frames()
command('go')
assert(not text('Your own route'))

local function switch_button(label, value)     -- on the Settings page, one of the add-on buttons
    icon('settings')
    frames()
    local at = read_on(label).set_location
    for _, object in pairs(texts) do
        if words(object) == value and visible(object) and math.abs(object.set_location[2] - at[2]) < 8 then
            click(object.set_location[1] + 2, object.set_location[2] + 5)
            return frames()
        end
    end
    error('no switch: ' .. label)
end

do      -- with the Superwarp add-on there, a button types a teleport's command in chat, and only a click does
    local travel_command, path = travel.superwarp, windower.windower_path
    travel.superwarp = function() return '//hp Test 1' end
    windower.windower_path = root .. '/warp/'
    os.execute('mkdir -p "' .. root .. '/warp/addons/superwarp"')
    local put_at = assert(io.open(root .. '/warp/addons/superwarp/superwarp.lua', 'w'))
    put_at:close()
    local before = #sent
    command('go', 'southern', 'san')
    frames()
    read_on('Superwarp')
    assert(#sent == before, 'sent without a click')
    press('Superwarp')
    assert(#sent == before + 1 and sent[#sent] == 'input //hp Test 1', sent[#sent])
    switch_button('Superwarp button at teleports', 'Off')     -- the command stays, without its button
    command('go', 'southern', 'san')
    frames()
    read_on('//hp Test 1')
    assert(not labelled('Superwarp'), 'a button that is switched off')
    switch_button('Superwarp button at teleports', 'On')
    command('go')
    travel.superwarp, windower.windower_path = travel_command, path
    frames()
end

do      -- on a step that says FastCS gets in the way, a button unloads it, and it stays to load it again
    local story, path = require('lib/story'), windower.windower_path
    local words_of = story.words_of
    local advice = 'Turn FastCS off first.'
    story.words_of = function() return {text = advice} end
    windower.windower_path = root .. '/cs/'
    command('go', 'southern', 'san')
    command('go')
    frames()
    wheel(20)
    local function button(label)
        for _ = 1, 20 do
            if labelled(label) then return true end
            wheel(1)
        end
    end
    assert(not button('Unload FastCS'), 'a button without FastCS installed')
    os.execute('mkdir -p "' .. root .. '/cs/addons/fastcs"')
    assert(io.open(root .. '/cs/addons/fastcs/fastcs.lua', 'w')):close()
    switch_button('Unload FastCS button at cutscenes', 'Off')
    command('go', 'southern', 'san')
    command('go')
    frames()
    assert(not button('Unload FastCS'), 'a button that is switched off')
    switch_button('Unload FastCS button at cutscenes', 'On')
    command('go', 'southern', 'san')
    command('go')
    frames()
    local before = #sent
    assert(button('Unload FastCS'))
    assert(#sent == before, 'sent without a click')
    press('Unload FastCS')
    assert(#sent == before + 1 and sent[#sent] == 'lua unload fastcs', sent[#sent])
    advice = 'Talk to someone.'      -- the next step: loading it again is still offered
    command('go')
    assert(button('Load FastCS'))
    press('Load FastCS')
    assert(sent[#sent] == 'lua load fastcs', sent[#sent])
    assert(not button('Unload FastCS') and not button('Load FastCS'))
    story.words_of, windower.windower_path = words_of, path
    command('go')
    frames()
end

-- What the game sends about your teleporters shows on their page and shortens the way.
local function options_to(progress, marks)
    return travel.options({234, 0, 0}, {230, nil, nil}, progress, marks or {})[1]
end
local none = {quests = {}, events = {}, key_items = {}, items = {}, jobs = {}, spells = {}, warps = {}, teleports = ('00'):rep(64)}
local all = {quests = {}, events = {}, key_items = {}, items = {}, jobs = {}, spells = {}, warps = {}, teleports = ('ff'):rep(64)}
assert(options_to(all).seconds < options_to(none).seconds)
events['incoming chunk'](0x063, '\0\0\0\0\6\0\0\0' .. ('\255'):rep(64))
frames(3)
assert(require('lib/store').load(root .. '/addon/data/memory-7.lua').teleports == ('ff'):rep(64))
local listing = travel.listing({teleports = ('ff'):rep(64)}, {})
assert(listing.groups[1].rows[1].have == true and listing.groups[1].rows[1].game)

do      -- routes and the teleports route keep off the kinds that are switched off
    local plain = options_to(all)
    local unused = {}
    for _, leg in ipairs(plain.legs) do
        if leg.kind ~= 'line' then unused[leg.kind] = true end
    end
    assert(next(unused))
    for _, way in ipairs(travel.options({234, 0, 0}, {230, nil, nil}, all, {unused = unused})) do
        for _, leg in ipairs(way.legs) do assert(not unused[leg.kind], leg.kind) end
    end
    assert(options_to(all).id == plain.id)
    local marks = require('lib/tour').marks({warp = 'home-0', marks = {}, unused = {warp = true}})
    assert(not marks.warp and marks.unused.warp)
end

-- Doors the server has no zone line for, both ways; you open them yourself.
for _, pair in ipairs({{231, 233}, {239, 242}, {257, 284}, {257, 283}, {108, 15}, {106, 254}}) do
    for _, ends in ipairs({pair, {pair[2], pair[1]}}) do
        local way = travel.options({ends[1]}, {ends[2]}, none, {})[1]
        assert(way and #way.legs == 1 and way.legs[1].kind == 'line', ends[1] .. ' to ' .. ends[2])
        assert(not travel.superwarp('line', way.legs[1].point, ends[2]))
    end
end

do      -- a few yalms can make the walk to a home point much shorter: a nearby start gets its own way
    local function seconds(x, y) return travel.options({239, x, y}, {230}, all, {})[1].seconds end
    local far = seconds(-20, -20)
    assert(seconds(-13, -19) < far - 30, 'kept the way from a nearby start')
end

-- Porters inside Delkfutt's Tower, which have no zone line.
for _, goal in ipairs({157, 179}) do
    assert(travel.options({230}, {goal}, all, {})[1], 'no way to ' .. goal)
end

-- Teleporters you surely don't have are named where you are, and a route leads to one.
local route = require('lib/route')
local bare = {quests = {}, events = {}, key_items = {}, items = {}, jobs = {}, spells = {}, warps = {}, teleports = ('00'):rep(64)}
local planned = route.plan({zone = 230, progress = bare, marks = {}})
assert(planned.claims[1] and planned.claims[1].how)

-- Inside a step's battlefield no way leads back to where it is entered; a place you ask for still gets one.
do
    local story = require('lib/story')
    story.list()
    local fight = story.details(story.by_id['in-a-haze-of-glory']).steps[2]
    local inside = route.plan({zone = 129, progress = bare, marks = {}, step = fight})
    assert(not inside.head and not inside.travel and not inside.target)
    assert(route.plan({zone = 230, progress = bare, marks = {}, step = fight}).travel)
    assert(route.plan({zone = 129, progress = bare, marks = {}, step = fight, destination = {zone = 164}}).travel)
end

-- An item a shop sells leads to the seller that is quickest to reach: the one in your zone, when there is one.
do
    local links, map = require('lib/links'), require('lib/map')
    local real = map.zone
    map.zone = function() return {{0, 0.4, 0, 0, 0}} end       -- the made-up game has few maps; shops need theirs
    local res = {zones = {}}
    local sellers = assert(links.sellers(res, 'Hatchet'))
    local function plan(zone) return route.plan({zone = zone, progress = bare, marks = {}, destination = {item = 'Hatchet', places = sellers}}) end
    for _, to in ipairs(sellers) do
        assert(to[1] ~= 48, 'a shop that is not always open, with others that are')
        local planned = plan(to[1])
        assert(planned.goal == to[1] and planned.target and planned.label:find('^Hatchet from '), planned.label)
    end
    assert(plan(230).label == 'Hatchet from Ostalie, 500 gil', plan(230).label)
    assert(not links.sellers(res, 'Gnole Claw'))
    -- The Auction House: where an item no NPC sells leads, and the other choice for one an NPC does sell.
    local counters = assert(links.sellers(res, 'Flint Stone'))
    local listed = route.plan({zone = 230, progress = bare, marks = {}, destination = {item = 'Flint Stone', places = counters}})
    assert(listed.label == 'Flint Stone from the Auction House, Auction Counter', listed.label)
    assert(listed.bought.note == 'Auction House' and not links.other(res, 'Flint Stone', 'Auction House'))
    local instead = assert(links.other(res, 'Distilled Water', '12 gil'))
    assert(instead.label == 'Auction House instead' and instead.places[1].note == 'Auction House')
    assert(links.other(res, 'Distilled Water', 'Auction House').label == 'Shop instead')
    -- Maps: every place one is got from is planned, the nearest vendor first; a zone alone does too.
    local sources = require('lib/db').read('maps')
    local function get(name, zone)
        return route.plan({zone = zone, progress = bare, marks = {}, destination = {item = name, places = sources[name]}})
    end
    assert(get('map of davoi', 230).label == 'map of davoi from Violitte, 600 gil', get('map of davoi', 230).label)
    assert(get('map of promyvion - holla', 230).label:find('Teal Memosphere', 1, true))
    for name in pairs(sources) do assert(get(name, 230).head, name) end
    map.zone = real
    links.sellers({zones = {}}, 'Hatchet')       -- the names are built again for whoever comes next
end

-- Planning gives up the frame only inside its own job, not in another coroutine such as an event of Windower's.
do
    local budget = require('lib/budget')
    local other = coroutine.create(function()
        budget.since = -1
        budget.pause()
        return 'through'
    end)
    assert(select(2, coroutine.resume(other)) == 'through')
end

-- The order of the teleports route: stops along a line are visited in turn, one out of reach is left out.
do
    local collect = require('lib/collect')
    local at = {40, 10, 30, 20}
    local times = {}
    for a = 1, 6 do
        times[a] = {}
        for b = 1, 5 do times[a][b] = b == 5 and collect.NEVER or math.abs((at[a] or 0) - at[b]) end
    end
    at[5], times[5] = 0, times[6]
    times = {times[1], times[2], times[3], times[4], times[5], times[6]}
    local gates = {{}, {}, {}, {}, {}, {}}
    local rows, lost = collect.order(times, gates, {}, 5, 0):best()
    local order = {}
    for _, row in ipairs(rows) do order[#order + 1] = row[1] end
    assert(table.concat(order, ' ') == '2 4 3 1' and lost[1] == 5, table.concat(order, ' '))
    for _, make in ipairs(collect.moves({1, 2, 3, 4, 5}, 4, 1)) do
        local new = make()
        table.sort(new)
        assert(table.concat(new) == '12345')
    end
end

-- The pages the game has of its own are gone.
assert(not image('profile.png') and not pages.profile and not pages.currencies and not pages.equipment)

-- Progress from the game: the quest logs, key items and cutscenes.
local function le(n, bytes)
    local out = ''
    for _ = 1, bytes do out, n = out .. string.char(n % 256), math.floor(n / 256) end
    return out
end
local function set_bits(...)
    local bytes = {}
    for index = 1, 32 do bytes[index] = 0 end
    for _, bit in ipairs({...}) do bytes[math.floor(bit / 8) + 1] = bytes[math.floor(bit / 8) + 1] + 2 ^ (bit % 8) end
    return string.char(unpack(bytes))
end
local function log(kind, flags) events['incoming chunk'](0x056, '\0\0\0\0' .. flags .. le(kind, 2)) events.prerender() end
local function scene(zone, id)
    events['outgoing chunk'](0x05B, ('\0'):rep(16) .. le(zone, 2) .. le(id, 2))
end
local function wait()           -- a second passes
    local from = os.clock()
    while os.clock() - from < 1.05 do end
    events.prerender()
    events.prerender()
end
do      -- what a step asks for is looked for in every bag
    command('find', 'dancers', 'in', 'distress')
    press('Dancers in Distress (')
    local function find(wanted)
        for _ = 1, 30 do
            if text(wanted) then return end
            wheel(1)
        end
        need(wanted)
    end
    find('Bring one of: Lynx Meat')
    find('not in any of your bags')
    stores[1], stores[6] = {{id = 5667, count = 2}}, {{id = 5667, count = 1}}
    wait()
    find('2 in Mog Safe, 1 in Mog Sack')
    bag[#bag + 1] = {id = 5667, count = 1}
    wait()
    find('1 in your inventory, 2 in Mog Safe, 1 in Mog Sack')
    bag[#bag], stores[1], stores[6] = nil, nil, nil
end
command('find', 'better', 'part', 'of', 'valor')
press('Better Part of Valor (Bastok quest 2)')
key_items = {918}
log(200, set_bits())
log(136, set_bits(12))
need('Bring the hair to Engelhart')     -- on the quest, and past the step that gives the key item
do      -- a wait counts down on its own
    local waits = require('lib/waits')
    local warning, minutes = waits.warning, 5
    waits.warning = function() return 'Wait until 18:00', minutes .. ' min to go', false end
    wait()
    need('5 min to go')
    minutes = 4
    wait()
    need('4 min to go')
    waits.warning = warning
    wait()
    assert(not text('min to go'))
end
scene(87, 116)
wait()
need('Examine the ??? by the waterfall')
scene(88, 3)
scene(83, 101)
wait()
assert(select(2, quest_title()).events['83:101'])
-- The signature count comes from the chat, and is kept.
events['incoming text']('You have gathered 24 signatures for the north-bound petition!')
events['incoming text']('Somebody : You have gathered 99 signatures for the north-bound petition!')
assert(select(2, quest_title()).petition == 24)

key_items = {919}
wait()
need('Speak to Engelhart to finish')
do      -- a step read ahead is let go when the story moves on to another quest
    local title = story.details(story.by_id['better-part-of-valor']).steps[3].title
    for _ = 1, 30 do
        if text(title) then break end
        wheel(1)
    end
    press(title)
    need('Reading step 3 of ')
    local current = story.current
    story.current = function() return story.by_id['in-a-haze-of-glory'] end
    log(200, set_bits(1))
    frames(2)
    need('In a Haze of Glory')
    assert(not text('Reading step'), 'still reading a step of the next quest')
    story.current = current
    log(200, set_bits())
end
do      -- in a cutscene nothing moves on: what the step says stays until it is over
    local before = logged_in.status
    logged_in.status = 4
    log(200, set_bits(12))
    wait()
    need('Speak to Engelhart to finish')
    logged_in.status = before
    wait()
    assert(not text('Speak to Engelhart to finish'), 'still on the finished quest after the cutscene')
end
log(200, set_bits(12))          -- completed: the choice is let go and the story goes on
log(136, set_bits())
assert(not select(2, quest_title()).quest)
assert(require('lib/store').load(root .. '/addon/data/memory-7.lua').running ~= 'better-part-of-valor')
-- Choosing: the expansion's button, an expansion, then its list, which opens at the quest shown.
do
    local story = require('lib/story')
    local function expansion_button()
        for _, expansion in ipairs(story.ports().expansions) do
            local found = labelled(expansion.short)
            if found then return click(found.set_location[1] + 2, found.set_location[2] + 5) end
        end
        error('no expansion button')
    end
    wheel(-99)
    assert(not text('Your choice'))
    expansion_button()
    need('The whole story')
    local name = story.ports().expansions[1].name
    press(name)
    need(name) need('Next in the story')
    assert(not select(2, quest_title()).expansion, 'looking at a list picks nothing')
    expansion_button()          -- from the list it goes back to the expansions
    need('The whole story')
    press(name)
    press('Next in the story')
    frames()
    assert(not text('The whole story') and not text('Next in the story'))
    -- A finished quest has the green tick before it.
    expansion_button()
    for _, expansion in ipairs(story.ports().expansions) do
        if expansion.id == 'wotg' then press(expansion.name) end
    end
    local ticked = need('\226\136\154 ').set_text[1]
    assert(ticked:find('^\\cs%([%d,]+%)\226\136\154\\cr '), ticked)
    -- The nation is chosen above the list, stays there while it scrolls, and keeps you on the list.
    local at = need('Nation').set_location[2]
    wheel(99)
    assert(not text('Next in the story') and need('Nation').set_location[2] == at)
    press('Windurst')
    frames()
    need('Nation')
    local x, y, w, h = window()
    for _ = 1, 99 do mouse(10, x + w / 2, y + h - 60, 1) end
    events.prerender()
    press('Next in the story')
    frames()
    assert(not text('Nation'), 'no nation choice on the quest page')
end

-- The coming days.
command('times')
need('Coming days') need('Next moons')
quest_button()
assert(not text('Coming days'))

-- Drag the title bar: everything moves along.
x, y = window()
local title_text = need("Vana'Suite")
mouse(1, x + 30, y + 10)
assert(mouse(0, x - 470, y + 60) == true)
mouse(2, x - 470, y + 60)
assert(window() == x - 500 and title_text.set_location[1] == x - 500 + 22 and title_text.set_location[2] == y + 50 + 7)
assert(mouse(1, 5, 5) == false and not mouse(2, 5, 5) and not mouse(0, 6, 6))
assert(mouse(10, 5, 5, -1) == false)

-- Drag the corner, within the smallest and largest size.
x, y, w, h = window()
mouse(1, x + w - 5, y + h - 5)
assert(not image('87-1.bmp') and not text('Show: '), 'resizing moves a frame only')
mouse(0, x + w + 95, y + h + 45)
events.prerender()
assert(select(3, window()) == w + 100 and select(4, window()) == h + 50)
mouse(0, 0, 0)
events.prerender()
assert(select(3, window()) == 340 and select(4, window()) == 420)
mouse(0, 5000, 5000)
events.prerender()
assert(x + select(3, window()) <= 1920 and y + select(4, window()) <= 1080)
mouse(2, 5000, 5000)
assert(image('87-1.bmp'), 'drawn again when let go')
command('size', '440', '720')

local function button(from_right)       -- 1 close, 2 maximize, 3 minimize
    local back, _, wide = window()
    local _, top, _, _, title = window()
    click(title.set_position[1] + title.set_size[1] - (from_right - 1) * 22 - 11, title.set_position[2] + 11)
end
x, y = window()
button(2)
assert(select(3, window()) == 720 and select(4, window()) == 1080)
button(2)
assert(window() == x and select(2, window()) == y and select(3, window()) == 440)

button(3)
local count = 0
for _ in pairs(prims) do count = count + 1 end
assert(count < 20 and not image('87-1.bmp'))       -- only the title bar
local title = select(5, window())
click(title.set_position[1] + title.set_size[1] - 44 - 11, title.set_position[2] + 11)
assert(image('87-1.bmp'))

-- Closed, then shown again where it was.
button(1)
assert(not next(prims) and not next(texts))
command()
assert(window() == x)
command('off')
assert(not next(prims) and not next(texts))
events.prerender()
assert(not next(prims), 'closed stays closed')
events.logout()
events.login()
events.prerender()
assert(next(prims), 'open again at the next login')
events.logout()

-- Every style draws every page, is picked in the settings and kept.
do
    events.login()
    events.prerender()
    command('size', '440', '720')
    local function open(name)
        local style = select(2, quest_title()).style or 'mythril'
        if style == 'crystal' then return press(({find = 'Search', settings = 'Settings'})[name]) end
        local at = assert(image(name .. '-' .. style .. '.png') or image(name .. '-' .. style .. '-on.png'), name).set_position
        click(at[1] + 5, at[2] + 5)
    end
    for _, style in ipairs({{'crystal', 'Crystal'}, {'cartographer', 'Cartographer'}, {'mythril', 'Mythril'}}) do
        open('settings')
        press(style[2])
        assert(select(2, quest_title()).style == style[1])
        need(wiki and 'Step text' or 'Extra step icons')
        open('find')
        need('Search')
        assert(not labelled('Back'))
        do      -- the button of the expansion leads to the quest
            local found
            for _, expansion in ipairs(require('lib/story').ports().expansions) do found = found or labelled(expansion.short) end
            found = found or assert(labelled('All'))
            click(found.set_location[1] + 2, found.set_location[2] + 5)
        end
        frames(5)
        assert(image('87-1.bmp'), style[1])
        for _, size in ipairs({{'340', '420'}, {'720', '1080'}, {'440', '720'}}) do command('size', size[1], size[2]) end
    end
    events.logout()
end

-- After a reload the quest list isn't read yet, while the memory already names a quest.
package.loaded['lib/story'] = nil
local fresh = require('lib/story')
local memory = {quest = 'better-part-of-valor', running = 'better-part-of-valor', ticks = {}, logs = {}, events = {}}
local progress = {quests = {[200] = set_bits()}, events = {}, key_items = {}, items = {}}
fresh.follow(memory, progress)
assert(fresh.current(memory, progress).id == 'better-part-of-valor')

-- Optional steps after a quest hold it until ticked by hand.
do
    fresh.list()
    local quest = fresh.by_id['dancers-in-distress']
    assert(fresh.details(fresh.by_id['wrath-of-the-griffon']).extras[1].text:find('20,147', 1, true))
    assert(quest.extras == 1 and fresh.details(quest).extras[1].title == 'Get a Cernunnos Bulb')
    local hunt = fresh.details(quest).extras[1]
    local farm = fresh.details(fresh.by_id['daughter-of-a-knight']).steps[2]
    assert(farm.zone == 82 and farm.spot == hunt.spot and #farm.places == 3)
    assert(hunt.zone == 82 and #hunt.places == 3 and hunt.places[1][2] == hunt.spot and hunt.spot:find('^monster:Wandering Sapling:%d+$'))
    local kept = {running = quest.id, ticks = {[quest.id] = quest.steps}, logs = {}, events = {}}
    local seen = {quests = {[200] = ('0'):rep(256)}, events = {}, key_items = {}, items = {}}
    assert(fresh.follow(kept, seen) and kept.after == quest.id and fresh.current(kept, seen) == quest)
    fresh.follow(kept, seen)
    assert(fresh.current(kept, seen) == quest)
    assert(fresh.step_at(quest, kept, seen, quest.steps) == fresh.details(quest).extras[1])
    fresh.tick_extra(quest, kept, 1)
    assert(not kept.after and fresh.current(kept, seen) ~= quest)
    fresh.tick_extra(quest, kept, 0)          -- taken back
    assert(fresh.current(kept, seen) == quest)
end

-- An expansion's story can be over with side quests left: its missions and what they wait for count.
local function flags(bytes)
    local out = {}
    for at = 0, 127 do out[#out + 1] = ('%02x'):format(bytes[at] or 0) end
    return table.concat(out)
end
local function add_bit(logs, log, bit)
    logs[log] = logs[log] or {}
    local at = math.floor(bit / 8)
    local value = 2 ^ (bit % 8)
    if math.floor((logs[log][at] or 0) / value) % 2 == 0 then logs[log][at] = (logs[log][at] or 0) + value end
end
local bytes = {['65535'] = {[0] = 2}, ['128'] = {[20] = 47}}      -- Windurst, and on Aht Urhgan's last mission
local quests, needed = {}, {}
for _, quest in ipairs(fresh.list()) do quests[quest.id] = quest end
local function require_all(quest)
    for _, id in ipairs(quest.requires or {}) do
        if quests[id].exp == 'toau' and not needed[id] then needed[id] = true require_all(quests[id]) end
    end
end
for _, quest in ipairs(fresh.list()) do if quest.exp == 'toau' and quest.mission then require_all(quest) end end
for id in pairs(needed) do
    if quests[id].done_bit then add_bit(bytes, tostring(quests[id].done_log), quests[id].done_bit) end
end
local function progress_of()
    local logs = {}
    for log, held in pairs(bytes) do logs[log] = flags(held) end
    return {quests = logs, events = {}, key_items = {}, items = {}}
end
local none = {ticks = {}}
assert(fresh.finished('toau', none, progress_of()))
assert(not fresh.finished('original', none, progress_of()) and not fresh.finished('cop', none, progress_of()))
bytes['128'][20] = 46
assert(not fresh.finished('toau', none, progress_of()))
local final = quests['moon-reading']            -- Windurst's last mission finishes the first story
add_bit(bytes, tostring(final.done_log), final.done_bit)
assert(fresh.finished('original', none, progress_of()))

-- The whole story starts with Wings of the Goddess once its first mission is finished.
assert(fresh.next(none, {quests = {}, events = {}, key_items = {}, items = {}}).exp == 'original')
do
    local held, maws = {}, quests['cavernous-maws']
    add_bit(held, tostring(maws.done_log), maws.done_bit)
    local logs = {}
    for log, set in pairs(held) do logs[log] = flags(set) end
    assert(fresh.next(none, {quests = logs, events = {}, key_items = {}, items = {}}).exp == 'wotg')
end

-- A cutscene's dialog is counted over some frames, from the game's event scripts.
local cutscenes = require('lib/cutscenes')
local step = {done = {{event = '87:1'}}}
assert(cutscenes.length(step) == nil)
assert(cutscenes.work(1))
assert(cutscenes.length(step) == 'About 2 min of cutscene.', cutscenes.length(step))
assert(cutscenes.length(step, true) == 'About 2 min in one of the cutscenes of this quest.')
-- A list is scenes that play one after the other: their dialog adds up.
local row = cutscenes.length({done = {}, cutscene = {'87:1', '87:1', '87:1'}})
assert(row == 'About 6 min of cutscene.', row)
-- Scripted pauses count too.
assert(cutscenes.length({done = {}, cutscene = '87:2'}) == nil and cutscenes.work(1))
assert(cutscenes.length({done = {}, cutscene = '87:2'}) == 'About 3 min of cutscene.')
do      -- two minutes of animation, from file 5313
    local file = assert(io.open(root .. '/game/ROM/0/6.DAT', 'rb'))
    local image = file:read('*a')
    file:close()
    put('ROM/0/6.DAT', 'cam1' .. le32(3 * 128 + 7) .. ('\0'):rep(36) .. le32(7200))
    assert(cutscenes.length({done = {}, cutscene = '87:3'}) == nil and cutscenes.work(1))
    assert(cutscenes.length({done = {}, cutscene = '87:3'}) == 'About 4 min of cutscene.')
    put('ROM/0/6.DAT', image)
end
-- A zone without files says nothing, and is not tried again.
assert(cutscenes.length({done = {}, cutscene = '99:1'}) == nil and cutscenes.work(1))
assert(cutscenes.length({done = {}, cutscene = '99:1'}) == nil and not cutscenes.work(1))

-- Names in texts are links, as in vana-suite.
do
    local links = require('lib/links')
    local ui = require('lib/ui')
    local res = {zones = {[82] = {en = 'Jugner Forest'}, [105] = {en = 'Batallia Downs'}}}
    local function found(words)
        local out = {}
        for _, at in ipairs(links.find(res, words)) do out[#out + 1] = at.name .. (at.as_quest and '*' or '') end
        return table.concat(out, '|')
    end
    assert(found('Kill a Decrepit Gnole in Jugner Forest.') == 'Decrepit Gnole|Jugner Forest')
    assert(found('Decrepit Gnoles, or theGnole Claw.') == '')
    assert(found('Accept the mission A Crystalline Prophecy.') == 'A Crystalline Prophecy*')
    -- A short name is not linked inside a longer one, and stays a link elsewhere.
    assert(found('Lion Springs Tavern, the Walnut Door, two Twitherym Wings and three Manigordo Tusks.') == '')
    assert(found('Lion, Walnut, a Twitherym and President Karst.') == 'Lion|Walnut|Twitherym|Karst')
    assert(links.url('Cait Sith') == 'https://www.bg-wiki.com/ffxi/Cait_Sith_(Character)')
    assert(links.url("Count Borel's letter") == "https://www.bg-wiki.com/ffxi/Count_Borel's_letter")
    assert(#links.routes(res, 'Jugner Forest') == 1 and #links.routes(res, 'Iron Eater') <= 1)

    -- A check mark behind a finished quest, a diamond behind one under way; not behind the one in view.
    do
        package.loaded['lib/links'] = nil        -- the story was loaded anew above
        local story, links = require('lib/story'), require('lib/links')
        story.list()
        local id = links.quests('A Crystalline Prophecy')[1].id
        local completed, active = story.completed, story.active
        local done, now = false, false
        story.completed = function(quest) return done and quest.id == id end
        story.active = function(quest) return now and quest.id == id end
        local function state(shown) return links.state('A Crystalline Prophecy', shown, {}) end
        assert(state() == nil)
        now = true
        assert(state() == 'now')
        done = true
        assert(state() == 'done' and state(id) ~= 'done')
        story.completed, story.active = completed, active

        local item = ui.text(0, 0, ui.linked('See Prophecy.', {{5, 12, state = 'done'}}), 'ink', 10, false, false, {})
        local c, ok = ui.colors.me, ui.colors.ok
        assert(texts[item.name].set_text[1] == ('See \\cs(%d,%d,%d)Prophecy \\cr\\cs(%d,%d,%d)\226\136\154\\cr.'):format(
                   c[1], c[2], c[3], ok[1], ok[2], ok[3]), texts[item.name].set_text[1])
        item = ui.text(0, 0, ui.linked('See Prophecy.', {{5, 12, state = 'now'}}), 'ink', 10, false, false, {})
        assert(texts[item.name].set_text[1]:find('Prophecy \226\153\166\\cr.', 1, true))
    end

    -- A name is not wrapped apart, and its calls stay with its line.
    local marked = ui.linked('Go and see the Decrepit Gnole', {{16, 29}})
    local lines = ui.wrap(marked, 110, 10)
    local shared = ui.share(lines, {'call'})
    assert(#lines == 2 and shared[2][1] == 'call' and #shared[1] == 0, #lines)

    local spawns = links.spawns(res, 'Decrepit Gnole')
    assert(#spawns == 1 and #spawns[1].dots == 45 and spawns[1].go.zone == 82, #spawns)
    assert(spawns[1].text:find('Jugner Forest, level 73 to 75. 45 spawn points, most at ', 1, true), spawns[1].text)
    local maps = links.maps(res, 'Jugner Forest', {zone = 82, text = 'See Jugner Forest (G-7).'}, 82, 1)
    assert(#maps == 1 and #maps[1].boxes == 1 and maps[1].text == 'Jugner Forest. G-7.', maps[1].text)

    -- The map window: opened beside the guide, moved, and closed.
    local side = require('lib/side')
    events.logout()
    events.login()
    events.prerender()
    local gx, gy, gw = window()
    side.open('Decrepit Gnole', links.url('Decrepit Gnole'), spawns, {gx, gw, gy})
    local title = assert(labelled('Decrepit Gnole'), 'no map window').set_location
    assert(title[1] < gx, title[1])
    assert(image('82-1.bmp'), 'no map of the spawns')
    press('Route to ')
    frames()
    need('Go to ')
    assert(image('82-1.bmp'), 'the map window stays')
    press('Open BG Wiki')
    assert(opened:find('bg-wiki.com', 1, true))
    local bx, by = title[1] + 40, title[2] + 3
    assert(mouse(1, bx, by) and mouse(0, bx - 100, by + 20) and mouse(2, bx - 100, by + 20))
    assert(labelled('Decrepit Gnole').set_location[1] == title[1] - 100)
    command('off')
    assert(not next(prims) and not next(texts))

    -- A click on a name in the guide.
    command('find', 'crystalline', 'prophecy')
    press('A Crystalline Prophecy (Crystalline Prophecy 1)')
    frames()
    wheel(20)
    opened = nil
    press('Open BG Wiki')
    assert(opened and opened:find('Crystalline_Mission_1', 1, true), opened)
    command('off')

    -- Go back leads to where the name was clicked, also after a route from there.
    command('go', 'southern')
    frames()
    local head = need("Go to Southern San d'Oria").set_location
    assert(not labelled('Go back'))
    click(head[1] + 80, head[2] + 6)
    need('Open BG Wiki')
    press('Go back')
    frames()
    assert(not labelled('Go back') and not text('Open BG Wiki'))
    need("Go to Southern San d'Oria")
    head = need("Go to Southern San d'Oria").set_location
    click(head[1] + 80, head[2] + 6)
    press('Route to ')
    frames()
    press('Go back')
    frames()
    assert(not labelled('Go back'))
    command('go')
    command('off')

    -- The Cavernous Maw of Sauromugue Champaign is only walked to from the Garlaige Citadel entrance at J-10.
    local roads = require('lib/roads')
    for _, zone in ipairs({98, 120}) do
        local lines = roads.new(require('lib/db').read('roads/' .. zone))
        local maw = {366.9, -228.9}
        assert(lines:reaches({264, -388}, maw) and lines:length({264, -388}, maw) < 300)
        for _, west in ipairs({{-104, -426}, {310, -165}}) do assert(not lines:reaches(west, maw)) end
    end
end

-- The log: quests under way, and Records of Eminence from the game's two packets.
do
    local resources = require('resources')
    local function record(name, count, sparks, repeatable)
        return {en = name, count = count, sparks = sparks, exp = 500, accolades = 0, repeatable = repeatable, endesc = 'What to do for ' .. name}
    end
    resources.roe_objectives = {[1] = record('First Step', 1, 100), [2] = record('One Enemy', 1, 100), [3] = record('Old Step', 1, 100),
                                [12] = record('Many Enemies', 200, 1000, true), [16] = record('Big Hits', 200, 1000, true),
                                [1100] = record('Hourly', 10, 0, true)}
    resources.roe_categories = {[48] = {objectives = {1, 2, 3}}, [50] = {objectives = {12, 16}}}
    events.logout()
    events.login()
    events.prerender()
    command('records')
    need('has not sent your records yet')
    assert(not text('Easy ones'))
    local function le(value, bytes)
        local out = {}
        for index = 1, bytes do out[index] = string.char(value % 256) value = math.floor(value / 256) end
        return table.concat(out)
    end
    local function active(slots)
        local out = {'\0\0\0\0'}
        for index = 0, 63 do out[#out + 1] = le(slots[index] and slots[index][1] + slots[index][2] * 4096 or 0, 4) end
        return table.concat(out)
    end
    local function done(quarter, first) return '\0\0\0\0' .. string.char(first) .. ('\0'):rep(127) .. le(quarter, 4) end
    events['incoming chunk'](0x112, done(0, 8))       -- record 3 is done
    events['incoming chunk'](0x112, done(1, 0))
    events['incoming chunk'](0x111, active({[0] = {2, 1}, [5] = {12, 57}, [63] = {1100, 3}}))
    events.prerender()
    need('Complete, not claimed (1)') need('One Enemy') need('1/1')
    need('Active (2)') need('57/200') need('limited time, 3/10')
    read_more('Easy ones not done yet (1)')
    read_more('First Step')
    assert(not text('Old Step') and not text('Fill up while you fight'))     -- its records wait for First Step

    -- Searching all of them: done, locked and why, and the keyboard given back after Enter.
    command('records', 'big', 'hits')
    events.prerender()
    need('Big Hits') need('locked') assert(not text('Easy ones'))
    press('+ Big Hits')
    events.prerender()
    need('Locked: first complete First Step.')
    press('- Big Hits')
    command('records', 'step')
    events.prerender()
    need('Old Step') need('done') need('First Step')
    local before = #sent
    press('step')
    events.prerender()
    assert(sent[#sent] == 'keyboard_blockinput 1' and #sent == before + 1)
    events.keyboard(0x0E, true, 0, false) events.keyboard(0x0E, false, 0, false)       -- Backspace: 'ste'
    events.prerender()
    need('ste_') need('Old Step')
    events.keyboard(0x1C, true, 0, false) events.keyboard(0x1C, false, 0, false)
    events.prerender()
    assert(sent[#sent] == 'keyboard_blockinput 0')
    command('records', 'nothing', 'like', 'it')
    events.prerender()
    need('No record is called that.')

    command('records')
    events['incoming chunk'](0x112, done(0, 10))      -- First Step and record 3
    events.prerender()
    assert(not text('Easy ones'))
    read_more('Big Hits')
    assert(not text('Fill up while you fight (2)'))       -- the one you have set is left out
    press('+ Big Hits')
    read_more('Reward: 1,000 sparks, 500 experience. Can be done again.')
    command('records')      -- from the top
    events['incoming chunk'](0x111, active({[5] = {12, 58}}))
    events.prerender()
    need('58/200')
    local kept = require('lib/store').load(root .. '/addon/data/memory-7.lua').records
    -- The other requirements: a byte of packet 0x110 and your Unity, unknown until the game sends them.
    local records = require('lib/records')
    local memory = {records = {done = {}}}
    local byte_gate, unity_gate = 6 * 65536 + 256 + 5, 7 * 65536 + 3
    assert(not records.locked(memory, {byte_gate, unity_gate, 65536 + 1}))
    events['incoming chunk'](0x110, ('\0'):rep(13) .. string.char(4) .. ('\0'):rep(6))
    events['incoming chunk'](0x061, ('\0'):rep(88) .. string.char(2) .. ('\0'):rep(27))
    memory.records = require('lib/store').load(root .. '/addon/data/memory-7.lua').records
    assert(records.locked(memory, {byte_gate}).kind == 6 and records.locked(memory, {unity_gate}).kind == 7)
    assert(not records.locked(memory, {6 * 65536 + 256 + 4, 7 * 65536 + 2}))
    assert(kept.active and kept.done[0] and kept.done[1])

    -- Under way: what the log says is on, and not completed.
    local story = require('lib/story')
    local running
    for _, quest in ipairs(story.list()) do
        if not quest.mission and quest.exp == 'original' and quest.log and quest.log < 256 then running = quest break end
    end
    local flags = {}
    for at = 0, 31 do flags[at + 1] = string.char(at == math.floor(running.bit / 8) and 2 ^ (running.bit % 8) or 0) end
    events['incoming chunk'](0x056, '\0\0\0\0' .. table.concat(flags) .. le(running.log, 2) .. '\0\0')
    command('quests')
    events.prerender()
    read_more(running.name)
    press(running.name)
    frames()
    read_more('Back to the story')
    press('Back to the story')
    frames()
    assert(not text('Your choice') and not select(2, quest_title()).quest)
    -- With one button more, the tabs below still fit in the narrowest window.
    command('size', '340', '420')
    local at = assert(image('settings-mythril.png'), 'settings').set_position
    click(at[1] + 5, at[2] + 5)
    press('Crystal')
    local ui = require('lib/ui')
    local x, _, w = window()
    for _, label in ipairs({'Search', 'Log', 'Route', 'Teleports', 'Upgrades', 'Settings'}) do
        local tab = assert(labelled(label), label)
        assert(tab.set_location[1] + ui.width(label, tab.set_font_size[1]) <= x + w - 14, label .. ' is cut off')
    end
    press('Mythril')
    command('off')
end

-- The size setting scales what is sent to Windower and what the mouse gives; the corner stays.
do
    events.login()
    events.prerender()
    command('size', '440', '600')
    command('pos', '100', '50')
    local ui = require('lib/ui')
    local at = assert(image('settings-mythril.png') or image('settings-mythril-on.png'), 'settings').set_position
    click(at[1] + 5, at[2] + 5)
    press('150%')
    local x, y, w, h = window()
    assert(ui.scale == 1.5 and x == 100 and y == 50 and w == 660 and h == 900, ('%s %s %s %s'):format(x, y, w, h))
    assert(need(wiki and 'Step text' or 'Extra step icons').set_font_size[1] == 15)
    for _, label in ipairs({'80%', '115%', '150%'}) do assert(labelled(label), label) end
    press('80%')                                -- clicks land at the new scale
    x, y, w, h = window()
    assert(x == 100 and y == 50 and w == 352 and h == 480, ('%s %s %s %s'):format(x, y, w, h))
    command('off')
    command('scale', '100')
    x, y, w, h = window()
    assert(ui.scale == 1 and x == 100 and y == 50 and w == 440 and h == 600)
    command('scale', '130')
    events.logout()
    assert(ui.scale == 1)
    events.login()
    events.prerender()
    assert(ui.scale == 1.3 and select(3, window()) == 572, 'the size is kept')
    -- While zoning there is no player for a moment: a command then leaves what is loaded as it is.
    local file = root .. '/addon/data/memory-7.lua'
    local before, player = io.open(file):read('*a'), logged_in
    logged_in = nil
    command()
    assert(ui.scale == 1.3, 'loaded memory swapped for an empty one')
    logged_in = player
    assert(io.open(file):read('*a') == before)
    command('scale', '100')
    events.logout()
end

-- Lines wrap at the width the game draws them: this one was drawn 738 wide, past the room of 717.
do
    local ui = require('lib/ui')
    local line = 'Sauromugue Champaign [S]: Survival Guide at K-11 > The Aragoneu Front > Garlaige Citadel [S]. You arrive at G-7 (map'
    assert(ui.width(line, 10) >= 738 and ui.width(line, 10) < 760)
    assert(#ui.wrap(line, 717, 10) == 2)
end

-- A step that works only at some hours of the game's day: told once when they come.
do
    local waits, story, clock = require('lib/waits'), require('lib/story'), require('lib/clock')
    local timed = 0
    for _, other in ipairs(story.list()) do
        for at, wait in pairs(other.waits or {}) do
            if wait.from then
                assert(at < other.steps and waits.warning(other, at, {}, 1800000000) and waits.ahead(other, -1, {ticks = {}, marks = {}, logs = {}, events = {}}, {quests = {}, events = {}, key_items = {}, items = {}}))
                timed = timed + 1
            end
        end
    end
    assert(timed == 18)
    local quest = story.by_id['in-a-haze-of-glory']
    local progress = {quests = {['0'] = ('\0'):rep(32)}, events = {}, key_items = {}, items = {}}
    local memory = {ticks = {[quest.id] = 2}, marks = {}, logs = {}, events = {}}
    local midnight = 1009810800 + 3456 * 100000
    local noon, evening = midnight + 1728, midnight + 18 * 144
    clock.set(720, noon)        -- an earlier test left the game's clock ahead
    local head, more, open = waits.warning(quest, 2, memory, noon)
    assert(head == 'Wait until 18:00' and more:find('12:00', 1, true) and not open)
    assert(not waits.waits_for(quest, memory, noon))
    local said, changed = waits.notice(quest, memory, progress, noon)
    assert(not said and changed and memory.due.when == evening)
    assert(waits.notice(quest, memory, progress, evening):find('18:00', 1, true) and not memory.due)
    assert(select(3, waits.warning(quest, 2, memory, evening)))
    assert(not select(3, waits.warning(quest, 2, memory, midnight + 3456)))
    assert(not waits.notice(quest, memory, progress, evening + 3456) and not memory.due)
end

-- A step that needs a new day: counted from the step before it, told once when it starts.
do
    local waits, story, clock = require('lib/waits'), require('lib/story'), require('lib/clock')
    local quest, number
    for _, other in ipairs(story.list()) do
        for at, wait in pairs(other.waits or {}) do
            if not quest and at > 0 and not wait.after and wait.day then
                quest, number = other, at
            end
        end
    end
    local progress = {quests = {['0'] = ('\0'):rep(32)}, events = {}, key_items = {}, items = {}}
    local memory = {ticks = {[quest.id] = number}, marks = {}, logs = {}, events = {}}
    local now = 1800000000
    clock.set(nil)
    assert(waits.watch(memory, progress, now) and not waits.dawned(quest, number, memory, now))
    assert(waits.waits_for(quest, memory, now))
    local head, more, dawned = waits.warning(quest, number, memory, now)
    assert(head:find('Needs a new ', 1, true) == 1 and more:find('the step before this one', 1, true) and not dawned)
    local said, changed = waits.notice(quest, memory, progress, now)
    assert(not said and changed and memory.due.when > now)
    local later = memory.due.when + 1
    assert(waits.dawned(quest, number, memory, later))
    said = waits.notice(quest, memory, progress, later)
    assert(said:find(quest.name, 1, true) and not memory.due)
    assert(not waits.notice(quest, memory, progress, later))
    assert(select(3, waits.warning(quest, number, memory, later)))
    memory.ticks[quest.id] = 0          -- taken back
    assert(waits.watch(memory, progress, later) and not next(memory.waits))
end

-- A ring's bonus that ran out is told after a moment, until you have it again.
do
    local ring = require('lib/ring')
    local memory = {}
    assert(ring.watch(memory, {249, 579}, 0) and not ring.warning(memory))
    assert(not ring.watch(memory, {}, 100) and not ring.watch(memory, {}, 105) and not ring.warning(memory))
    assert(ring.watch(memory, {}, 110))
    assert(ring.warning(memory):find('experience point and capacity point bonuses have', 1, true))
    assert(ring.watch(memory, {249}, 120) and ring.warning(memory):find('Your capacity point bonus has', 1, true))
end

-- A Warp Ring still on after arriving somewhere is told once, until you take it off.
do
    local ring = require('lib/ring')
    local real, on = windower.ffxi.get_items, true
    windower.ffxi.get_items = function(which, index)
        if index then return {id = on and 28540 or 1} end
        return {equipment = {left_ring = 1, left_ring_bag = 0, right_ring = 0, right_ring_bag = 0}}
    end
    assert(not ring.watch_warp(0))
    ring.arrived(100)
    assert(not ring.watch_warp(102) and not ring.warp_warning())
    local changed, told = ring.watch_warp(105)
    assert(changed and told == ring.warp_warning() and told:find('still equipped', 1, true))
    assert(not ring.watch_warp(106))
    on = false
    assert(ring.watch_warp(107) and not ring.warp_warning())
    on = true
    assert(not ring.watch_warp(108) and not ring.warp_warning())     -- putting it on again says nothing
    windower.ffxi.get_items = real
    ring.leave()
end

-- Each setting that is on or off switches, and is kept.
do
    events.login()
    events.prerender()
    command('size', '440', '1060')
    local at = assert(image('settings-mythril.png') or image('settings-mythril-on.png'), 'settings').set_position
    click(at[1] + 5, at[2] + 5)
    for _, setting in ipairs({{'Show dangers on map', 'dangers'}, {'Warn on new day when waiting', 'notify'},
                              {'Warn when rings run out', 'rings'}, {'Warn when Warp Ring is still equipped', 'warp_ring'}}) do
        local label = need(setting[1]).set_location
        for _, value in ipairs({'Off', 'On'}) do
            local found
            for _, object in pairs(texts) do
                if words(object) == value and visible(object) and math.abs(object.set_location[2] - label[2]) < 8 then found = object end
            end
            assert(found, setting[1])
            click(found.set_location[1] + 2, found.set_location[2] + 5)
            assert(require('lib/store').load(root .. '/addon/data/memory-7.lua')[setting[2]] == (value == 'On'), setting[1])
        end
    end
    -- Zoom to the route: off until switched on, then the map is cut at once; off shows it whole.
    do
        local function switch(value)
            local at = (image('settings-mythril.png') or image('settings-mythril-on.png')).set_position
            click(at[1] + 5, at[2] + 5)
            local label = need('Zoom map to your route').set_location
            for _, object in pairs(texts) do
                if words(object) == value and visible(object) and math.abs(object.set_location[2] - label[2]) < 8 then
                    click(object.set_location[1] + 2, object.set_location[2] + 5)
                    break
                end
            end
            command('next') frames() command('h-7') frames()
        end
        local function cut()
            for _, object in pairs(prims) do
                if object.set_texture and object.set_texture[1]:find('%d%-%d+%-[%d.]+x%-') then return true end
            end
            return false
        end
        local function corner()
            for _, object in pairs(texts) do
                if visible(object) and words(object):find('%u%-?%u? %d+%-?%d*$') then return words(object) end
            end
        end
        switch('On')
        assert(cut(), 'not zoomed')
        assert(corner(), 'no coordinates on the zoomed map')
        local gear = (image('settings-mythril.png') or image('settings-mythril-on.png')).set_position
        click(gear[1] + 5, gear[2] + 5)
        need('Keep zooming in as you get closer')
        click(gear[1] + 5, gear[2] + 5)
        switch('Off')
        assert(not cut(), 'still zoomed')
        assert(not corner(), 'coordinates on the whole map')
        local at = (image('settings-mythril.png') or image('settings-mythril-on.png')).set_position
        click(at[1] + 5, at[2] + 5)
    end
    -- Dangers only where you can't ride: off until switched on.
    local label = need("Only show monsters").set_location
    local function kept() return require('lib/store').load(root .. '/addon/data/memory-7.lua').dangers_on_foot end
    assert(not kept())
    for _, value in ipairs({'On', 'Off'}) do
        for _, object in pairs(texts) do
            if words(object) == value and visible(object) and math.abs(object.set_location[2] - label[2]) < 8 then
                click(object.set_location[1] + 2, object.set_location[2] + 5)
                break
            end
        end
        assert((kept() == true) == (value == 'On'), value)
    end
    local rideable = require('lib/db').read('mounts')
    assert(rideable[100] and not rideable[230] and not rideable[87])     -- West Ronfaure; not Southern San d'Oria
    -- On the map: the marks of zone 87 go once you can ride there and the setting is on.
    -- Zone 87 is a town: give it a made-up Notorious Monster, and another level to look it up again.
    local search = require('lib/search')
    local real = search.dangers
    search.dangers = function() return {{at = {0, 0, 0}, nm = true, label = 'Made'}} end
    logged_in.main_job_level = 74
    local function marked()      -- by the map's legend on the quest page
        command('next') frames()
        for _, object in pairs(texts) do
            if visible(object) and (words(object) == 'Above your level' or words(object) == 'Notorious') then return true end
        end
        return false
    end
    assert(marked(), 'no marks on the map')
    local made = sqlite3.open(root .. '/addon/guide.db')
    assert(made:exec("UPDATE data SET body = 'return {[87]=true}' WHERE name = 'mounts'") == 0)
    made:close()
    assert(marked(), 'the setting is off: the marks stay')
    local at = assert(image('settings-mythril.png') or image('settings-mythril-on.png'), 'settings').set_position
    click(at[1] + 5, at[2] + 5)
    label = need("Only show monsters").set_location
    for _, object in pairs(texts) do
        if words(object) == 'On' and visible(object) and math.abs(object.set_location[2] - label[2]) < 8 then
            click(object.set_location[1] + 2, object.set_location[2] + 5)
            break
        end
    end
    assert(kept())
    assert(not marked(), 'marks where you can ride')
    search.dangers, logged_in.main_job_level = real, 75
    events.logout()
end

-- The search finds monsters and people, and says which zones hold them.
do
    local search = require('lib/search')
    local found = search.find('decrepit gnole')
    assert(found[1].kind == 'monster' and found[1].name == 'Decrepit Gnole', found[1] and found[1].name)
    assert(found[1].note:find('Monster, level ', 1, true))
    local zone = search.zones(found[1])[1].zone
    assert(#search.in_zone(zone).m['Decrepit Gnole'].at > 0)
    assert(search.url('Decrepit Gnole'):find('bg-wiki', 1, true))
    assert(#search.find('a') == 40 and #search.find('') == 0)
    -- Zone 87 of the made-up game has a map: the Notorious Monsters and those above the level are on it.
    local all, few = search.dangers(87, 1, 1), search.dangers(87, nil, 1)
    assert(#all >= #few)
    for _, danger in ipairs(few) do assert(danger.nm) end
    if all[1] then
        local name = all[1].label:match('^[^,]+')
        assert(search.maps('monster', name, 87)[1].dots[1])
        assert(search.spot(87, 'monster:' .. name .. ':1'))
    end
    -- Campaign battle units are not there outside a battle: none in Windurst Waters [S], a town.
    assert(next(search.in_zone(94).m) and #search.dangers(94, 1, 1) == 0 and #search.dangers(94, 1, 2) == 0)
end
-- The search page and the map with dangers draw.
events.login()
command('find', 'gnole')
frames()
need('Gnole')
command('h-7')
frames()

-- Upgrades: each section says what is left, with the quest to do next.
do
    local upgrades = require('lib/upgrades')
    local res = {jobs = {{en = 'Warrior', ens = 'WAR'}, [7] = {en = 'Paladin', ens = 'PLD'}}, items = {[500] = {en = 'Dhalmel Leather'}},
                 skills = {[3] = {en = 'Sword', category = 'Combat'}, [49] = {en = 'Cooking', category = 'Synthesis'}},
                 spells = {[1] = {en = 'Cure', type = 'WhiteMagic', levels = {[7] = 5}}, [900] = {en = 'Shantotto', type = 'Trust'}},
                 key_items = {[9] = {en = '\226\153\170chocobo companion', category = 'Mounts'},
                              [10] = {en = 'map of Norg', category = 'Magical Maps'},
                              [11] = {en = 'map of Periqia', category = 'Magical Maps'}}}
    local game = {res = res, progress = {quests = {}, events = {}, key_items = {}, items = {[500] = 1}},
                  player = {main_job_id = 7, main_job_level = 75, jobs = {PLD = 75, WAR = 0}, skills = {sword = 200, cooking = 3}},
                  spells = {[900] = true}, bags = {inventory = 30, safe = 50, sack = 0, locker = 0}}
    local by_id = {}
    for _, found in ipairs(upgrades.sections(game)) do by_id[found.id] = found end
    local bag = by_id.storage.rows[1]
    assert(bag.note == '30 of 80 slots' and bag.items[1][2] == true and bag.items[2][2] == false and bag.quest)
    assert(by_id.storage.rows[4].done == false)                                 -- no Mog Sack
    assert(by_id.skills.rows[1].name == 'Sword' and by_id.skills.rows[1].note:find('200 of ', 1, true) == 1)
    assert(by_id['spells-WhiteMagic'].rows[1].note == 'PLD 5')
    assert(by_id.trusts.rows[1].done and by_id.mounts.rows[1].name == 'Chocobo companion')
    assert(by_id.crafts.rows[1].note == 'level 3' and not by_id.crafts.counted)
    assert(#by_id.maps.rows == 1 and by_id.maps.rows[1].name == 'Map of Norg')      -- not an instance's map
    assert(by_id.maps.rows[1].places[1].note:find('gil', 1, true))
    assert(not by_id.gear)                                                      -- level 75
    if wiki then      -- gear sets, from level 99
        res.items[600] = {en = 'Knobkierrie'}
        game.player.main_job_id, game.player.jobs, game.stored = 1, {WAR = 99}, {[600] = {{'Mog Safe', 1}}}
        local gear
        for _, found in ipairs(upgrades.sections(game)) do gear = found.id == 'gear' and found or gear end
        assert(gear.name == 'Gear sets: Warrior' and gear.rows[1].gear and gear.rows[1].note:find('^1 of '))
        assert(gear.rows[1].from['Nyame Mail'][1][1]:find('Pilgrim Moogle', 1, true))
        game.player.main_job_id, game.player.jobs, game.stored = 7, {PLD = 75, WAR = 0}, nil
    end

    if not wiki then
        game.stored = {[503] = {{'inventory', 4}}}
        assert(upgrades.sections(game)[1].id == 'storage')
    else
    -- Don't sell: what you hold that is still asked for, and not once its quest is done.
    res.items[501] = {en = 'Elixir', enl = 'elixir'}
    res.items[502] = {en = 'Chestnut', enl = 'chestnut'}
    game.stored = {[501] = {{'inventory', 1}, {'Mog Safe', 2}}, [502] = {{'inventory', 1}}}
    local kept = upgrades.sections(game)[1]
    assert(kept.id == 'keep' and #kept.rows == 1 and kept.rows[1].name == 'Elixir' and kept.rows[1].note == 'x3')
    assert(kept.rows[1].need:find('The Truth Lies Hid', 1, true) and kept.rows[1].quest)
    local truth = own_story.by_id['the-truth-lies-hid']
    local flags = {}
    for byte = 0, 31 do
        flags[byte + 1] = ('%02x'):format(byte == math.floor(truth.done_bit / 8) and 2 ^ (truth.done_bit % 8) or 0)
    end
    game.progress.quests[tostring(truth.done_log)] = table.concat(flags)
    kept = upgrades.sections(game)[1].rows[1]
    assert(kept.need:find('Forging New Bonds', 1, true) and not kept.need:find('The Truth Lies Hid', 1, true))
    -- What upgrades ask for has a section of its own.
    res.items[503] = {en = '100 Byne Bill', enl = '100 byne bill'}
    game.stored = {[503] = {{'inventory', 4}}}
    local found = upgrades.sections(game)
    assert(found[1].id == 'keep-upgrades' and found[1].rows[1].need:find('Relic Weapons', 1, true))
    assert(found[2].id ~= 'keep')
    -- The inventory and the storage can each be left out.
    game.stored = {[503] = {{'inventory', 4}, {'Mog Safe', 2}}}
    game.places = {inventory = false}
    local row = upgrades.sections(game)[1].rows[1]
    assert(row.note == 'x2' and row.need:find('In Mog Safe.', 1, true) and not row.need:find('inventory', 1, true))
    game.places = {storage = false}
    assert(upgrades.sections(game)[1].rows[1].note == 'x4')
    game.places = {inventory = false, storage = false}
    assert(upgrades.sections(game)[1].id ~= 'keep-upgrades')
    -- Where to gather them: the bag with the least else in it that has room.
    local function bag(name, size, ...) return {name = name, size = size, items = {...}} end
    local function gather(...)
        game.slots = {...}
        return upgrades.gather(game)
    end
    assert(gather(bag('inventory', 30, 503, 503, 9), bag('Mog Satchel', 80, 503, 8, 8), bag('Mog Safe', 60),
                  bag('Wardrobe', 80, 503), bag('Temporary', 10, 503))
           == "Keep what's in the Don't sell lists in one bag: move 3 items to the Mog Safe, which has nothing else in it."
              .. ' Gear in your wardrobes can stay there.')
    assert(gather(bag('inventory', 30, 503, 503), bag('Mog Sack', 1), bag('Mog Case', 30, 8))
               :find('move 2 items to the Mog Case, which has 1 other item in it.', 1, true))
    assert(gather(bag('inventory', 30, 503, 503, 503), bag('Mog Sack', 2), bag('Mog Case', 1))
               :find('The Mog Sack has the most room: 2 free.', 1, true))
    assert(gather(bag('Mog Sack', 30, 503)):find('is in the Mog Sack.', 1, true))
    assert(not gather(bag('inventory', 30, 9), bag('Mog Sack', 30)))
    assert(not gather(bag('inventory', 30, 503)))
    end
end
command('records')
frames()
do
    local at = assert(image('upgrades-mythril.png'), 'sidebar').set_position
    click(at[1] + 5, at[2] + 5)
end
need('Storage')
if wiki then
    need('In storage')
    press('In inventory')
    assert(image('checked.png') and image('check.png'), 'one filter off, one on')
    press('In inventory')
    assert(not image('check.png'))
else
    assert(not labelled('In storage'))
end
press('+ Storage')
-- The made-up bags are full size, so only the flowers are left to do.
need('Mog Safe 2')

-- A missing map's name leads to the quickest one that has it, and Go back returns to the list.
press('+ Maps')
press('Map of Davoi')
frames()
need('Map of Davoi from ')
need('600 gil')
press('Go back')
frames()
need('Map of Davoi')
assert(not text('Map of Davoi from '))

-- After switching characters the map window stands where the new one had it.
do
    local side = require('lib/side')
    local places = {{zone = 87, map = 1, dots = {}, boxes = {}, text = 't'}}
    local file = assert(io.open(root .. '/addon/data/memory-8.lua', 'w'))
    file:write('return {side = {100, 200, 300}}')
    file:close()
    events.logout()
    logged_in.id = 7
    events.login() events.prerender()
    side.open('a', nil, places, {1000, 440, 40})
    local first = prims.vanasuite_map_1.set_position
    assert(side.mouse(10, first[1] + 200, first[2] + 200, 1, false))
    side.work()
    assert(image('87-1-2x-128-128.bmp'), 'first character zoomed in')
    events.logout()
    logged_in.id = 8
    events.login() events.prerender()
    side.open('a', nil, places, {1000, 440, 40})
    local at = prims.vanasuite_map_1.set_position
    assert(image('87-1.bmp'), 'second character sees the whole map')
    assert(at[1] == 100 and at[2] == 200, at[1] .. ' ' .. at[2])
    events.logout()
end

-- A pick of expansion or quest does not outlast the login: the window opens where the story is.
do
    local store = require('lib/store')
    local path = root .. '/addon/data/memory-9.lua'
    store.save(path, {expansion = 'original', quest = 'moon-reading', running = 'moon-reading', campaign = 'sandoria'})
    logged_in.id = 9
    events.login() events.prerender()
    command('times')            -- anything that shows the window again
    frames()
    command('off')
    events.logout()
    local file = assert(io.open(path))
    local text = file:read('*a')
    file:close()
    local kept = store.load(path)
    assert(kept.expansion ~= 'original' and kept.quest == nil and kept.campaign == 'sandoria', text)
    logged_in.id = 7
end

-- Cutscenes are timed, and the median of the last 50 says how fast you read.
do  -- a zone another job is still reading, or was dropped in, is read again and not given up
    local map, budget = require('lib/map'), require('lib/budget')
    local zone_of, file_of, loaded = map.zone, map.file, package.loaded['lib/floors']
    package.loaded['lib/floors'] = nil
    local floors, reads = require('lib/floors'), 0
    local game = windower.ffxi_path
    windower.ffxi_path = root .. '/'
    local dll = assert(io.open(windower.ffxi_path .. 'FFXiMain.dll', 'wb'))
    dll:write('\226\229\6\169\237\38\244\66\21\244\129\127' .. ('\0'):rep(256))
    dll:close()
    local dat = assert(io.open(windower.ffxi_path .. 'ground.dat', 'wb'))
    dat:write(('\0'):rep(32))
    dat:close()
    map.zone = function() return {{0}, {1}} end
    map.file = function() reads = reads + 1 return 'ground.dat' end
    local job = coroutine.create(function() floors.at(1, 0, 0, 0) end)
    budget.job, budget.since, budget.slice = job, -1, 0
    assert(coroutine.resume(job))
    assert(coroutine.status(job) == 'suspended' and reads == 1)
    floors.at(1, 0, 0, 0)
    assert(reads == 2)
    floors.at(1, 0, 0, 0)
    assert(reads == 2 and coroutine.resume(job))
    budget.job = nil
    map.zone, map.file, package.loaded['lib/floors'] = zone_of, file_of, loaded
    os.remove(windower.ffxi_path .. 'FFXiMain.dll')
    windower.ffxi_path = game
end

do  -- saving never leaves half a file in the old one's place
    local store = require('lib/store')
    local path = root .. '/atomic.lua'
    assert(store.save(path, {a = 1}) and store.save(path, {a = 2}))
    assert(store.load(path).a == 2 and not io.open(path .. '.new'))
    -- A save cut off while writing leaves the old file.
    local file = assert(io.open(path .. '.new', 'w'))
    file:write('return {["a"]=')
    file:close()
    assert(store.load(path).a == 2)
    -- One cut off between removing and renaming leaves only the new one.
    assert(store.save(path, {a = 3}) and os.rename(path, path .. '.new'))
    assert(store.load(path).a == 3)
    os.remove(path .. '.new')
end

do
    local pace, store = require('lib/pace'), require('lib/store')
    local file = root .. '/pace.lua'
    local function scene_of(seconds, key)       -- event 87:1 has 400 words
        pace.watch(0, 0)
        pace.watch(4, 100)
        pace.answered(key or '87:1', 100 + seconds)
        for _ = 1, 3 do
            pace.work()
            cutscenes.work(1)
        end
    end
    local step = {done = {{event = '87:1'}}}
    cutscenes.length(step)
    cutscenes.work(1)
    pace.init(file)
    pace.set(true)
    for _ = 1, 4 do scene_of(60) end
    assert(pace.measured() == nil and cutscenes.length(step) == 'About 2 min of cutscene.')
    scene_of(60)
    assert(pace.measured() == 400)
    assert(cutscenes.length(step) == 'About 1 min of cutscene at your speed.', cutscenes.length(step))
    scene_of(36000)             -- away from the keyboard: not counted
    scene_of(5)                 -- skipped: nobody reads that fast, so not counted
    scene_of(60, '99:1')        -- an event the game's files don't say
    assert(pace.measured() == 400 and select(2, pace.measured()) == 5)
    for _ = 1, 50 do scene_of(240) end
    assert(pace.measured() == 100 and select(2, pace.measured()) == 50 and #store.load(file) == 50)
    assert(cutscenes.length(step) == 'About 4 min of cutscene at your speed.', cutscenes.length(step))
    pace.watch(0, 0)
    pace.watch(4, 0)
    pace.answered('87:2', 135)          -- a minute of it is the scene's own pause
    for _ = 1, 3 do pace.work() cutscenes.work(1) end
    assert(store.load(file)[50][2] == 75)
    pace.watch(0, 0)
    pace.watch(4, 0)            -- two events in a row: the second is timed from the first's answer
    pace.answered('87:1', 90)
    pace.answered('87:1', 165)
    for _ = 1, 4 do pace.work() end
    local kept = store.load(file)
    assert(kept[49][2] == 90 and kept[50][2] == 75)
    pace.set(false)             -- switched off: nothing timed, 200 words a minute again
    scene_of(60)
    assert(cutscenes.length(step) == 'About 2 min of cutscene.' and store.load(file)[50][2] == 75)
    store.save(file, {{400, 1, true}, {400, 3600, true}, {400, 60}, {400, 60, true}})     -- impossible times, and those with pauses in
    pace.init(file)
    assert(select(2, pace.measured()) == 1)
    pace.options(nil, true, false)      -- a slow reader: {400, 3600} counts
    assert(select(2, pace.measured()) == 2)
    pace.options(nil, true, true)
    assert(select(2, pace.measured()) == 3)
    pace.set(true)
    pace.options('100')                 -- your own speed goes before the measured one, also when not timing
    pace.set(false)
    assert(cutscenes.length(step) == 'About 4 min of cutscene at your speed.', cutscenes.length(step))
    assert(pace.own('5') == nil and pace.own('abc') == nil and pace.own(150.7) == 150)
    assert(pace.own('150.0') == 150 and pace.own('150.5') == 150 and pace.own('2000.5') == nil and pace.own('9.9') == nil)
    pace.options()
    assert(cutscenes.length(step) == 'About 2 min of cutscene.')
end

-- Through the game's own events: status 4 to the answer that ends it.
do
    local pace = require('lib/pace')
    logged_in.id = 7
    events.login() events.prerender()
    pace.init(root .. '/pace-2.lua')
    local function pass(status)
        logged_in.status = status
        local from = os.clock()
        while os.clock() - from < 0.11 do end
        events.prerender()
    end
    local function timed(injected, before_counted)
        pass(0)
        pass(4)
        local clock = os.clock
        os.clock = function() return clock() + 120 end      -- two minutes of reading
        events['outgoing chunk'](0x05B, ('\0'):rep(16) .. '\87\0\1\0', nil, injected)
        os.clock = clock
        if before_counted then before_counted() end
        frames(5)
        return select(2, pace.measured())
    end
    assert(timed(true) == 0)
    assert(timed() == 1)
    command('off')
    assert(timed() == 2)        -- also with the window closed
    command('')
    icon('settings')
    need('2 of 5 cutscenes timed')
    press('Reset read speed')
    need('0 of 5 cutscenes timed')
    assert(pace.measured() == nil and #require('lib/store').load(root .. '/pace-2.lua') == 0)
    -- Reset stays when nothing saved is inside the limits: only slow ones here, and counting them is off.
    require('lib/store').save(root .. '/pace-2.lua', {{400, 3600, true}})
    pace.init(root .. '/pace-2.lua')
    command('off') command('') icon('settings')      -- drawn again
    need('0 of 5 cutscenes timed')
    press('Reset read speed')
    assert(#require('lib/store').load(root .. '/pace-2.lua') == 0)
    -- Zoning or logging out before the words are counted doesn't lose the timing. The reading speed is yours,
    -- one for every character.
    assert(timed(nil, function() events['zone change'](87) end) == 1)
    assert(timed(nil, events.logout) == 2)
    -- A cutscene still running at logout is not timed for who logs in next.
    logged_in.id = 7
    events.login() events.prerender()
    pass(0)
    pass(4)
    events.logout()
    logged_in.id = 8
    events.login() events.prerender()
    events['outgoing chunk'](0x05B, ('\0'):rep(16) .. '\87\0\1\0', nil, false)
    frames(5)
    assert(select(2, pace.measured()) == 2)
    logged_in.id = 7
    events.logout()
end

-- Extra step icons: off until switched on; then a clock by steps with a cutscene, and arrows.
do
    logged_in.id = 7
    events.login() events.prerender()
    command('')
    local ui = require('lib/ui')
    assert(cutscenes.short(step) == '2 min', cutscenes.short(step))
    assert(cutscenes.short({done = {}}) == nil)
    assert(not image('clock.png'))
    icon('settings')
    local function switch(label)
        local row = need('Extra step icons').set_location[2]
        for _, object in pairs(texts) do
            if words(object) == label and visible(object) and math.abs(object.set_location[2] - row) < 8 then
                return click(object.set_location[1] + 2, object.set_location[2] + 5)
            end
        end
        error('no ' .. label)
    end
    switch('On')
    local rows = ui.layout(300, {{text = 'A step', signs = {time = '2 min', travel = true, fight = true, bag = 'bag-ready',
                                                    wait = 'game day'}}})
    local surface = ui.surface('signs_test_')
    local was = ui.use(surface)
    ui.begin()
    ui.list(0, 0, 300, 100, rows, 0, function() end)
    ui.finish()
    assert(image('clock.png') and image('travel.png') and need('2 min') and need('game day'))
    assert(image('swords.png') and image('bag-ready.png') and image('hourglass.png'))
    ui.clear()
    ui.use(was)
    switch('Off')
    events.logout()
end

do      -- a monster's picture: drawn from a made-up model, and shown in the map window
    local model, map = require('lib/model'), require('lib/map')
    local function block(kind, contents)
        contents = contents .. ('\0'):rep((16 - #contents % 16) % 16)
        return 'name' .. le32(kind + (#contents / 16 + 1) * 128) .. ('\0'):rep(8) .. contents
    end
    local zero, one = '\0\0\0\0', '\0\0\128\63'
    local bone = le16(0) .. zero:rep(3) .. one .. zero:rep(3)
    -- One triangle without normals: its list at byte 36, counts at 70, weights at 74, corners at 86 (halved below).
    local head = le16(0) .. le16(1) .. le16(0) .. le32(18) .. le16(17) .. le32(35) .. le16(0) .. le32(35) .. le16(1)
        .. le32(37) .. le16(6) .. le32(43) .. le16(18)
    local list = le16(0x54) .. le16(1) .. le16(0) .. le16(1) .. le16(2) .. zero:rep(6)
    local corners = zero:rep(3) .. one .. zero:rep(2) .. zero .. one .. zero
    local mesh = head .. list .. le16(3) .. le16(0) .. zero:rep(3) .. corners
    local data = block(0x29, le16(0) .. le16(1) .. bone) .. block(0x2A, mesh)
    local picture = assert(model.picture(data), 'no picture')
    assert(picture:sub(1, 4) == 'DDS ' and #picture == 128 + 256 * 256 * 4, #picture)
    local painted = select(2, picture:sub(129):gsub('\160\160\160\255', '')) + select(2, picture:sub(129):gsub('%z%z%z%z', ''))
    assert(picture:sub(129):find('[^%z]') and painted > 0, 'nothing drawn')
    assert(model.picture(block(0x29, le16(0) .. le16(0))) == nil)
    assert(model.file(268) == 1568 and model.file(1500) == 51795 and model.file(3000) == 99907)
    assert(model.of('Forest Hare', 101) == 268 and model.of('Ding Bats', 88) == 263 and not model.of('Nobody', 1))

    local side, of, dat = require('lib/side'), model.of, map.dat
    model.of = function() return 1 end
    map.dat = function() return data end
    events.login()
    events.prerender()
    command('')
    local places = {{zone = 87, map = 1, dots = {}, boxes = {}, text = 'x'}}
    side.open('Made-up Monster', nil, places, {1000, 440, 40}, true)
    need('Drawing...')
    frames(50)
    assert(image('model-1.dds'), 'no picture in the window')
    local small = image('model-1.dds').set_size[1]
    local at = image('model-1.dds').set_position
    click(at[1] + 5, at[2] + 5)
    assert(image('model-1.dds').set_size[1] > small, 'a click makes it large')
    side.open('Made-up Person', nil, places, {1000, 440, 40})
    assert(not image('model-1.dds'))
    model.of, map.dat = of, dat
    command('off')
    events.logout()
end

-- A step that scans puts a mark on the map for a point the game has loaded.
do
    local story, ffxi = own_story, windower.ffxi
    local step_at, array = story.step_at, ffxi.get_mob_array
    story.step_at = function(...)
        local step = {}
        for key, value in pairs(step_at(...) or {}) do step[key] = value end
        step.zone, step.scan, step.spot, step.places = 87, {[87] = 'Logging Point'}, nil, nil
        return step
    end
    ffxi.get_mob_array = function() return {{id = 1, name = 'Logging Point', x = 100, y = -100, valid_target = true}} end
    local ringed
    local function marks()
        local count = 0
        ringed = 0
        for _, prim in pairs(prims) do
            local color = prim.set_color
            if color and color[2] == 60 and color[3] == 235 and color[4] == 90 and visible(prim) then
                if prim.set_size[1] == 3 then ringed = ringed + 1 else count = count + 1 end
            end
        end
        return count
    end
    local details, made_bring = own_story.details, nil
    assert(details(own_story.by_id['the-price-of-valor']).bring[1].several)
    own_story.details = function(quest)
        local made = {}
        local made_from = details(quest)
        for key, value in pairs(made_from) do made[key] = value end
        made.steps = {}
        for index, step in ipairs(made_from.steps) do
            made.steps[index] = {}
            for key, value in pairs(step) do made.steps[index][key] = value end
            made.steps[index].scan = {[87] = 'Logging Point'}
        end
        made.bring = made_bring or {{item = 500, name = 'Test Item', ['until'] = 99, several = 'It can break on any try.'}}
        return made
    end
    events.login()
    events.prerender()
    command('')
    frames(50)
    need('Bring several: Test Item')
    need('It can break on any try.')
    need('Run around with the map')
    assert(marks() == 1, 'no mark for the logging point: ' .. marks())
    assert(ringed > 0, 'no circle for the range')
    command('off')
    -- Any of several will do: without one, the line says which to get.
    made_bring = {{item = 60000, name = 'Test Rod', any = 'fishing rod', others = {['60001'] = 'Other Rod'}, ['until'] = 99}}
    command('')
    frames(50)
    need('Bring any fishing rod. To get one: Test Rod')
    command('off')
    events.logout()
    story.step_at, ffxi.get_mob_array, own_story.details = step_at, array, details
end

-- Progress can change while the window stays open. Advance the clock past the next inventory check.
do
    local clock, info = os.clock, windower.ffxi.get_info
    local elapsed = 0
    os.clock = function() return clock() + elapsed end
    local function refresh()
        elapsed = elapsed + 1.1
        frames(2)
    end
    local function login(id)
        events.logout()
        logged_in.id, logged_in.status = id, 0
        events.login()
        events.prerender()
    end
    local function choose(name)
        command('find', name:lower())
        press(name .. ' (')
        frames()
        wheel(40)
    end

    login(10)
    local function main_map()
        for _, object in pairs(prims) do
            if visible(object) and object.set_texture and object.set_texture[1]:find('87-1', 1, true) then return object end
        end
    end
    local main = assert(main_map())
    local at, size = main.set_position, main.set_size
    assert(mouse(10, at[1] + size[1] / 2, at[2] + size[2] / 2, 1))
    frames()
    assert(main_map().set_texture[1]:find('87-1-2x-', 1, true))
    login(11)
    assert(main_map().set_texture[1]:find('87-1.bmp', 1, true), 'main map kept the previous zoom')

    choose('Breaking the Ice')
    tick()
    frames()
    for count = 1, 2 do
        bag[2] = {id = 856, count = count}
        refresh()
        need('Get 3 Rabbit Hides')
    end
    wheel(40)
    press('Have a Raaz Tusk')
    frames()
    need('Reading step 3')
    bag[3] = {id = 856, count = 1}
    refresh()
    need('Get a Raaz Tusk')
    assert(not text('Reading step 3'))
    bag[2], bag[3] = nil, nil
    refresh()
    assert(not text('Reading step 3'), 'the old preview came back')
    need('Get 3 Rabbit Hides')

    choose('Chocobo Panic')
    local function marker()
        local y = need('Get Grauberg Greens').set_location[2]
        for _, object in pairs(prims) do
            if visible(object) and object.set_texture and math.abs(object.set_position[2] - y) < 3 then
                local state = object.set_texture[1]:match('mythril%-(%w+)%.png$')
                if state then return state end
            end
        end
    end
    assert(marker() == 'todo')
    bag[2] = {id = 5444, count = 1}
    refresh()
    assert(marker() == 'done', 'the later step did not tick')
    need('Talk to Kuoh Rhel')
    bag[2] = nil
    refresh()
    assert(marker() == 'todo', 'the later step stayed ticked')

    choose('Better Part of Valor')
    press('Talk to Leadavox')
    frames()
    press('Continue from here')
    windower.ffxi.get_info = function() return {zone = 83, time = 720} end
    events['zone change'](83)
    frames()
    need('Talk first: Leadavox')
    events['outgoing chunk'](0x05B, ('\0'):rep(16) .. le16(83) .. le16(101))
    refresh()
    need('Trade the Gnole Claw to Leadavox')
    need('You have talked to Leadavox')
    assert(not text('Talk first: Leadavox'))
    events.logout()
    os.clock, windower.ffxi.get_info = clock, info
end

os.execute('rm -r "' .. root .. '"')
-- Every spot where a gathering point was seen is kept, also over a reload; one is bright only while loaded.
do
    local scan = require('lib/scan')
    local ffxi, mobs = windower.ffxi, {}
    local array, file = ffxi.get_mob_array, os.tmpname()
    os.remove(file)
    ffxi.get_mob_array = function() return mobs end
    scan.init(file)
    local point = {id = 1, name = 'Logging Point', x = 40, y = 0, z = 0, valid_target = true}
    local function only(live)
        local points = scan.points()
        assert(#points == 1 and points[1].x == 40 and points[1].live == live, #points)
    end
    mobs = {point, {id = 2, name = 'Logging Point', x = 0, y = 0, valid_target = true},
            {id = 3, name = 'Rabbit', x = 5, y = 5, valid_target = true}}
    assert(scan.look(81, 'Logging Point'))
    only(true)
    assert(not scan.look(81, 'Logging Point'))
    mobs = {}
    assert(scan.look(81, 'Logging Point'))
    only(false)
    scan.look(82, 'Logging Point')
    assert(#scan.points() == 0, 'another zone')
    scan.forget()
    scan.init(file)
    scan.look(81, 'Logging Point')
    only(false)
    -- Two points directly above one another stay separate, even after reloading the saved spots.
    local floors = require('lib/floors')
    local at = floors.at
    floors.at = function(_, _, _, height) return height + 1 end
    mobs = {point}
    scan.look(81, 'Logging Point')
    point.z = 1
    assert(scan.look(81, 'Logging Point'))
    scan.forget()
    scan.init(file)
    scan.look(81, 'Logging Point')
    local points = scan.points()
    assert(#points == 2)
    for _, spot in ipairs(points) do assert(spot.live == (spot.floor == 2)) end
    floors.at = at
    -- No mob list: nothing is loaded, and the saved spots stay.
    mobs = nil
    assert(scan.look(81, 'Logging Point'))
    points = scan.points()
    assert(#points == 2 and not points[1].live and not points[2].live)
    os.remove(file)
    ffxi.get_mob_array = array
end
-- A zoomed map with nowhere to go follows you, but leaves a part you zoomed to elsewhere.
do
    local zoom = require('lib/zoom')
    local view = zoom.new()
    zoom.on(view, 'a')
    assert(not zoom.follow(view, 500, 500), 'the whole map moved')
    assert(zoom.turn(view, true, 0.5, 0.5))         -- 128..384
    assert(not zoom.follow(view, 500, 500), 'left the part zoomed to')
    assert(not zoom.follow(view, 256, 256), 'moved while in the middle')
    for _, at in ipairs({360, 440, 512, 60, 0}) do      -- also a jump, as with a teleport
        zoom.follow(view, at, 256)
        local x, _, seen = zoom.point(view, at, 256, 512)
        assert(seen, 'off the map at ' .. at)
        assert(x >= 128 and x <= 384 or view.x == 0 or view.x == 256, 'near the edge at ' .. at)
    end
end

-- Your floor stays when no ground is right under you, as at a ledge (H-8 in Garlaige Citadel [S]).
do
    local floors = require('lib/floors')
    local at, near, far = floors.at
    floors.at = function(_, _, _, _, reach) if reach then return near end return far end
    near, far = 1, 1
    assert(floors.mine(164, -200, 50, 0) == 1)
    near, far = nil, 4
    assert(floors.mine(164, -200, 57, 0) == 1)
    assert(floors.mine(164) == 1)               -- the game briefly doesn't say where you are
    assert(floors.mine(200, 0, 0, 0) == 4)      -- another zone: nothing to keep
    near = 4
    assert(floors.mine(164, -200, 57, 4) == 4)  -- down there
    floors.at = at
end

-- Of an exclusive pair, the story does not ask for the other one after you take one.
do
    story.list()
    local completed, active = story.completed, story.active
    story.completed = function(quest) return quest.id == 'the-rivalry' end
    story.active = function() return false end
    local memory = {ticks = {}, logs = {}, events = {}}
    local progress = {quests = {}, events = {}, key_items = {}, items = {}}
    local before = story.by_id['the-rivalry']
    assert(story.after(before, memory, progress).id ~= 'the-competition')
    story.completed, story.active = completed, active
    for _, id in ipairs({'the-swarm', 'a-moonlight-requite', 'ad-infinitum'}) do assert(story.by_id[id].open, id) end
end

-- A step that lists who to talk to: what to say shows while you talk to one of them.
do
    local talk, story = require('lib/talk'), own_story
    local mob, places = windower.ffxi.get_mob_by_target, story.places
    local step = {zone = 87, talk = {{spot = 'quiz', gives = 'up to 6', say = {'Smilodons'}}, {spot = 'knight', gives = '1'}}}
    story.places = function() return {[87] = {quiz = {label = 'Farouel, K-7'}, knight = {label = 'Andagge, H-9'}}} end
    local name = 'Farouel'
    windower.ffxi.get_mob_by_target = function() return name and {name = name} end
    local function said() return text('Smilodons') ~= nil end
    local function ask() return step end
    talk.watch(0, 87, ask)
    assert(not said())
    talk.watch(4, 87, ask)
    assert(said() and text('Farouel, up to 6'))
    name = nil
    talk.watch(4, 87, ask)      -- stays for the whole conversation
    assert(said())
    talk.watch(0, 87, ask)
    assert(not said())
    for _, other in ipairs({'Andagge', 'Somebody'}) do       -- nothing to say to them
        name = other
        talk.watch(4, 87, ask)
        assert(not said())
    end
    name = 'Farouel'
    talk.watch(4, 88, ask)
    assert(not said())
    -- The next one you talk to replaces what is up, even when the status never left 4.
    step.talk[3] = {spot = 'other', gives = 'up to 8', say = {'Gnole Claw'}}
    story.places = function() return {[87] = {quiz = {label = 'Farouel, K-7'}, knight = {label = 'Andagge, H-9'}, other = {label = 'Vichauxdat, I-8'}}} end
    name = 'Vichauxdat'
    talk.watch(4, 87, ask)
    assert(text('Vichauxdat, up to 8') and not said())
    name = 'Farouel'
    talk.watch(4, 87, ask)
    assert(said() and not text('Gnole Claw'))
    name = 'Andagge'            -- nothing to say to them: nothing left up
    talk.watch(4, 87, ask)
    assert(not said())
    talk.watch(0, 87, ask)
    windower.ffxi.get_mob_by_target, story.places = mob, places
end

-- A step against the clock: it starts when you are first seen inside, and stops when you are out.
do
    local find, here = require('lib/story'), windower.ffxi.get_info
    local zone = 87
    windower.ffxi.get_info = function() return {zone = zone, time = 720} end
    command('find', 'dungeons', 'and', 'dancers')
    press('Dungeons and Dancers (')
    wheel(20)
    tick()
    local buffs = logged_in.buffs
    logged_in.buffs = {}
    zone = 86
    local clock = os.clock
    local later = clock() + 100
    os.clock = function() later = later + 2 return later end
    frames(5)
    need('of 30:00 gone')
    zone = 87
    frames(5)
    assert(not text('of 30:00 gone'), 'still counting outside')
    logged_in.buffs, os.clock, windower.ffxi.get_info = buffs, clock, here
end

-- A monster whose place is not known still gets a window that says so.
do
    local found = require('lib/search').maps('monster', 'No Such Beast', 87)
    assert(found[1].text:find('Where in the zone is not known', 1, true) and not found[1].map)
end

-- A route still leads somewhere when the most crowded place can't be a target, or no map can be told.
do
    local search, route = require('lib/search'), require('lib/route')
    local monsters = search.in_zone(87).m
    local map_of, spot = route.map_of, search.spot
    -- Two places close together and one on its own.
    monsters['Made Beast'] = {low = 1, high = 1, at = '0,0,0;1,0,0;90,0,0'}
    route.map_of = function() return 1 end
    search.spot = function(_, id) return id == 'monster:Made Beast:3' and {} or nil end
    local found = search.maps('monster', 'Made Beast', 87)
    assert(found[1].go.spot == 'monster:Made Beast:3', found[1].go.spot)
    route.map_of = function() return nil end
    found = search.maps('monster', 'Made Beast', 87)
    assert(#found == 1 and not found[1].map and found[1].go.zone == 87 and not found[1].go.spot)
    assert(found[1].text:find('3 spawn points. Which map of the zone is not known.', 1, true), found[1].text)
    route.map_of, search.spot, monsters['Made Beast'] = map_of, spot, nil
end

-- Zoning: the bags read as empty until they are in, which must not be taken for progress.
do
    events['incoming chunk'](0x00B, '\0\0\0\0')
    frames(5)
    events['incoming chunk'](0x01D, '\0\0\0\0\1')
    frames(5)
end

-- No key items at all is the game not having said yet, not a key item handed over.
do
    local story = own_story
    local quest = story.by_id['what-price-loyalty']
    local function at(key_items)
        return (story.step(quest, {ticks = {}, marks = {}}, {quests = {['136'] = ('00'):rep(6) .. '04' .. ('00'):rep(25), ['200'] = ('00'):rep(32)}, events = {}, key_items = key_items, items = {}}))
    end
    assert(at({[1171] = true}) == at({[385] = true}) - 1)
    assert(at({}) == at({[1171] = true}), 'empty key items tick not_key_item')
end

-- The teleports route: a new order that is less than a second quicker counts, one that takes as long doesn't.
do
    local collect = require('lib/collect')
    local order = collect.order({{0, 5}, {5, 0}, {20, 19.6}}, {{}, {}, {}}, {}, 2, 0)
    local found = order:compare({1, 2}, {20, 5}, {2, 1})
    assert(found and found[1] == 19.6 and found[2] == 5)
    order.times[3] = {20, 20}
    assert(order:compare({1, 2}, {20, 5}, {2, 1}) == nil)
    order.times = {{0, 0.3}, {0.2, 0}, {0.1, 0.2}}      -- 0.1 + 0.3 and 0.2 + 0.2 differ in the last digit
    assert(order:compare({1, 2}, {0.1, 0.3}, {2, 1}) == nil)
end

-- A click on a square takes it through three colours and off; a double click puts your marker there, with a route.
do
    local marks, route = require('lib/marks'), require('lib/route')
    os.execute('mkdir -p "' .. windower.addon_path .. 'data"')     -- an earlier test takes it away
    events.logout()
    events.login()
    events.prerender()
    command('go', '')
    frames()
    local shown = assert(image('87-1.bmp'), 'no map')
    local at, size = shown.set_position, shown.set_size[1]
    local function on_map(px, py) return at[1] + px * size / 512, at[2] + py * size / 512 end
    local function kept() return require('lib/store').load(windower.addon_path .. 'data/memory-' .. logged_in.id .. '.lua') end
    local x, y = on_map(112, 112)       -- the middle of square D-4
    for _, colour in ipairs({1, 2, 3, 0}) do
        click(x, y)
        assert((((kept().squares or {})['87-1'] or {})['D-4'] or 0) ~= colour, 'marked before a second click could come')
        marks.work(os.clock() + 1)
        assert((((kept().squares or {})['87-1'] or {})['D-4'] or 0) == colour, 'colour ' .. colour)
    end
    local function double(px, py)
        local mx, my = on_map(px, py)
        click(mx, my)
        click(mx, my)
        frames()
    end
    double(112, 112)
    local marker = assert(kept().marker, 'no marker')
    assert(marker.label == 'your marker, D-4' and marker.map == 1 and marker.zone == 87, marker.label)
    assert(math.abs(marker.world[1] - (112 - 256) / 0.8) < 2 and math.abs(marker.world[2] - (256 - 112) / 0.8) < 2)
    assert(route.spot(87, 'marker') and not route.spot(88, 'marker'))
    need('your marker, D-4')
    assert(image('marker.png'), 'no pin')
    assert(not (kept().squares or {})['87-1'], 'a double click marked the square')
    at, size = image('87-1.bmp').set_position, image('87-1.bmp').set_size[1]
    double(112, 112)
    assert(not kept().marker, 'the marker stays')
    assert(not text('your marker'))
    -- The map window takes the same clicks.
    command('off')
    events.prerender()
    command('go', '')
    frames()
    local gx, gy, gw = window()
    require('lib/side').open('Somewhere', nil, {{zone = 87, map = 1, dots = {}, boxes = {}, text = 'x'}}, {gx, gw, gy})
    local other
    for _, object in pairs(prims) do
        if object.set_texture and object.set_texture[1]:find('87-1.bmp', 1, true) and object.set_position[1] < gx then other = object end
    end
    assert(other, 'no map in the window')
    local x2, y2 = other.set_position[1] + 112 * other.set_size[1] / 512, other.set_position[2] + 112 * other.set_size[1] / 512
    click(x2, y2)
    marks.work(os.clock() + 1)
    assert(kept().squares['87-1']['D-4'] == 1, 'the window does not mark')
    click(x2, y2)
    click(x2, y2)
    assert(kept().marker and kept().marker.label == 'your marker, D-4', 'no marker from the window')
end

do      -- Settings: About, and Data gathering, which saves the list and opens a new issue
    local report = require('lib/report')
    local done
    for _, quest in ipairs(require('lib/story').list()) do
        if quest.done_bit then done = quest break end
    end
    log(done.done_log, set_bits(done.done_bit))
    frames()
    command('')
    icon('settings')
    frames()
    os.execute('mkdir -p "' .. windower.addon_path .. 'data"')
    read_on('Report completed quests')
    press('Report completed quests')
    frames()
    local file = io.open(windower.addon_path .. 'data/' .. report.file)
    if file then
        local saved = file:read('*a')
        file:close()
        assert(saved:find(done.id .. ' | ' .. done.name .. ' | ' .. done.sum .. '\n', 1, true), saved)
        assert(opened:find(report.bug, 1, true) == 1 and #opened <= report.longest, opened)
    end
    assert(file, 'no list saved')
    local short, filled = report.address('a b')
    assert(filled and short:find('body=a%20b', 1, true), short)
    local long, whole = report.address(('x'):rep(report.longest))
    assert(not whole and #long <= report.longest, long)
    read_on('Report a problem')
    press('Report a problem')
    assert(opened == report.bug, opened)
end

print('ok')

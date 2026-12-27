-- Quest Compass: tells the desktop app where you are and how far your quests are.
-- Read-only: it sends nothing to the game or the server, only writes two files in its data folder.
-- License: GPL-3.0-or-later.
_addon.name = 'QuestCompass'
_addon.author = 'quest-compass'
_addon.version = '0.2'
_addon.commands = {'questcompass', 'qc'}

local POSITION_DELAY, HEARTBEAT, PROGRESS_DELAY = 0.2, 2, 1
local QUEST_LOG, DIALOG_CHOICE, STATUS_DATA, TELEPORTS = 0x056, 0x05B, 0x063, 6

local folder = windower.addon_path .. 'data/'
local quests, events = {}, {}       -- quest log type -> hex flags; finished cutscenes in order
local teleports = ''                -- which home points and survival guides are open, as hex
local last_position, last_progress
local next_position, next_beat, next_progress = 0, 0, 0

local function write(name, text)
    local file = io.open(folder .. name, 'w')
    if file then
        file:write(text)
        file:close()
    end
    return file ~= nil
end

local function u16(data, at)
    local low, high = data:byte(at, at + 1)
    return low + high * 256
end

local function position()
    local info = windower.ffxi.get_info()
    local me = info.logged_in and windower.ffxi.get_mob_by_target('me')
    if not me then
        return ('"logged_in":%s,"zone":%d'):format(tostring(info.logged_in == true), info.zone or 0)
    end
    return ('"logged_in":true,"zone":%d,"x":%.2f,"y":%.2f,"z":%.2f,"facing":%.3f')
        :format(info.zone, me.x, me.y, me.z, me.facing or 0)
end

local function progress()
    local player = windower.ffxi.get_player()
    if not player then return end

    local key_items = {}
    for _, id in ipairs(windower.ffxi.get_key_items() or {}) do key_items[#key_items + 1] = id end
    table.sort(key_items)

    local counts, ids, items = {}, {}, {}
    for _, item in pairs(windower.ffxi.get_items(0) or {}) do
        if type(item) == 'table' and item.id and item.id > 0 then
            if not counts[item.id] then ids[#ids + 1] = item.id end
            counts[item.id] = (counts[item.id] or 0) + item.count
        end
    end
    table.sort(ids)
    for _, id in ipairs(ids) do items[#items + 1] = ('"%d":%d'):format(id, counts[id]) end

    local types, logs = {}, {}
    for kind in pairs(quests) do types[#types + 1] = kind end
    table.sort(types)
    for _, kind in ipairs(types) do logs[#logs + 1] = ('"%d":"%s"'):format(kind, quests[kind]) end

    local seen = {}
    for _, event in ipairs(events) do seen[#seen + 1] = '"' .. event .. '"' end

    return ('{"character":%d,"key_items":[%s],"items":{%s},"quests":{%s},"events":[%s],"teleports":"%s"}'):format(
        player.id, table.concat(key_items, ','), table.concat(items, ','),
        table.concat(logs, ','), table.concat(seen, ','), teleports)
end

local function hex(data)
    return (data:gsub('.', function(c) return ('%02x'):format(c:byte()) end))
end

local function read_quest_log(data)
    if #data < 38 then return end
    quests[u16(data, 37)] = hex(data:sub(5, 36))
end

-- 16 bytes each for home points, survival guides and waypoints, then 4 smaller masks.
local function read_teleports(data)
    if #data < 72 or u16(data, 5) ~= TELEPORTS then return end
    teleports = hex(data:sub(9, 72))
end

windower.register_event('load', function()
    if not windower.dir_exists(folder) then windower.create_dir(folder) end
    local data = windower.packets.last_incoming(QUEST_LOG)
    if data then read_quest_log(data) end
    data = windower.packets.last_incoming(STATUS_DATA)
    if data then read_teleports(data) end
end)

windower.register_event('incoming chunk', function(id, data)
    if id == QUEST_LOG then read_quest_log(data)
    elseif id == STATUS_DATA then read_teleports(data) end
end)

-- The game answers a cutscene or menu when it ends. Automated answers come halfway.
windower.register_event('outgoing chunk', function(id, data)
    if id ~= DIALOG_CHOICE or #data < 20 or data:byte(15) ~= 0 then return end
    events[#events + 1] = ('%d:%d'):format(u16(data, 17), u16(data, 19))
    if #events > 50 then table.remove(events, 1) end
end)

windower.register_event('logout', function()
    quests, events, teleports, last_progress = {}, {}, '', nil
end)

windower.register_event('prerender', function()
    local now = os.clock()
    if now >= next_position then
        next_position = now + POSITION_DELAY
        local text = position()
        if text ~= last_position or now >= next_beat then
            last_position, next_beat = text, now + HEARTBEAT
            write('position.json', '{' .. text .. '}')
        end
    end
    if now >= next_progress then
        next_progress = now + PROGRESS_DELAY
        local text = progress()
        if text and text ~= last_progress and write('progress.json', text) then last_progress = text end
    end
end)

windower.register_event('addon command', function()
    windower.add_to_chat(207, 'Quest Compass: ' .. (last_position and 'sending your position to the app.' or 'nothing sent yet.'))
end)

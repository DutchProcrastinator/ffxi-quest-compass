-- Run: luajit tests/test_addon.lua   (stand-in for Windower; writes to a temporary folder)
local handlers, now = {}, 100
local ran = {}
local folder = os.getenv('QC_TMP') .. '/'
os.clock = function() return now end
local inventory = {{id = 2521, count = 1}, {id = 0, count = 0}, {id = 2521, count = 2}, max = 80}
-- A Warp Ring that is ready again 600 seconds after 2002-01-01 in Japan, and a cudgel without charges.
local ring = {id = 28540, count = 1, extdata = '\1\1\0\64\88\2\0\0' .. ('\0'):rep(16)}
local cudgel = {id = 17040, count = 1, extdata = '\1\0\0\64' .. ('\0'):rep(20)}
local logged_in, bag_size = true, 80
windower = {
    addon_path = folder, dir_exists = function() return true end, create_dir = function() end,
    register_event = function(name, f) handlers[name] = f end, add_to_chat = function() end,
    packets = {last_incoming = function() end},
    send_command = function(text) ran[#ran + 1] = text end,
    ffxi = {
        get_info = function() return {logged_in = logged_in, zone = 87, time = 754} end,
        get_mob_array = function() return {} end,
        get_mob_by_target = function() return {x = -80, y = -125.3, z = -4, facing = 1.5} end,
        get_player = function() return logged_in and {id = 7, name = 'Tester "x"', jobs = {WHM = 99}, main_job_id = 3, main_job_level = 99, sub_job_id = 4, sub_job_level = 49, buffs = {579, 33, 249}} or nil end,
        get_spells = function() return {[122] = true, [123] = false, [1] = true, [900] = true} end,
        get_key_items = function() return {919, 5} end,
        get_bag_info = function() return {count = 2, max = bag_size} end,
        get_items = function(bag, index)
            if not bag then
                return {gil = 1234567, inventory = inventory, wardrobe = {max = 8, {id = 26177, count = 1}},
                        equipment = {left_ring = 1, left_ring_bag = 8, main = 0, main_bag = 0}}
            end
            if index then return bag == 8 and {id = 26177, count = 1} or nil end
            return bag == 0 and inventory or bag == 10 and {{id = 26177, count = 1}, {id = 500, count = 1}, ring, cudgel} or nil
        end,
    },
}
_addon = {}
dofile('addon/vanasuitelink/vanasuitelink.lua')
local function read(name) local f = assert(io.open(folder .. 'data/' .. name)); local t = f:read('*a'); f:close(); return t end
local function same(a, b) if a ~= b then error(('\n got %s\nwant %s'):format(a, b), 2) end end

handlers.load()
handlers['incoming chunk'](0x063, '\0\0\0\0\5\0\0\0' .. ('\9'):rep(64))
handlers['incoming chunk'](0x063, '\0\0\0\0\6\0\68\0' .. '\3' .. ('\0'):rep(63))
handlers['incoming chunk'](0x056, '\0\0\0\0' .. '\0\16' .. ('\0'):rep(30) .. '\136\0\0\0')
local function choice(automated) return ('\0'):rep(14) .. string.char(automated, 0, 88, 0, 3, 0) end
handlers['outgoing chunk'](0x05B, choice(1))
handlers['outgoing chunk'](0x05B, choice(0))
-- Menus: the packets hold 32 bytes of numbers. An arbiter answers only after the teleport choice.
local function menu(zone, id, first) return ('\0'):rep(8) .. first .. ('\0'):rep(31) .. '\0\0' .. string.char(zone, 0, id % 256, math.floor(id / 256)) .. ('\0'):rep(6) end
local function update(first) return '\0\0\0\0' .. first .. ('\0'):rep(31) end
local function ask(option) return ('\0'):rep(8) .. string.char(option, 0, 0, 0, 0, 0, 1, 0, 87, 0, 202, 1) end
handlers['incoming chunk'](0x034, menu(50, 101, '\1'))
handlers['incoming chunk'](0x034, menu(50, 102, '\2'))
handlers['incoming chunk'](0x05C, update('\3'))
handlers['outgoing chunk'](0x05B, ask(7)); handlers['incoming chunk'](0x05C, update('\4'))
handlers['outgoing chunk'](0x05B, ask(50)); handlers['incoming chunk'](0x05C, update('\5')); handlers['incoming chunk'](0x05C, update('\6'))
handlers['incoming chunk'](0x061, ('\0'):rep(12) .. '\3\99\4\49' .. '\16\39' .. '\32\78' .. ('\0'):rep(68) .. '\38' .. ('\0'):rep(20))
local clock = os.time
os.time = function() return 1700000000 end
handlers['incoming chunk'](0x118, '\24\1\0\0\5\0\0\0')
os.time = clock
os.time = function() return 1700000005 end
handlers.prerender()
os.time = clock
same(read('position.json'), '{"logged_in":true,"zone":87,"x":-80.00,"y":-125.30,"z":-4.00,"facing":1.500,"time":754}')
same(read('progress.json'), '{"character":7,"key_items":[5,919],"items":{"2521":3},"quests":{"136":"0010' .. ('00'):rep(30) .. '"},"events":["88:3"],"teleports":"03' .. ('00'):rep(63)
    .. '","menus":{"50:101":"01' .. ('00'):rep(31) .. '","87:458":"05' .. ('00'):rep(31) .. '"},"jobs":{"3":99,"4":49},"gear":[26177],"warps":{"28540":1009811400},"bonus":[249,579],"spells":[122],"gil":1234567,"bag":[2,80],"exp":[10000,20000],"currencies":{"2":[1700000000,"1801000005000000"]},"unity":true,"session":1700000005}')
logged_in = false; now = 110
handlers.logout(); handlers.prerender()
same(read('position.json'), '{"logged_in":false,"zone":87}')
-- After a new login the menus come back from the file, for this character only.
logged_in = true; now = 120; handlers.prerender()
assert(read('progress.json'):find('"87:458":"05', 1, true))
assert(not read('progress.json'):find('unity', 1, true))
assert(read('progress.json'):find('"currencies":{"2":[1700000000,', 1, true))
-- The teleporters too, until the game sends them again.
assert(read('progress.json'):find('"teleports":"03' .. ('00'):rep(63) .. '"', 1, true))
handlers['incoming chunk'](0x063, '\0\0\0\0\6\0\68\0' .. '\7' .. ('\0'):rep(63))
-- The app's commands: once each, only Superwarp and FastCS, fresh and for this character.
local function request(text, character, age)
    local f = assert(io.open(folder .. 'data/command.txt', 'w'))
    f:write(('%d %d %s\n'):format(os.time() - (age or 0), character or 7, text))
    f:close()
    now = now + 0.3; handlers.prerender()
end
request('//hp por 1'); request('//lua unload fastcs'); request('//ew exit'); request('//vanasuite')
for _, text in ipairs({'//hp set', '//hp all por', '//hp a por', '//sg p x', '//hp w ALL por', '//hp por set', '//lua load other', '//hp a;input /shutdown', '/shutdown',
    '//hp missing', '//hp warp por 1', '//hp w por 1', '//hp Help', '//sg missing', '//un missing', '//ca return', '//ca port 1',
    '//po assault', '//po return x', '//hp  missing', '//ew domain'}) do request(text) end
request('//sg por', 7, 60); request('//sg por', 8)
same(table.concat(ran, '|'), 'input //hp por 1|lua unload fastcs|input //ew exit|lua load vanasuite; wait 1; vanasuite')
assert(io.open(folder .. 'data/command.txt'), "another character's request stays")
os.remove(folder .. 'data/command.txt')
-- The signature count comes from the chat, not from what another player says.
handlers['incoming text']('\30\2You have gathered 24 signatures for the north-bound petition!\30\1')
handlers['incoming text']('Somebody : You have gathered 99 signatures for the north-bound petition!')
now = 130; handlers.prerender()
assert(read('progress.json'):find('"petition":24', 1, true))
same(read('teleports-7.txt'), '07' .. ('00'):rep(63))
-- The profile and the bags, from the packets and from Windower.
local function packet(length, fields)
    local bytes = {}
    for i = 1, length do bytes[i] = 0 end
    for at, value in pairs(fields) do
        for i = 0, value[2] - 1 do bytes[at + 1 + i] = math.floor(value[1] / 256 ^ i) % 256 end
    end
    return (string.char((table.unpack or unpack)(bytes)))
end
handlers['incoming chunk'](0x061, packet(112, {[0x0C] = {3, 1}, [0x44] = {4, 2}, [0x46] = {10, 2}, [0x54] = {119, 1},
    [0x58] = {6 + 3 * 32 + 5000 * 1024, 4}, [0x65] = {17, 1}, [0x68] = {123456, 4}, [0x6C] = {200000, 4}}))
handlers['incoming chunk'](0x01B, packet(132, {[0x6D] = {20, 1}, [0x6F] = {5, 1}}))
handlers['incoming chunk'](0x063, packet(16, {[0x04] = {2, 2}, [0x08] = {9000, 2}, [0x0A] = {30 + 128, 1}, [0x0C] = {75, 1}}))
handlers['incoming chunk'](0x112, packet(136, {[0x04] = {255, 1}, [0x84] = {1, 4}}))
handlers['incoming chunk'](0x112, packet(136, {[0x04] = {7, 1}, [0x84] = {2, 4}}))
handlers['incoming chunk'](0x00A, packet(200, {[0xA0] = {1000000, 4}}))
now = 140; handlers.prerender()
local about = read('profile.json')
for _, want in ipairs({'"character":7', '"name":"Tester \\u0022x\\u0022"', '"jobs":{"WHM":99}', '"trusts":[900]', '"spells":[1,122]', '"played":1000000',
    '"merit_points":{"limit":9000,"max":75,"points":30}', '"masters":{"1":20,"3":5}', '"eminence":"ff' .. ('00'):rep(127) .. '"',
    '"unity":6,"unity_points":5000,"unity_rank":3', '"master":17', '"exemplar":123456', '"title":4', '"item_level":119'}) do
    assert(about:find(want, 1, true), want .. ' not in ' .. about)
end
same(read('items.json'), '{"bags":{"inventory":{"items":[[2521,1],[2521,2]],"size":80},"wardrobe":{"items":[[26177,1]],"size":8}},"character":7,"equipment":{"left_ring":26177}}')
-- Nothing is written while zoning, when the bags can read as empty.
local before = read('progress.json')
handlers['incoming chunk'](0x00B, ('\0'):rep(30))
inventory = {max = 80}
now = 150; handlers.prerender()
same(read('progress.json'), before)
handlers['incoming chunk'](0x01D, '\0\0\0\0\0\0' .. ('\0'):rep(8))        -- one bag finished, not all
now = 160; handlers.prerender()
same(read('progress.json'), before)
handlers['incoming chunk'](0x01D, '\0\0\0\0\1\18' .. ('\0'):rep(8))
now = 170; handlers.prerender()
assert(read('progress.json'):find('"items":{}', 1, true))
bag_size = 0
before = read('progress.json')
inventory = {{id = 9, count = 1}, max = 80}
now = 180; handlers.prerender()
same(read('progress.json'), before)
-- A reload keeps the quest logs until a zone change.
bag_size, handlers = 80, {}
dofile('addon/vanasuitelink/vanasuitelink.lua')
handlers.load(); now = 190; handlers.prerender()
assert(read('progress.json'):find('"136":"0010', 1, true))
assert(read('progress.json'):find('"kept":true', 1, true))
handlers['incoming chunk'](0x00A, ('\0'):rep(200))
handlers['incoming chunk'](0x056, '\0\0\0\0' .. '\0\32' .. ('\0'):rep(30) .. '\136\0\0\0')
now = 200; handlers.prerender()
assert(read('progress.json'):find('"136":"0020', 1, true))
assert(not read('progress.json'):find('kept', 1, true))
assert(read('logs-7.txt'):find('q 136 0020', 1, true))
-- Records of Eminence: the set ones, which are done and what some wait for, kept over a reload.
handlers['incoming chunk'](0x111, packet(260, {[0x04] = {0xF00C, 2}}))
handlers['incoming chunk'](0x112, packet(136, {[0x04] = {0x0102, 2}, [0x84] = {0, 4}}))
handlers['incoming chunk'](0x110, packet(24, {[0x0C] = {5, 1}}))
handlers['incoming chunk'](0x061, packet(96, {[0x58] = {6, 1}}))
now = 210; handlers.prerender()
for _, want in ipairs({'"active":"0cf00000', '"0":"0201', '"bytes":"0500000000000000"', '"of_unity":6'}) do
    assert(read('progress.json'):find(want, 1, true), want)
end
handlers = {}
dofile('addon/vanasuitelink/vanasuitelink.lua')
handlers.load(); now = 220; handlers.prerender()
for _, want in ipairs({'"active":"0cf00000', '"0":"0201', '"bytes":"0500000000000000"', '"of_unity":6'}) do
    assert(read('progress.json'):find(want, 1, true), 'after a reload: ' .. want)
end
-- A cutscene holds the progress, and your answer to it says how long it took. A Warp Ring on, the zone-in and the
-- gathering points around you are told too.
local status, worn = 0, 28540
local player, items = windower.ffxi.get_player, windower.ffxi.get_items
windower.ffxi.get_player = function() local p = player(); p.status = status; return p end
windower.ffxi.get_items = function(bag, index)
    if not bag then return {gil = 1, equipment = {right_ring = 1, right_ring_bag = 8}} end
    if index then return {id = worn, count = 1} end
    return items(bag)
end
windower.ffxi.get_mob_array = function()
    return {{name = 'Mining Point', valid_target = true, x = 10.2, y = -20.6, z = 3}, {name = 'Goblin', valid_target = true, x = 1, y = 1},
            {name = 'Logging Point', valid_target = false, x = 5, y = 5}}
end
os.time = function() return 1700000100 end
handlers['incoming chunk'](0x00A, ('\0'):rep(200))
now = 230; handlers.prerender()
assert(read('position.json'):find(',"points":[["Mining Point",10,-21,3]]', 1, true), read('position.json'))
for _, want in ipairs({'"arrived":1700000100', '"warp_ring":true'}) do assert(read('progress.json'):find(want, 1, true), want) end
status, before = 4, read('progress.json')
now = 240; handlers.prerender()
worn = 1
now = 250; handlers.prerender()
same(read('progress.json'), before)
now = 252; handlers['outgoing chunk'](0x05B, choice(0), nil, true)         -- an add-on's answer is not yours
now = 260; handlers['outgoing chunk'](0x05B, choice(0), nil, false)
status = 0
now = 261; handlers.prerender()
assert(read('progress.json'):find('"timed":[[1700000100,"88:3",20.0]]', 1, true), read('progress.json'))
assert(not read('progress.json'):find('warp_ring', 1, true))
-- Loaded during a cutscene: what the file has of this character stays until it ends. A file of another character, or
-- none, is written at once: the app would have nothing of you.
local function started_in_a_scene(file)
    os.remove(folder .. 'data/progress.json')
    if file then
        local f = assert(io.open(folder .. 'data/progress.json', 'w'))
        f:write(file); f:close()
    end
    status, handlers = 4, {}
    dofile('addon/vanasuitelink/vanasuitelink.lua')
    handlers.load(); now = now + 10; handlers.prerender()
end
local own = '{"character":7,"quests":{}}'
started_in_a_scene(own)
same(read('progress.json'), own)
status = 0; now = now + 10; handlers.prerender()
assert(read('progress.json'):find('"key_items":', 1, true), 'after the scene')
for _, file in ipairs({'{"character":77,"quests":{}}', false}) do
    started_in_a_scene(file)
    assert(read('progress.json'):find('{"character":7,"key_items":', 1, true), 'nothing of you: ' .. tostring(file))
end
os.time = clock
print('add-on ok')

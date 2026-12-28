-- Run: luajit tests/test_addon.lua   (stand-in for Windower; writes to a temporary folder)
local handlers, now = {}, 100
local folder = os.getenv('QC_TMP') .. '/'
os.clock = function() return now end
local inventory = {{id = 2521, count = 1}, {id = 0, count = 0}, {id = 2521, count = 2}, max = 80}
-- A Warp Ring that is ready again 600 seconds after 2002-01-01 in Japan, and a cudgel without charges.
local ring = {id = 28540, count = 1, extdata = '\1\1\0\64\88\2\0\0' .. ('\0'):rep(16)}
local cudgel = {id = 17040, count = 1, extdata = '\1\0\0\64' .. ('\0'):rep(20)}
local logged_in = true
windower = {
    addon_path = folder, dir_exists = function() return true end, create_dir = function() end,
    register_event = function(name, f) handlers[name] = f end, add_to_chat = function() end,
    packets = {last_incoming = function() end},
    ffxi = {
        get_info = function() return {logged_in = logged_in, zone = 87, time = 754} end,
        get_mob_by_target = function() return {x = -80, y = -125.3, z = -4, facing = 1.5} end,
        get_player = function() return logged_in and {id = 7, main_job_id = 3, main_job_level = 99, sub_job_id = 4, sub_job_level = 49} or nil end,
        get_spells = function() return {[122] = true, [123] = false, [1] = true} end,
        get_key_items = function() return {919, 5} end,
        get_bag_info = function() return {count = 2, max = 80} end,
        get_items = function(bag) if not bag then return {gil = 1234567} end return bag == 0 and inventory or bag == 10 and {{id = 26177, count = 1}, {id = 500, count = 1}, ring, cudgel} or nil end,
    },
}
_addon = {}
dofile('addon/questcompass/questcompass.lua')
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
handlers.prerender()
same(read('position.json'), '{"logged_in":true,"zone":87,"x":-80.00,"y":-125.30,"z":-4.00,"facing":1.500,"time":754}')
same(read('progress.json'), '{"character":7,"key_items":[5,919],"items":{"2521":3},"quests":{"136":"0010' .. ('00'):rep(30) .. '"},"events":["88:3"],"teleports":"03' .. ('00'):rep(63)
    .. '","menus":{"50:101":"01' .. ('00'):rep(31) .. '","87:458":"05' .. ('00'):rep(31) .. '"},"jobs":{"3":99,"4":49},"gear":[26177],"warps":{"28540":1009811400},"spells":[122],"gil":1234567,"bag":[2,80],"exp":[10000,20000],"currencies":{"2":[1700000000,"1801000005000000"]},"unity":true}')
logged_in = false; now = 110
handlers.logout(); handlers.prerender()
same(read('position.json'), '{"logged_in":false,"zone":87}')
-- After a new login the menus come back from the file, for this character only.
logged_in = true; now = 120; handlers.prerender()
assert(read('progress.json'):find('"87:458":"05', 1, true))
assert(not read('progress.json'):find('unity', 1, true))
assert(read('progress.json'):find('"currencies":{"2":[1700000000,', 1, true))
print('add-on ok')

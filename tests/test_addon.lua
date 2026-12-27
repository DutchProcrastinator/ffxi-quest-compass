-- Run: luajit tests/test_addon.lua   (stand-in for Windower; writes to a temporary folder)
local handlers, now = {}, 100
local folder = os.getenv('QC_TMP') .. '/'
os.clock = function() return now end
local inventory = {{id = 2521, count = 1}, {id = 0, count = 0}, {id = 2521, count = 2}, max = 80}
local logged_in = true
windower = {
    addon_path = folder, dir_exists = function() return true end, create_dir = function() end,
    register_event = function(name, f) handlers[name] = f end, add_to_chat = function() end,
    packets = {last_incoming = function() end},
    ffxi = {
        get_info = function() return {logged_in = logged_in, zone = 87} end,
        get_mob_by_target = function() return {x = -80, y = -125.3, z = -4, facing = 1.5} end,
        get_player = function() return logged_in and {id = 7} or nil end,
        get_key_items = function() return {919, 5} end,
        get_items = function() return inventory end,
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
handlers.prerender()
same(read('position.json'), '{"logged_in":true,"zone":87,"x":-80.00,"y":-125.30,"z":-4.00,"facing":1.500}')
same(read('progress.json'), '{"character":7,"key_items":[5,919],"items":{"2521":3},"quests":{"136":"0010' .. ('00'):rep(30) .. '"},"events":["88:3"],"teleports":"03' .. ('00'):rep(63) .. '"}')
logged_in = false; now = 110
handlers.logout(); handlers.prerender()
same(read('position.json'), '{"logged_in":false,"zone":87}')
print('add-on ok')

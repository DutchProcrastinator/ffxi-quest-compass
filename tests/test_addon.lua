-- Runs the add-on against a stand-in for Windower and a made-up game folder (no game data): luajit tests/test_addon.lua
local root = os.tmpname()
os.remove(root)
assert(os.execute('mkdir -p "' .. root .. '/game/ROM/0" "' .. root .. '/addon"'))

local function le16(n) return string.char(n % 256, math.floor(n / 256) % 256) end
local function le32(n) return le16(n % 65536) .. le16(math.floor(n / 65536)) end
local function put(path, data)
    local file = assert(io.open(root .. '/game/' .. path, 'wb'))
    file:write(data)
    file:close()
end

-- Zones 87 and 88 with one map each, scales 0.8 and 0.2, no offset. Zone 87's image is file 5312.
local function entry(zone, index) return le16(zone) .. '\0\1\1\1' .. le16(0) .. le16(index) .. le16(0) .. le16(0) end
local anchor = '\87\0\0\1\1\4' .. ('\0'):rep(2) .. le16(0) .. le16(0) .. le16(0)
put('FFXiMain.dll', ('\0'):rep(32) .. anchor .. entry(88, 1) .. ('\0'):rep(32))
put('VTABLE.DAT', ('\0'):rep(5312) .. '\1')
put('FTABLE.DAT', ('\0'):rep(5312 * 2) .. le16(3))
local palette = ('\10\20\30\128'):rep(256)
local pixels = ('\5'):rep(16)
put('ROM/0/3.DAT', 'm_087_00' .. le32(40) .. le32(4) .. le32(4) .. ('\0'):rep(28) .. ('\0'):rep(4) .. palette .. pixels)

local events, prims, said = {}, {}, nil
_addon = {}
windower = {
    addon_path = root .. '/addon/', ffxi_path = root .. '/game/', windower_path = root .. '/none/',
    register_event = function(name, call) events[name] = call end,
    add_to_chat = function(_, text) said = text end,
    dir_exists = function() return false end,
    create_dir = function(path) os.execute('mkdir -p "' .. path .. '"') end,
    get_windower_settings = function() return {ui_x_res = 1920} end,
    ffxi = {get_info = function() return {zone = 87} end, get_mob_by_target = function() return {x = 100, y = -100} end},
    prim = setmetatable({}, {__index = function(_, call)
        return function(name, ...)
            if call == 'create' then prims[name] = {} elseif call == 'delete' then prims[name] = nil
            else prims[name][call] = {...} end
        end
    end}),
}
dofile((arg[0]:match('^(.*)tests/') or '') .. 'questcompanion/questcompanion.lua')

events.load()
events['addon command']('h-7')
local map, box, dot = prims.questcompanion_map, prims.questcompanion_box, prims.questcompanion_dot
assert(map and box and dot, said)
local file = assert(io.open(map.set_texture[1], 'rb'))
local image = file:read('*a')
file:close()
assert(image:sub(1, 2) == 'BM' and #image == 1078 + 16)
assert(image:sub(55, 58) == '\10\20\30\0' and image:sub(-16) == pixels)
assert(box.set_position[1] - map.set_position[1] == 240 and box.set_position[2] - map.set_position[2] == 208)
assert(dot.set_position[1] == map.set_position[1] + 80 - 4 and dot.set_position[2] == map.set_position[2] + 80 - 4)
events['addon command']('off')
assert(not prims.questcompanion_map and not prims.questcompanion_box)

os.execute('rm -r "' .. root .. '"')
print('ok')

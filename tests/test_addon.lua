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

local events, prims, texts, said = {}, {}, {}, nil
_addon = {}
windower = {
    addon_path = root .. '/addon/', ffxi_path = root .. '/game/', windower_path = root .. '/none/',
    register_event = function(name, call) events[name] = call end,
    add_to_chat = function(_, text) said = text end,
    dir_exists = function() return false end,
    create_dir = function(path) os.execute('mkdir -p "' .. path .. '"') end,
    get_windower_settings = function() return {ui_x_res = 1920, ui_y_res = 1080} end,
    ffxi = {get_info = function() return {zone = 87} end, get_mob_by_target = function() return {x = 100, y = -100} end},
}
local function objects(made)
    return setmetatable({}, {__index = function(_, call)
        return function(name, ...)
            if call == 'create' then made[name] = {} elseif call == 'delete' then made[name] = nil
            else made[name][call] = {...} end
        end
    end})
end
windower.prim, windower.text = objects(prims), objects(texts)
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
-- The square and the dot, in the place on the map that goes with its size.
local function check(size)
    assert(map.set_size[1] == size and map.set_size[2] == size)
    local x, y = map.set_position[1], map.set_position[2]
    assert(box.set_position[1] - x == 240 * size / 512 and box.set_position[2] - y == 208 * size / 512)
    assert(dot.set_position[1] == x + 80 * size / 512 - 4 and dot.set_position[2] == y + 80 * size / 512 - 4)
end
check(512)

local title = prims.questcompanion_title
local function mouse(kind, x, y) return events.mouse(kind, x, y, 0, false) end
local function click(x, y)
    assert(mouse(1, x, y) == true)
    assert(mouse(2, x, y) == true)
end
local function button(from_right)       -- 1 close, 2 maximize, 3 minimize
    click(title.set_position[1] + title.set_size[1] - (from_right - 1) * 22 - 11, title.set_position[2] + 11)
end
local function at() return title.set_position[1], title.set_position[2] end

assert(mouse(1, 5, 5) == false and not mouse(2, 5, 5) and not mouse(0, 6, 6))

-- Drag the title bar: the whole window moves.
local x, y = at()
mouse(1, x + 30, y + 10)
assert(mouse(0, x - 470, y + 60) == true)
mouse(2, x - 470, y + 60)
assert(title.set_position[1] == x - 500 and title.set_position[2] == y + 50)
check(512)

-- Drag the corner: the map and what is on it grow, then stop at the smallest and largest size.
x, y = at()
mouse(1, x + 510, y + 22 + 510)
mouse(0, x + 638, y + 22 + 600)
check(640)
assert(title.set_size[1] == 640 and title.set_position[1] == x)
mouse(0, 0, 0)
check(256)
mouse(0, 5000, 5000)
assert(map.set_position[1] + map.set_size[1] <= 1920 and map.set_position[2] + map.set_size[2] <= 1080)
mouse(2, 5000, 5000)

x, y = at()
local before = map.set_size[1]
button(2)
check(1058)
assert(title.set_position[1] == 431 and title.set_position[2] == 0)
button(2)
check(before)
assert(title.set_position[1] == x and title.set_position[2] == y)

button(3)
for _, part in ipairs({map, box, dot, prims.questcompanion_grip}) do assert(part.set_visibility[1] == false) end
assert(title.set_size[1] == 256)
button(3)
assert(map.set_visibility[1] and box.set_visibility[1] and dot.set_visibility[1])
check(before)

button(1)
assert(not next(prims) and not next(texts))
events['addon command']('size', '384')
map, box, dot = prims.questcompanion_map, prims.questcompanion_box, prims.questcompanion_dot
check(384)
events['addon command']('off')
assert(not next(prims) and not next(texts))

os.execute('rm -r "' .. root .. '"')
print('ok')

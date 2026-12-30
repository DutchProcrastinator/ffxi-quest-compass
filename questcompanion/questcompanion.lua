-- Quest Companion: the game's own map in a window in the game, with a square highlighted.
-- Read-only towards the game: it sends nothing, and writes only the map images in its own data folder.
_addon.name = 'QuestCompanion'
_addon.author = 'quest-companion'
_addon.version = '0.2'
_addon.commands = {'questcompanion', 'qcm'}

local FILE_BASES = {53295, 5312}
local MAP, BOX, DOT = 'questcompanion_map', 'questcompanion_box', 'questcompanion_dot'
local TITLE, GRIP, TEXT = 'questcompanion_title', 'questcompanion_grip', 'questcompanion_text'
local BUTTONS = {       -- from the right
    {name = 'close', label = 'X'},
    {name = 'max', label = 'O'},
    {name = 'min', label = '_'},
}
local DOT_SIZE = 8
local BAR, GRIP_SIZE = 22, 16                       -- title bar height (and button width), resize corner
local SMALLEST, MINIMIZED_WIDTH = 256, 256

local folder = windower.addon_path .. 'data/'
local zones                     -- zone -> {{number, scale, dx, dy, file}, ...}
local files                     -- file index -> path below the game's folder
local size, left, top = 512, nil, 40
local zone, floor, square       -- what is asked for: square is {column, row} from 0
local shown = false
local minimized, restore = false, nil       -- restore: {size, left, top} from before maximizing
local drag                                  -- {what = 'move' or 'size', x, y}: the mouse's offset
local held = false                          -- a press on the window: its release is not for the game
local next_dot = 0

local function say(text)
    windower.add_to_chat(207, 'Quest Companion: ' .. text)
end

local function read(path, count)
    local file = io.open(path, 'rb')
    if not file then return nil end
    local data = file:read(count or '*a')
    file:close()
    return data
end

local function u16(data, at)
    local low, high = data:byte(at, at + 1)
    return low + high * 256
end

local function s16(data, at)
    local value = u16(data, at)
    return value < 32768 and value or value - 65536
end

local function u32(data, at)
    return u16(data, at) + u16(data, at + 2) * 65536
end

local function le16(value)
    return string.char(value % 256, math.floor(value / 256) % 256)
end

local function le32(value)
    return le16(value % 65536) .. le16(math.floor(value / 65536))
end

-- The map table in FFXiMain.dll: entries of 14 bytes, found by two neighbouring ones (Bastok Markets [S], North Gustaberg [S]).
local function map_table()
    local dll = read(windower.ffxi_path .. 'FFXiMain.dll')
    if not dll then return nil end
    local anchor, from = nil, 1
    while not anchor do
        local at = dll:find('\87\0\0\1\1\4', from, true)
        if not at then return nil end
        if dll:sub(at + 14, at + 19) == '\88\0\0\1\1\1' then anchor = at end
        from = at + 1
    end
    local function valid(at)
        if at < 1 or at + 13 > #dll then return false end
        local id, maps = u16(dll, at), dll:byte(at + 5)
        return id > 0 and id < 400 and maps > 0 and maps <= 16
    end
    local first, last = anchor, anchor
    while valid(first - 14) do first = first - 14 end
    while valid(last) do last = last + 14 end
    local found = {}
    for at = first, last - 14, 14 do
        local id = u16(dll, at)
        found[id] = found[id] or {}
        table.insert(found[id], {dll:byte(at + 2), dll:byte(at + 5) * 0.2, s16(dll, at + 10), s16(dll, at + 12), u16(dll, at + 8)})
    end
    return found
end

local function file_table()
    local found = {}
    for number = 1, 9 do
        local suffix = number > 1 and tostring(number) or ''
        local base = windower.ffxi_path .. (number > 1 and 'ROM' .. number .. '/' or '')
        local used, where = read(base .. 'VTABLE' .. suffix .. '.DAT'), read(base .. 'FTABLE' .. suffix .. '.DAT')
        if used and where then
            for index = 1, #used do
                if used:byte(index) == number then
                    local place = u16(where, index * 2 - 1)
                    found[index - 1] = ('ROM%s/%d/%d.DAT'):format(suffix, math.floor(place / 128), place % 128)
                end
            end
        end
    end
    return found
end

-- XIPivot's overlay folders, the winning one first.
local function overlays()
    local base = windower.windower_path .. 'addons/XIPivot/data/'
    local settings = read(base .. 'settings.xml')
    local names = settings and settings:match('<overlays>(.-)</overlays>')
    local found = {}
    for name in (names or ''):gmatch('[^,]+') do
        found[#found + 1] = base .. 'DATs/' .. name:match('^%s*(.-)%s*$') .. '/'
    end
    return found
end

-- The image the game shows for a map: its contents, or nil.
local function map_file(id, entry)
    for _, base in ipairs(FILE_BASES) do
        local relative = files[base + entry[5]]
        local head = relative and read(windower.ffxi_path .. relative, 600)
        local number = head and head:match('m_(%d%d%d)_%d%d%(%z%z%z')
        if number and tonumber(number) == id then
            for _, overlay in ipairs(overlays()) do
                local data = read(overlay .. relative)
                if data then return data end
            end
            return read(windower.ffxi_path .. relative)
        end
    end
end

-- The game's picture as a file Windower can load: the pixels are copied, only the header is new.
local function convert(data)
    local start = data:find('%(%z%z%z', (data:find('m_', 1, true)))
    local width, height = u32(data, start + 4), u32(data, start + 8)
    local at = start + 40
    if data:sub(at, at + 3) == '3TXD' then      -- DXT3, as in overlays with larger maps: a DDS file
        local bytes = u32(data, at + 4)
        local head = 'DDS ' .. le32(124) .. le32(0x81007) .. le32(height) .. le32(width) .. le32(bytes) .. le32(0) .. le32(0)
            .. ('\0'):rep(44) .. le32(32) .. le32(4) .. 'DXT3' .. ('\0'):rep(20) .. le32(0x1000) .. ('\0'):rep(16)
        return head .. data:sub(at + 12, at + 11 + bytes), 'dds'
    end
    at = at + 4      -- 256 colours and a byte per pixel, bottom row first: the same as in a BMP
    local palette = data:sub(at, at + 1023):gsub('(...).', '%1\0')
    local pixels = data:sub(at + 1024, at + 1023 + width * height)
    local head = 'BM' .. le32(1078 + #pixels) .. le32(0) .. le32(1078)
        .. le32(40) .. le32(width) .. le32(height) .. le16(1) .. le16(8) .. le32(0) .. le32(#pixels) .. le32(0) .. le32(0)
        .. le32(256) .. le32(0)
    return head .. palette .. pixels, 'bmp'
end

local function hide()
    for _, name in ipairs({MAP, BOX, DOT, GRIP, TITLE}) do windower.prim.delete(name) end
    windower.text.delete(TEXT)
    for _, button in ipairs(BUTTONS) do windower.text.delete(TEXT .. button.name) end
    shown, drag = false, nil
end

local function rectangle(name, alpha, red, green, blue)
    windower.prim.create(name)
    windower.prim.set_color(name, alpha, red, green, blue)
    windower.prim.set_visibility(name, true)
end

local function label(name, text)
    windower.text.create(name)
    windower.text.set_font(name, 'Arial')
    windower.text.set_font_size(name, 10)
    windower.text.set_color(name, 255, 255, 255, 255)
    windower.text.set_bg_visibility(name, false)
    windower.text.set_text(name, text)
    windower.text.set_visibility(name, true)
end

local function place(name, x, y, width, height)
    windower.prim.set_position(name, x, y)
    windower.prim.set_size(name, width, height)
end

local function screen()
    local settings = windower.get_windower_settings()
    return settings.ui_x_res, settings.ui_y_res
end

-- The largest map that fits on the screen below a title bar.
local function largest()
    local width, height = screen()
    return math.max(SMALLEST, math.min(width, height - BAR))
end

local function window_width()
    return minimized and MINIMIZED_WIDTH or size
end

local function place_dot()
    local me = windower.ffxi.get_mob_by_target('me')
    local entry = zones[zone] and zones[zone][floor]
    if minimized or not me or not entry then return windower.prim.set_visibility(DOT, false) end
    local x = (me.x * entry[2] - entry[3]) * size / 512
    local y = (-me.y * entry[2] - entry[4]) * size / 512
    local inside = x >= 0 and x <= size and y >= 0 and y <= size
    windower.prim.set_position(DOT, left + x - DOT_SIZE / 2, top + BAR + y - DOT_SIZE / 2)
    windower.prim.set_visibility(DOT, inside)
end

-- Puts every part of the window where its size and position say, keeping it on the screen.
local function layout()
    local screen_width, screen_height = screen()
    size = math.floor(math.max(SMALLEST, math.min(size, largest())))
    local width = window_width()
    local height = minimized and BAR or BAR + size
    left = math.max(0, math.min(left or screen_width - width - 20, screen_width - width))
    top = math.max(0, math.min(top, screen_height - height))

    place(TITLE, left, top, width, BAR)
    windower.text.set_location(TEXT, left + 6, top + 3)
    for index, button in ipairs(BUTTONS) do
        windower.text.set_location(TEXT .. button.name, left + width - index * BAR + 7, top + 3)
    end
    place(MAP, left, top + BAR, size, size)
    if square then
        local side = 32 * size / 512
        place(BOX, left + (16 + 32 * square[1]) * size / 512, top + BAR + (16 + 32 * square[2]) * size / 512, side, side)
        windower.prim.set_visibility(BOX, not minimized)
    end
    place(GRIP, left + size - GRIP_SIZE, top + BAR + size - GRIP_SIZE, GRIP_SIZE, GRIP_SIZE)
    for _, name in ipairs({MAP, GRIP}) do windower.prim.set_visibility(name, not minimized) end
    place_dot()
end

local function press(button)
    if button == 'close' then return hide()
    elseif button == 'min' then minimized = not minimized
    elseif restore and not minimized then
        size, left, top, restore = restore[1], restore[2], restore[3], nil
    else
        if not restore then restore = {size, left, top} end
        local screen_width, screen_height = screen()
        minimized, size = false, largest()
        left, top = math.floor((screen_width - size) / 2), math.floor((screen_height - size - BAR) / 2)
    end
    layout()
end

-- A left press at x, y: true if it was on the window.
local function grab(x, y)
    local dx, dy = x - left, y - top
    if dx < 0 or dy < 0 or dx >= window_width() or dy >= (minimized and BAR or BAR + size) then return false end
    if dy < BAR then
        local button = BUTTONS[math.floor((window_width() - dx - 1) / BAR) + 1]
        if button then press(button.name) else drag = {what = 'move', x = dx, y = dy} end
    elseif dx >= size - GRIP_SIZE and dy >= BAR + size - GRIP_SIZE then
        drag = {what = 'size', x = size - dx, y = BAR + size - dy}
    end
    return true
end

local function drag_to(x, y)
    if drag.what == 'move' then
        left, top = x - drag.x, y - drag.y
    else        -- the corner follows the mouse, the top left stays
        local screen_width, screen_height = screen()
        local wanted = math.max(x - left + drag.x, y - top - BAR + drag.y)
        size = math.min(wanted, screen_width - left, screen_height - top - BAR)
    end
    restore = nil
    layout()
end

local function show()
    hide()
    zone = windower.ffxi.get_info().zone
    zones = zones or map_table()
    if not zones then return say('no map table. Is the game folder ' .. windower.ffxi_path .. '?') end
    files = files or file_table()
    local maps = zones[zone]
    if not maps then return say('this zone has no map.') end
    if not maps[floor] then floor = 1 end
    local started = os.clock()
    local data = map_file(zone, maps[floor])
    if not data then return say('no image found for this map.') end
    local image, kind = convert(data)
    local path = ('%s%d-%d.%s'):format(folder, zone, floor, kind)
    local file = io.open(path, 'wb')
    if not file then return say('can\'t write ' .. path) end
    file:write(image)
    file:close()

    windower.prim.create(MAP)
    windower.prim.set_color(MAP, 255, 255, 255, 255)
    windower.prim.set_fit_to_texture(MAP, false)
    windower.prim.set_texture(MAP, path)
    windower.prim.set_visibility(MAP, true)
    if square then rectangle(BOX, 90, 255, 40, 40) end
    rectangle(DOT, 255, 40, 120, 255)
    rectangle(GRIP, 180, 220, 220, 220)
    rectangle(TITLE, 230, 20, 30, 60)
    label(TEXT, ('Quest Companion  %d/%d'):format(floor, #maps))
    for _, button in ipairs(BUTTONS) do label(TEXT .. button.name, button.label) end
    layout()
    shown = true
    say(('map %d of %d, %.0f ms.'):format(floor, #maps, (os.clock() - started) * 1000))
end

windower.register_event('load', function()
    if not windower.dir_exists(folder) then windower.create_dir(folder) end
    floor = 1
    say('//qcm H-7 marks a square, //qcm next shows the zone\'s next map, //qcm off. Drag the title bar or the corner.')
end)

windower.register_event('addon command', function(command, a, b)
    command = (command or ''):lower()
    local column, row = command:match('^([a-o])%-(%d+)$')
    if command == 'off' then return hide()
    elseif column and tonumber(row) >= 1 and tonumber(row) <= 15 then square = {column:byte() - 97, tonumber(row) - 1}
    elseif command == 'next' then floor = floor + 1
    elseif command == 'size' and tonumber(a) then size, restore = tonumber(a), nil
    elseif command == 'pos' and tonumber(a) and tonumber(b) then left, top, restore = tonumber(a), tonumber(b), nil
    elseif command ~= '' then return say('unknown command.')
    end
    minimized = false
    show()
end)

windower.register_event('prerender', function()
    if shown and os.clock() >= next_dot then
        next_dot = os.clock() + 0.1
        place_dot()
    end
end)

-- Mouse: 0 moved, 1 left pressed, 2 left released. Returning true keeps it from the game.
windower.register_event('mouse', function(kind, x, y, _, blocked)
    if kind == 2 and held then
        held, drag = false, nil
        return true
    end
    if blocked or not shown then return end
    if kind == 0 and drag then
        drag_to(x, y)
        return true
    elseif kind == 1 then
        held = grab(x, y)
        return held
    end
end)

windower.register_event('zone change', function()
    floor, square = 1, nil
    hide()
end)

windower.register_event('logout', hide)
windower.register_event('unload', hide)

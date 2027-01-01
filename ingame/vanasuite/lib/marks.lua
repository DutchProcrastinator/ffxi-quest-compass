-- What you put on a map yourself: a click on a square takes it through three colours and off again, a double click
-- puts your marker there, with a route to it (mark_square and place_marker in questcompass/controller.py).
local ui = require('lib/ui')
local map = require('lib/map')
local zoom = require('lib/zoom')
local floors = require('lib/floors')
local route = require('lib/route')

local marks = {}
local COLOURS = {{255, 200, 20}, {47, 201, 78}, {47, 140, 255}}
local SOON = 0.35       -- seconds in which a second click makes it a double click
local NEAR = 18         -- how close to your marker a double click is on it, in pixels of the drawn map
local app, icons
local waiting           -- a click that may turn out to be the first of two

function marks.init(shared, icon_folder)
    app, icons = shared, icon_folder
end

-- A click on a square: the next colour, and after the last one none.
function marks.cycle(zone, floor, x, y)
    local column, row = math.floor((x - 16) / 32), math.floor((y - 16) / 32)
    if not app.memory or column < 0 or column > 14 or row < 0 or row > 14 then return end
    local squares = app.memory.squares or {}
    app.memory.squares = squares
    local key, name = zone .. '-' .. floor, string.char(65 + column) .. '-' .. (row + 1)
    local marked = squares[key] or {}
    local colour = ((marked[name] or 0) + 1) % (#COLOURS + 1)
    marked[name] = colour > 0 and colour or nil
    squares[key] = next(marked) and marked or nil
    app.keep()
    app.marked()
end

-- A double click at x, y of a map (of its 512): the marker goes there, with a route to it. On the marker itself it is
-- removed, or when the route goes elsewhere it leads there again.
function marks.place(zone, floor, x, y, near)
    local memory = app.memory
    local entry = memory and (map.zone(zone) or {})[floor]
    if not entry then return end
    local marker = memory.marker
    local to = {zone = zone, spot = 'marker'}
    if marker and marker.zone == zone and marker.map == floor and (marker.at[1] - x) ^ 2 + (marker.at[2] - y) ^ 2 <= near ^ 2 then
        local going = app.view.destination
        if going and going.spot == 'marker' and going.zone == zone then memory.marker, to = nil, nil end
    else
        local east, north = (x + entry[3]) / entry[2], -(y + entry[4]) / entry[2]
        local height
        if #map.zone(zone) > 1 then     -- the height tells floors apart
            local me = windower.ffxi.get_mob_by_target('me')
            height = floors.height(zone, east, north, floor)
                or me and zone == app.zone and floors.mine(zone, me.x, me.y, me.z) == floor and me.z or 0
        end
        local column, row = math.floor((x - 16) / 32), math.floor((y - 16) / 32)
        local square = column >= 0 and column <= 14 and row >= 0 and row <= 14 and ', ' .. string.char(65 + column) .. '-' .. (row + 1)
        memory.marker = {zone = zone, map = floor, at = {x, y}, world = {east, north, height}, label = 'your marker' .. (square or '')}
    end
    route.marker = memory.marker
    app.keep()
    app.route_to_marker(to, floor)
end

-- A click on a drawn map of size pixels, at px, py of it, that shows the part view of the map.
function marks.click(zone, floor, view, px, py, size, now)
    local scale = view.times * size / 512
    local click = {zone = zone, floor = floor, x = px / scale + view.x, y = py / scale + view.y, near = NEAR / scale, at = now}
    local first = waiting
    waiting = nil
    if first then
        if first.zone == zone and first.floor == floor and now - first.at < SOON
                and (first.x - click.x) ^ 2 + (first.y - click.y) ^ 2 <= click.near ^ 2 then
            return marks.place(zone, floor, click.x, click.y, click.near)
        end
        marks.cycle(first.zone, first.floor, first.x, first.y)
    end
    waiting = click
end

-- Each frame: a click no second one followed marks its square.
function marks.work(now)
    local click = waiting
    if click and now - click.at >= SOON then
        waiting = nil
        marks.cycle(click.zone, click.floor, click.x, click.y)
    end
end

function marks.forget() waiting = nil end

-- Your squares on a map drawn at left, top. shift: map.shift of its picture.
function marks.squares(view, zone, floor, shift, left, top, size)
    local marked = app.memory and app.memory.squares and app.memory.squares[zone .. '-' .. floor]
    for name, colour in pairs(marked or {}) do
        local column, row = name:byte() - 65, tonumber(name:sub(3)) - 1
        local x, y, wide, high = zoom.square(view, 16.5 + shift[1] + 32 * column, 16.5 + shift[2] + 32 * row, 32, size)
        if x then ui.rect(left + x, top + y, wide, high, COLOURS[colour], 95) end
    end
end

-- Your marker, if it is on this map.
function marks.pin(view, zone, floor, left, top, size)
    local marker = app.memory and app.memory.marker
    if not marker or marker.zone ~= zone or marker.map ~= floor then return end
    local x, y, seen = zoom.point(view, marker.at[1], marker.at[2], size)
    if seen then ui.image(left + x - 11, top + y - 21, 22, 22, icons .. 'marker.png') end
end

return marks

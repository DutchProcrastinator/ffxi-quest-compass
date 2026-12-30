-- The mouse wheel over a map: it shows a half or a quarter of the map, around the point under the mouse.
-- Places on a map are in its own 512 pixels; x, y here is the top left of the part that is shown.
local map = require('lib/map')

local zoom = {}
local MOST = 4

function zoom.new() return {times = 1, x = 0, y = 0} end

-- Before drawing: another map is shown whole.
function zoom.on(view, key)
    if view.key ~= key then view.key, view.times, view.x, view.y = key, 1, 0, 0 end
end

-- A notch in (closer) or out, at across, down: where the mouse is on the drawn map, from 0 to 1.
-- True when what is shown changes. The part moves in eighths of itself, so only so many pictures are made.
function zoom.turn(view, closer, across, down)
    local times = math.max(1, math.min(MOST, closer and view.times * 2 or view.times / 2))
    if times == view.times then return false end
    local old, new = 512 / view.times, 512 / times
    local function from(corner, part)
        local at = corner + part * old - part * new
        return math.max(0, math.min(512 - new, math.floor(at / (new / 8) + 0.5) * (new / 8)))
    end
    view.x, view.y, view.times = from(view.x, across), from(view.y, down), times
    return true
end

-- Where a place on the map is on the drawn one of size pixels, and whether that is in view.
function zoom.point(view, x, y, size)
    local scale = view.times * size / 512
    x, y = (x - view.x) * scale, (y - view.y) * scale
    return x, y, x >= 0 and y >= 0 and x <= size and y <= size
end

-- A square of the map, cut off at the edges of the view: x, y, width, height on the drawn map, or nil.
function zoom.square(view, x, y, side, size)
    local left, top = zoom.point(view, x, y, size)
    local right, bottom = zoom.point(view, x + side, y + side, size)
    left, top, right, bottom = math.max(0, left), math.max(0, top), math.min(size, right), math.min(size, bottom)
    if right > left and bottom > top then return left, top, right - left, bottom - top end
end

-- The picture of the part in view, or the whole map's when it can't be cut.
function zoom.image(view, path)
    if view.times == 1 then return path end
    return map.crop(path, view.x, view.y, view.times) or path
end

return zoom

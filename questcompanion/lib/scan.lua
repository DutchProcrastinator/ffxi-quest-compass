-- Gathering points the game has loaded around you (about 50 yalms), for a step that asks for one. A point seen is
-- kept while you are away, and forgotten once you are close again and it is no longer there.

local scan = {}

local CLOSE = 30        -- within this many yalms a point that is there is surely loaded
local seen = {}         -- id -> {x, y, live}
local of, shown         -- what is scanned for, and where; what the marks were last

function scan.forget() seen, of, shown = {}, nil, nil end

-- name: what the points are called. True when the marks changed.
function scan.look(zone, name)
    local key = zone .. ' ' .. name
    if key ~= of then
        scan.forget()
        of = key
    end
    local there = {}
    for _, mob in pairs(windower.ffxi.get_mob_array()) do
        if mob.name == name and mob.valid_target and (mob.x ~= 0 or mob.y ~= 0) then there[mob.id] = mob end
    end
    for id, mob in pairs(there) do seen[id] = {x = mob.x, y = mob.y, live = true} end
    local me = windower.ffxi.get_mob_by_target('me')
    for id, point in pairs(seen) do
        if not there[id] then
            point.live = false
            if me and (point.x - me.x) ^ 2 + (point.y - me.y) ^ 2 < CLOSE ^ 2 then seen[id] = nil end
        end
    end
    local parts = {}
    for id, point in pairs(seen) do
        parts[#parts + 1] = ('%d %d %d %s'):format(id, point.x, point.y, tostring(point.live))
    end
    table.sort(parts)
    local now = table.concat(parts, ',')
    local changed = now ~= (shown or '')
    shown = now
    return changed
end

-- The points to mark: {x, y, live}.
function scan.points() return seen end

return scan

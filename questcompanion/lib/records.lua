-- Records of Eminence: what the game sends of them. Their names and rewards are in Windower's own resources.
-- Read-only: it only looks at what the game sends. The game sends both packets when you change zones, and the
-- first one again as your counts go up.
local records = {}
local ACTIVE, DONE = 0x111, 0x112
records.incoming = {ACTIVE, DONE}

-- Of the 64 slots of the active ones, those the game lists: your own 30, one special and the limited-time one.
local OWN, SPECIAL, TIMED = 30, 42, 63
local QUARTER = 1024        -- records in each of the four packets that say which are done

local seen = {done = {}}    -- what the game sent since you logged in

local function hex(data)
    return (data:gsub('.', function(c) return ('%02x'):format(c:byte()) end))
end

local function byte(text, at)       -- at from 0, of a string of hex
    return tonumber(text:sub(at * 2 + 1, at * 2 + 2), 16)
end

-- A packet from the game. Returns whether it told something.
function records.read(id, data)
    if id == ACTIVE and #data >= 260 then
        seen.active = hex(data:sub(5, 260))
    elseif id == DONE and #data >= 136 and data:byte(133) < 4 then
        seen.done[data:byte(133)] = hex(data:sub(5, 132))
    else
        return false
    end
    return true
end

-- Puts what was sent into what is kept of the character. Returns whether that changed.
function records.keep(memory)
    local kept, changed = memory.records or {done = {}}, false
    if seen.active and kept.active ~= seen.active then kept.active, changed = seen.active, true end
    for quarter, flags in pairs(seen.done) do
        if kept.done[quarter] ~= flags then kept.done[quarter], changed = flags, true end
    end
    if changed then memory.records = kept end
    return changed
end

function records.forget()
    seen = {done = {}}
end

-- The records you have set, the limited-time one first: {id, count, timed}. Nil while the game has not sent them.
function records.active(memory)
    local data = memory.records and memory.records.active
    if not data then return nil end
    local found = {}
    local function slot(index, timed)
        local at = index * 4
        local value = byte(data, at) + byte(data, at + 1) * 256 + byte(data, at + 2) * 65536 + byte(data, at + 3) * 16777216
        if value % 4096 > 0 then found[#found + 1] = {id = value % 4096, count = math.floor(value / 4096), timed = timed} end
    end
    slot(TIMED, true)
    slot(SPECIAL)
    for index = 0, OWN - 1 do slot(index) end
    return found
end

-- Whether a record was ever completed, nil while the game has not sent that part.
function records.done(memory, id)
    local flags = memory.records and memory.records.done[math.floor(id / QUARTER)]
    if not flags then return nil end
    local at = id % QUARTER
    local value = byte(flags, math.floor(at / 8))
    return math.floor(value / 2 ^ (at % 8)) % 2 == 1
end

return records

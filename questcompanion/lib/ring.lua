-- The warning for a ring's bonus that ran out (watch_bonus in quest-compass's questcompass/controller.py), and
-- the one for a Warp Ring still on after you arrived somewhere (the add-on's own).
local ring = {}

-- The game's status effects for the rings' bonuses: Dedication and Commitment.
local BONUSES = {[249] = 'experience point', [579] = 'capacity point'}
local ORDER = {249, 579}
local GONE_AFTER = 10       -- seconds: after a zone change the game may send the effects late
local gone = {}             -- bonus -> since when it is missing

function ring.forget() gone = {} end

-- Takes over the status effects in buffs. Keeps what you had and lost in memory; returns whether that changed.
function ring.watch(memory, buffs, now)
    local had, lost, have = memory.bonus or {}, memory.lost or {}, {}
    for _, id in ipairs(buffs) do
        if BONUSES[id] then have[id] = true end
    end
    local changed = false
    for _, id in ipairs(ORDER) do
        if have[id] then
            gone[id] = nil
            if not had[id] or lost[id] then had[id], lost[id], changed = true, nil, true end
        elseif had[id] then
            gone[id] = gone[id] or now
            if now - gone[id] >= GONE_AFTER then had[id], lost[id], gone[id], changed = nil, true, nil, true end
        end
    end
    memory.bonus, memory.lost = had, lost
    return changed
end

function ring.warning(memory)
    local names = {}
    for _, id in ipairs(ORDER) do
        if memory.lost and memory.lost[id] then names[#names + 1] = BONUSES[id] end
    end
    if not names[1] then return nil end
    return ('Your %s %s run out. Use your ring again if you want it.'):format(table.concat(names, ' and '),
                                                                              names[2] and 'bonuses have' or 'bonus has')
end

local WARP_RING = 28540
local SETTLE = 5            -- seconds after arriving, for the game to send what you wear
local arrived, still        -- since when the check is due; the warning is showing

function ring.arrived(now) arrived, still = now, nil end
function ring.dismiss() still = nil end
function ring.leave() arrived, still = nil, nil end

local function worn()
    local items = windower.ffxi.get_items()
    local equipment = items and items.equipment
    if not equipment then return false end
    for _, slot in ipairs({'left_ring', 'right_ring'}) do
        local index = equipment[slot]
        if index and index > 0 then
            local item = windower.ffxi.get_items(equipment[slot .. '_bag'], index)
            if item and item.id == WARP_RING then return true end
        end
    end
    return false
end

-- Looks once after you arrived, and while the warning shows. Returns whether it changed, and what to say.
function ring.watch_warp(now)
    if arrived then
        if now - arrived < SETTLE then return false end
        arrived = nil
        if worn() then
            still = true
            return true, ring.warp_warning()
        end
    elseif still and not worn() then
        still = nil
        return true
    end
    return false
end

function ring.warp_warning()
    return still and 'Your Warp Ring is still equipped.' or nil
end

return ring

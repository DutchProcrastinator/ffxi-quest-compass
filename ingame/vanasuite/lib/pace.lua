-- How fast you get through cutscenes: each is timed from its start to your last answer, its scripted pauses are
-- taken off, and the median words a minute of the rest, over the last 50, says how fast you read. You can also set your
-- speed yourself, or count what is outside the limits below. As questcompass/pace.py in Quest Compass.
local cutscenes = require('lib/cutscenes')
local store = require('lib/store')

local pace = {}

local KEPT, LEAST = 50, 5       -- cutscenes counted, and how many are needed before they say anything
local SHORT = 50                -- words: an event with less is a menu or a few lines, not a cutscene
-- Words a minute nobody reads: the scene was skipped, or it was a menu whose many lines are mostly never shown.
local MOST = 400
local SLOWEST = 50              -- words a minute: below this you were away from the game, not reading
local OWN = {10, 2000}          -- words a minute you can set yourself
local EVENT = 4                 -- the player's status in a cutscene or menu

local path, samples             -- {words, seconds without pauses, true} of the latest cutscenes, oldest first
local on = false
local manual, slow, fast        -- your own speed, and whether what is outside the limits counts too
local status, start             -- as last seen, and when this cutscene began
local pending = {}              -- timed, its words not counted yet

local function readable(sample)
    if sample[2] <= 0 then return false end
    local words_a_minute = sample[1] / sample[2] * 60
    return (slow or words_a_minute >= SLOWEST) and (fast or words_a_minute <= MOST)
end

-- The words a minute of the saved cutscenes that count.
local function counted()
    local speeds = {}
    for _, sample in ipairs(samples) do
        if readable(sample) then speeds[#speeds + 1] = sample[1] / sample[2] * 60 end
    end
    return speeds
end

local function speed()
    local speeds = counted()
    if #speeds < LEAST then return nil end
    table.sort(speeds)
    local middle = (#speeds + 1) / 2
    return (speeds[math.floor(middle)] + speeds[math.ceil(middle)]) / 2
end

local function apply() cutscenes.speed = manual or on and speed() or nil end

-- A speed you typed, nil when it isn't one.
function pace.own(value)
    value = tonumber(value)
    return value and value >= OWN[1] and value <= OWN[2] and math.floor(value) or nil
end

-- own: your speed, or nil to measure it. slower, faster: also count what is outside the limits.
function pace.options(own, slower, faster)
    manual, slow, fast = pace.own(own), slower == true, faster == true
    if samples then apply() end
end

-- One file for every character: it is you who reads.
function pace.init(file)
    path, samples = file, {}
    for _, sample in ipairs(store.load(file)) do
        -- Earlier versions counted the pauses as reading (no third value).
        if sample[3] and sample[2] > 0 then samples[#samples + 1] = sample end
    end
end

function pace.set(value)
    if not value then start = nil end
    on = value
    apply()
end

-- Words a minute (nil until enough are timed), how many are timed, and how many are needed.
function pace.measured() return speed(), #counted(), LEAST end

-- Throws away what was timed, also what still waits for its words.
function pace.reset()
    samples, pending = {}, {}
    store.save(path, samples)
    apply()
end

-- The player's status, several times a second. nil while zoning.
function pace.watch(now_status, now)
    if not now_status or now_status == status then return end
    status = now_status
    start = on and status == EVENT and now or nil
end

-- Your answer that ends an event. Another may follow without you getting up, so the next is timed from here.
function pace.answered(key, now)
    if not start then return end
    pending[#pending + 1] = {key = key, seconds = now - start}
    start = status == EVENT and now or nil
end

-- Once a frame, before cutscenes.work: true when a cutscene was added.
function pace.work()
    local next_one = pending[1]
    if not next_one then return end
    local words, pause = cutscenes.count(next_one.key)
    if words == nil then return end         -- still being counted
    table.remove(pending, 1)
    if not words or words < SHORT then return end
    local sample = {words, next_one.seconds - pause, true}
    if not readable(sample) then return end
    samples[#samples + 1] = sample
    while #samples > KEPT do table.remove(samples, 1) end
    store.save(path, samples)
    apply()
    return true
end

-- Zoning or logging out: the cutscene under way is not timed. What is timed already stays until its words are
-- counted: the reading speed is yours, one for every character.
function pace.forget()
    status, start = nil, nil
end

return pace

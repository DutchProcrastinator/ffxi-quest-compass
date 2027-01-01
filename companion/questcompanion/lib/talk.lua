-- What to answer or hand over, on screen while you talk to someone the step names (a step's `talk`).
local ui = require('lib/ui')
local story = require('lib/story')

local talk = {}
local surface = ui.surface('questcompanion_talk_')
local WIDTH, TOP = 380, 60
local shown               -- the name of the one the overlay is for, while it is up

local function clear()
    if not shown then return end
    shown = nil
    local was = ui.use(surface)
    ui.clear()
    ui.use(was)
end

local function draw(name, entry)
    local lines = {}
    for _, say in ipairs(entry.say) do
        for _, line in ipairs(ui.wrap(say, WIDTH - 20, 11)) do lines[#lines + 1] = line end
    end
    local was = ui.use(surface)
    ui.x = math.floor((windower.get_windower_settings().ui_x_res / ui.scale - WIDTH) / 2)
    ui.y = TOP
    ui.begin()
    ui.rect(0, 0, WIDTH, 36 + 20 * #lines, 'bg', 235)
    ui.text(10, 7, name .. ', ' .. entry.gives, 'claim', 11, true)
    for index, line in ipairs(lines) do ui.text(10, 10 + 20 * index, line, 'ink', 11) end
    ui.finish()
    ui.use(was)
    shown = name
end

-- status 4 is a conversation or cutscene. step: a function giving the step you are on, asked only then.
function talk.watch(status, zone, step)
    if status ~= 4 then return clear() end
    local target = windower.ffxi.get_mob_by_target('t')
    if not target or target.name == shown then return end
    clear()             -- someone else: what is up isn't for them
    local now = step()
    if not now or not now.talk or now.zone ~= zone then return end
    for _, entry in ipairs(now.talk) do
        local spot = (story.places()[zone] or {})[entry.spot]
        if entry.say and spot and spot.label:match('^[^,]*') == target.name then return draw(target.name, entry) end
    end
end

talk.clear = clear
return talk

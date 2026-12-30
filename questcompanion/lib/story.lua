-- The quests and missions from db/, and how far the player is in them.
-- So far progress is what the player ticks: the game's quest logs are not read yet.
local story = {}
local CHUNK = 50        -- as in tools/build_data.py

local loaded = {}
local function load(path)
    if loaded[path] == nil then
        local chunk = loadfile(windower.addon_path .. path)
        loaded[path] = chunk and chunk() or false
    end
    return loaded[path] or nil
end

function story.list()
    local list = load('db/quests.lua') or {}
    if not story.by_id then
        story.by_id = {}
        for index, quest in ipairs(list) do
            quest.index = index
            story.by_id[quest.id] = quest
        end
    end
    return list
end

local function chunked(folder, name, quest)
    local file = load(('%s/%s%d.lua'):format(folder, name, math.floor((quest.index - 1) / CHUNK) + 1))
    return file and file[(quest.index - 1) % CHUNK + 1]
end

function story.details(quest) return chunked('db', 'steps', quest) end
-- BG Wiki's words, nil when there are none: they are in a folder of their own, which may be left out.
function story.words(quest) return chunked('bg-wiki', 'words', quest) end
function story.places() return load('db/places.lua') or {} end
function story.ports() return load('db/ports.lua') or {expansions = {}, groups = {}, homes = {}} end
function story.currencies() return load('db/currencies.lua') end

-- Whether a quest is one of the player's: not another nation's mission or line.
function story.mine(quest, memory)
    if quest.nation and quest.nation ~= (memory.nation or 'bastok') then return false end
    return not quest.campaign or quest.campaign == (memory.campaign or 'bastok')
end

function story.steps_done(quest, memory)
    return math.min(memory.ticks and memory.ticks[quest.id] or 0, quest.steps)
end

function story.done(quest, memory)
    return story.steps_done(quest, memory) >= quest.steps
end

-- The quest to show: the player's choice, else the first still to do, in the chosen expansion or in the whole story.
function story.current(memory)
    local list = story.list()
    if memory.quest and story.by_id[memory.quest] then return story.by_id[memory.quest] end
    local last
    for _, quest in ipairs(list) do
        if (not memory.expansion or quest.exp == memory.expansion) and story.mine(quest, memory) then
            if not story.done(quest, memory) then return quest end
            last = quest
        end
    end
    return last or list[1]
end

return story

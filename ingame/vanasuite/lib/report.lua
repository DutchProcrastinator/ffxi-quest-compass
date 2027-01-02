-- The "Data gathering" list, as vana-suite's vanasuite/report.py: the quests you have completed, to hand in as a
-- GitHub issue. It holds no character name or id.
local story = require('lib/story')

local report = {
    project = 'https://github.com/DutchProcrastinator/vana-suite',
    file = 'completed-quests.txt',
    longest = 2000,     -- characters: what Windows passes on to a browser; a longer list goes along as the file
}
report.bug = report.project .. '/issues/new'

local function encode(text)
    return (text:gsub('[^%w%-_%.~]', function(c) return ('%%%02X'):format(c:byte()) end))
end

local function issue(body)
    return report.bug .. '?title=' .. encode('Completed quests') .. '&body=' .. encode(body)
end

-- The list and how many are on it.
function report.listing(progress, version)
    local rows = {}
    for _, quest in ipairs(story.list()) do
        if story.completed(quest, progress) then rows[#rows + 1] = ('%s | %s | %s'):format(quest.id, quest.name, quest.sum) end
    end
    local head = ('Made by the add-on, version %s. Completed: %d.\n\nid | name | checksum\n'):format(version, #rows)
    return head .. table.concat(rows, '\n') .. '\n', #rows
end

-- The new issue's address, and whether the list is in it.
function report.address(text)
    local link = issue(text)
    if #link <= report.longest then return link, true end
    return issue('The list is too long to fill in here. Drag the file ' .. report.file .. ' into this box, then submit.'), false
end

return report

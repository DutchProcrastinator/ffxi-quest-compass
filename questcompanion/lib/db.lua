-- The add-on's data: SQLite databases with one Lua table per row, made by tools/database.py. Nothing is written.
-- A file is opened for one row and closed again, so none stays locked while the add-on is updated.
local sqlite3 = require('sqlite3')

local db = {}

local function read(file, name)
    local path = windower.addon_path .. file
    -- Opening a database that is not there would make an empty one.
    local there = io.open(path, 'rb')
    if not there then return nil end
    there:close()
    local handle = sqlite3.open(path)
    if not handle then return nil end
    local body
    for row in handle:rows(("SELECT body FROM data WHERE name = '%s'"):format(name)) do body = row[1] end
    handle:close()
    local chunk = body and loadstring(body, '=' .. name)
    return chunk and chunk()
end

-- The table in a row of guide.db, or nil.
function db.read(name) return read('guide.db', name) end
-- The same of bg-wiki/words.db, BG Wiki's text, which may be left out.
function db.wiki(name) return read('bg-wiki/words.db', name) end

return db

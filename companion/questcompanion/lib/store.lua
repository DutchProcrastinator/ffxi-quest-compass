-- What the add-on remembers per character, as a Lua table in its own data folder.
local store = {}

local function write(value)
    local kind = type(value)
    if kind == 'number' or kind == 'boolean' then return tostring(value) end
    if kind == 'string' then return ('%q'):format(value) end
    local parts = {}
    for key, item in pairs(value) do parts[#parts + 1] = ('[%s]=%s'):format(write(key), write(item)) end
    table.sort(parts)
    return '{' .. table.concat(parts, ',') .. '}'
end

local function read(path)
    local chunk = loadfile(path)
    local ok, value = pcall(chunk or error)
    return ok and type(value) == 'table' and value or nil
end

-- A crash between the two steps of a save leaves only the new file.
function store.load(path)
    return read(path) or read(path .. '.new') or {}
end

-- Written beside the old file first, so a crash never leaves half a file in its place.
function store.save(path, value)
    local new = path .. '.new'
    local file = io.open(new, 'w')
    if not file then return false end
    local written = file:write('return ' .. write(value) .. '\n')
    local closed = file:close()
    if not (written and closed) then return false end
    -- Windows does not rename onto a file that is there.
    os.remove(path)
    return os.rename(new, path) and true or false
end

return store

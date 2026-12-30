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

function store.load(path)
    local chunk = loadfile(path)
    local ok, value = pcall(chunk or error)
    return ok and type(value) == 'table' and value or {}
end

function store.save(path, value)
    local file = io.open(path, 'w')
    if not file then return false end
    file:write('return ' .. write(value) .. '\n')
    file:close()
    return true
end

return store

-- Stands in for the SQLite library Windower has built in, over the system's libsqlite3: only what the add-on and its
-- test use.
local ffi = require('ffi')
ffi.cdef[[
int sqlite3_open(const char *name, void **db);
int sqlite3_close(void *db);
int sqlite3_prepare_v2(void *db, const char *sql, int bytes, void **statement, const char **tail);
int sqlite3_step(void *statement);
int sqlite3_finalize(void *statement);
int sqlite3_column_count(void *statement);
const char *sqlite3_column_text(void *statement, int column);
int sqlite3_column_bytes(void *statement, int column);
int sqlite3_exec(void *db, const char *sql, void *callback, void *first, char **message);
]]
local loaded, lib = pcall(ffi.load, 'sqlite3')
if not loaded then lib = ffi.load('libsqlite3.so.0') end

local Database = {}
Database.__index = Database

function Database:exec(sql) return lib.sqlite3_exec(self.handle, sql, nil, nil, nil) end

function Database:close() return lib.sqlite3_close(self.handle) end

function Database:rows(sql)
    local out = ffi.new('void *[1]')
    assert(lib.sqlite3_prepare_v2(self.handle, sql, -1, out, nil) == 0, sql)
    local statement = out[0]
    return function()
        if lib.sqlite3_step(statement) ~= 100 then      -- SQLITE_ROW
            lib.sqlite3_finalize(statement)
            return nil
        end
        local row = {}
        for i = 0, lib.sqlite3_column_count(statement) - 1 do
            row[i + 1] = ffi.string(lib.sqlite3_column_text(statement, i), lib.sqlite3_column_bytes(statement, i))
        end
        return row
    end
end

return {open = function(path)
    local out = ffi.new('void *[1]')
    if lib.sqlite3_open(path, out) ~= 0 then return nil end
    return setmetatable({handle = out[0]}, Database)
end}

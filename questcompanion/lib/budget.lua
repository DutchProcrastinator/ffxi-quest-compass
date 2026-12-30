-- Slow work runs as a coroutine that gives up the frame now and then: budget.pause() is where it may.
-- Anywhere else it does nothing, so the same code also runs straight through: Windower may run its events
-- as coroutines of their own, and those must not be broken off.
local budget = {slice = 0.004, since = 0, job = nil}

function budget.pause()
    if budget.job and coroutine.running() == budget.job and os.clock() - budget.since > budget.slice then coroutine.yield() end
end

return budget

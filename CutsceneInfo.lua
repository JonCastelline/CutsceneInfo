_addon.name     = 'CutsceneInfo'
_addon.author   = 'Frodobald'
_addon.version  = '1.0.0'
_addon.commands = {'cutsceneinfo', 'csinfo', 'csi'}

local config  = require('config')
local packets = require('packets')
local res     = require('resources')
local texts   = require('texts')

local events  = require('data/events')

local defaults = {
    pos = {
        x = 24,
        y = 24,
    },
    text = {
        font = 'Segoe UI',
        size = 12,
        alpha = 255,
        red = 255,
        green = 255,
        blue = 255,
        stroke = {
            width = 1,
            alpha = 200,
            red = 0,
            green = 0,
            blue = 0,
        },
    },
    bg = {
        visible = true,
        alpha = 180,
        red = 15,
        green = 18,
        blue = 24,
    },
    padding = 8,
    flags = {
        bold = true,
        draggable = true,
    },
    show_unknown = false,
}

local settings = config.load(defaults)
local box = texts.new('${label}', settings)

local function format_entries(entries)
    if #entries == 1 then
        local e = entries[1]
        return string.format('%s — %s\n%s', e.type, e.line, e.title)
    end

    local lines = {}
    local limit = math.min(#entries, 3)
    for i = 1, limit do
        local e = entries[i]
        lines[i] = string.format('%s — %s: %s', e.type, e.line, e.title)
    end
    if #entries > limit then
        lines[#lines + 1] = string.format('(+%d more)', #entries - limit)
    end
    return table.concat(lines, '\n')
end

local function show_event(zone_id, menu_id)
    if not zone_id or not menu_id then
        return
    end

    local zone_events = events[zone_id]
    local entries = zone_events and zone_events[menu_id]

    if entries and #entries > 0 then
        box.label = format_entries(entries)
        box:show()
        return
    end

    if settings.show_unknown then
        local z = res.zones[zone_id]
        local zone_name = z and z.en or 'Unknown Zone'
        box.label = string.format('Unknown Event\n%s (%d) | Menu %d', zone_name, zone_id, menu_id)
        box:show()
    else
        box:hide()
    end
end

windower.register_event('incoming chunk', function(id, original)
    if id == 0x032 or id == 0x033 or id == 0x034 then
        local p = packets.parse('incoming', original)
        if p then
            show_event(p['Zone'], p['Menu ID'])
        end
    elseif id == 0x00A then
        local p = packets.parse('incoming', original)
        if p and p['Menu ID'] and p['Menu ID'] > 0 then
            local zone_id = (p['Menu Zone'] and p['Menu Zone'] > 0) and p['Menu Zone'] or p['Zone']
            show_event(zone_id, p['Menu ID'])
        end
    end
end)

windower.register_event('status change', function(new_status, old_status)
    if old_status == 4 and new_status ~= 4 then
        box:hide()
    end
end)

windower.register_event('logout', function()
    box:hide()
end)

windower.register_event('unload', function()
    box:hide()
    box:destroy()
end)

windower.register_event('addon command', function(cmd, ...)
    cmd = cmd and cmd:lower() or 'help'
    local args = {...}

    if cmd == 'test' then
        show_event(248, 176)
        windower.add_to_chat(207, '[CutsceneInfo] Showing test overlay (drag to reposition, //csi hide to clear).')
    elseif cmd == 'hide' then
        box:hide()
    elseif cmd == 'unknown' then
        settings.show_unknown = not settings.show_unknown
        config.save(settings)
        windower.add_to_chat(207, '[CutsceneInfo] show_unknown = ' .. tostring(settings.show_unknown))
    elseif cmd == 'pos' and tonumber(args[1]) and tonumber(args[2]) then
        local x, y = tonumber(args[1]), tonumber(args[2])
        box:pos(x, y)
        settings.pos.x = x
        settings.pos.y = y
        config.save(settings)
        windower.add_to_chat(207, string.format('[CutsceneInfo] Position set to (%d, %d).', x, y))
    else
        windower.add_to_chat(207, '[CutsceneInfo] Commands: //csi test | hide | unknown | pos <x> <y>')
    end
end)

-- DCS Instant Cam: loads the camera into DCS (flat screen and VR)
-- and writes the mission date and nearby town names for photo captions.
local INSTDIR = [[%INSTDIR%]]

local ok, err = pcall(function()
    package.cpath = package.cpath .. ";" .. INSTDIR .. "\\?.dll"
    require("instantcam")
end)
if not ok and log and log.write then log.write("InstantCam", log.ERROR, tostring(err)) end

local lfs = require("lfs")

local function dataDir()
    return lfs.writedir() .. "..\\InstantCam\\"
end

local function writeMissionInfo()
    local m = DCS.getCurrentMission and DCS.getCurrentMission()
    if not m or not m.mission then return end
    local theatre = tostring(m.mission.theatre or "")
    local d = m.mission.date or {}
    local dir = dataDir()
    local f = io.open(dir .. "mission.txt", "w")
    if f then
        f:write(string.format("%s|%d|%d|%d|%d\n", theatre, d.Year or 0, d.Month or 0, d.Day or 0,
            m.mission.start_time or 0))
        f:close()
    end
    -- airfields of the current map (DCS metres), for "Near <airfield>" captions
    local okT, Terrain = pcall(require, "terrain")
    if okT and type(Terrain) == "table" and Terrain.GetTerrainConfig then
        local okA, ads = pcall(Terrain.GetTerrainConfig, "Airdromes")
        if okA and type(ads) == "table" then
            local out = io.open(dir .. "airfields.txt", "w")
            if out then
                for id, a in pairs(ads) do
                    if type(a) == "table" and type(a.reference_point) == "table" and a.abandoned ~= true then
                        local name = a.display_name
                        if type(name) ~= "string" and type(a.names) == "table" then name = a.names.en or a.names["en"] end
                        if type(name) ~= "string" then name = a.name end
                        if type(name) ~= "string" then name = a.code or a.id or tostring(id) end
                        name = string.gsub(tostring(name), "|", "/")
                        out:write(string.format("%s|%.1f|%.1f\n", name, a.reference_point.x or 0, a.reference_point.y or 0))
                    end
                end
                out:close()
            end
        end
    end
    -- towns of the current map (older maps with readable towns.lua)
    local folder = theatre
    if folder == "SinaiMap" then folder = "Sinai" end
    local root = lfs.currentdir()
    if string.sub(root, -1) ~= "\\" and string.sub(root, -1) ~= "/" then root = root .. "\\" end
    for _, sub in ipairs({ "\\Map\\towns.lua", "\\map\\towns.lua" }) do
        local chunk = loadfile(root .. "Mods\\terrains\\" .. folder .. sub)
        if chunk then
            local env = { _ = function(s) return s end }
            setfenv(chunk, env)
            if pcall(chunk) and type(env.towns) == "table" then
                local out = io.open(dir .. "towns.txt", "w")
                if out then
                    for k, v in pairs(env.towns) do
                        if type(v) == "table" and v.latitude and v.longitude then
                            local name = string.gsub(tostring(v.display_name or k), "|", "/")
                            out:write(string.format("%s|%.5f|%.5f\n", name, v.latitude, v.longitude))
                        end
                    end
                    out:close()
                end
                return
            end
        end
    end
    os.remove(dir .. "towns.txt")
end

-- Caption data straight from the game GUI: mission clock, aircraft and pilot.
-- This keeps captions working when Export.lua is missing or a server blocks player export.
local IC_PORT = 47811
local ic = { udp = nil, next = 0, start = 0 }

local function icSocket()
    if ic.udp then return ic.udp end
    package.path = package.path .. ";.\\LuaSocket\\?.lua"
    package.cpath = package.cpath .. ";.\\LuaSocket\\?.dll"
    local okS, socket = pcall(require, "socket")
    if okS and socket then
        ic.udp = socket.udp()
        if ic.udp then ic.udp:settimeout(0) end
    end
    return ic.udp
end

local function icMissionStart()
    local m = DCS.getCurrentMission and DCS.getCurrentMission()
    ic.start = (m and m.mission and m.mission.start_time) or 0
end

local function icSend()
    local now = DCS.getRealTime and DCS.getRealTime() or 0
    if now < ic.next then return end
    ic.next = now + 1.0
    local udp = icSocket()
    if not udp then return end
    local unitType = (DCS.getPlayerUnitType and DCS.getPlayerUnitType()) or ""
    if unitType == "" then return end  -- not in a cockpit
    local pilot = ""
    if net and net.get_my_player_id and net.get_player_info then
        local okP, name = pcall(net.get_player_info, net.get_my_player_id(), "name")
        if okP and name then pilot = name end
    end
    local mtime = ic.start + ((DCS.getModelTime and DCS.getModelTime()) or 0)
    local pos = "0|0|0|0|0|0|0|0"
    if Export and Export.LoGetSelfData then
        local okD, me = pcall(Export.LoGetSelfData)
        if okD and type(me) == "table" and me.LatLongAlt and me.Position then
            local ias = 0
            if Export.LoGetIndicatedAirSpeed then
                local okI, v = pcall(Export.LoGetIndicatedAirSpeed)
                if okI and v then ias = v end
            end
            pos = string.format("1|%.6f|%.6f|%.1f|%.1f|%.1f|%.1f|%.1f", me.LatLongAlt.Lat or 0, me.LatLongAlt.Long or 0,
                me.LatLongAlt.Alt or 0, math.deg(me.Heading or 0), ias, me.Position.x or 0, me.Position.z or 0)
        end
    end
    local msg = string.format("IC2|%s|%s|%.0f|%s", string.gsub(tostring(unitType), "|", "/"),
        string.gsub(tostring(pilot), "|", "/"), mtime, pos)
    udp:sendto(msg, "127.0.0.1", IC_PORT)
end

DCS.setUserCallbacks({
    onMissionLoadEnd = function() pcall(writeMissionInfo); pcall(icMissionStart) end,
    onSimulationStart = function() pcall(writeMissionInfo); pcall(icMissionStart) end,
    onSimulationFrame = function() pcall(icSend) end,
})

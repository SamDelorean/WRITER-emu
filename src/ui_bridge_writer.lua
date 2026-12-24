-- SPDX-License-Identifier: BSD-3-Clause
-- Writer Stable UI bridge (autoboot script). Mirrors the proven AS3K
-- ui_bridge.lua mechanism (control-file polling + periodic screen
-- snapshot), adapted for Writer's keyboard: fields are addressed by
-- (port tag, bit mask) instead of matching PORT_NAME text, because
-- Writer's PORT_NAME labels are verbose diagnostic strings, not clean
-- key names like AS3K's.
--
-- Control file commands (one per line, consumed and truncated each poll):
--   CELL <ROWn> <bit> <0|1>      -- set one matrix cell directly (manual typing from the UI)
--   CHORD_ESCZ                   -- press ESC(ROW6,6)+Z(ROW2,6) together, hold, release;
--                                    eases the problematic boot. Password (ACE135+Enter)
--                                    is typed manually afterward via CELL commands, never
--                                    injected automatically.
--   RESET                        -- manager.machine:soft_reset()
--   EXIT                         -- manager.machine:exit()
--
-- Frame output: PNG snapshot of the ":screen" every ~100ms, same cadence as AS3K.

local m = manager.machine
local ctrl_path = os.getenv("WRITER_UI_CONTROL_FILE")
local frame_path = os.getenv("WRITER_UI_FRAME_PNG_FILE")

local function find_field(row_tag, bit_mask)
	local port = m.ioport.ports[":" .. row_tag]
	if not port then return nil end
	for _, field in pairs(port.fields) do
		if field.mask == bit_mask then return field end
	end
	return nil
end

local field_cache = {}
local function get_field(row_tag, bit)
	local key = row_tag .. ":" .. tostring(bit)
	if field_cache[key] == nil then
		field_cache[key] = find_field(row_tag, 1 << bit) or false
	end
	return field_cache[key] or nil
end

local function set_cell(row_tag, bit, state)
	local f = get_field(row_tag, bit)
	if f then f:set_value(state and 1 or 0) end
end

local function press_release(row_tag, bit, hold_frames)
	set_cell(row_tag, bit, true)
	for _ = 1, (hold_frames or 6) do emu.wait(0) end
	set_cell(row_tag, bit, false)
end

-- Writer matrix cells used by this bridge (ROW tag, bit index).
local CELL = {
	ESC   = {"ROW6", 6},
	Z     = {"ROW2", 6},
	A     = {"ROW3", 6},
	C     = {"ROW2", 10},
	E     = {"ROW0", 10},
	ONE   = {"ROW1", 6},
	THREE = {"ROW1", 10},
	FIVE  = {"ROW4", 14},
	ENTER = {"ROW2", 4},
}

local function chord_escz()
	set_cell(CELL.ESC[1], CELL.ESC[2], true)
	set_cell(CELL.Z[1], CELL.Z[2], true)
	for _ = 1, 10 do emu.wait(0) end
	set_cell(CELL.ESC[1], CELL.ESC[2], false)
	set_cell(CELL.Z[1], CELL.Z[2], false)
end

-- Confirmed real Master Reset sequence (confirmed on physical hardware:
-- ESC+Z, matrix positions row2/col6 and row6/col6, per WRITER_RE_00 /
-- "Master Reset"). The firmware evaluates it at 2460-2466, during the
-- first keyboard scan right after reset (CALL 046B at 243F), BEFORE the
-- memory check -- which is why the chord must already be held when the
-- reset fires, not applied after. No document records a verified
-- frame/ms duration for how long to hold it (only "hold at power-on");
-- a generous margin (60 frames, double the earlier value) is used here
-- to safely cover that first scan. After releasing the chord, control
-- returns to the user to type the real ACE135 + Enter password by hand
-- (never injected automatically, by design).
local function master_reset_escz()
	-- Order matters: soft_reset() first, THEN assert the chord. If the
	-- machine's own reset handling re-samples/clears ioport field values
	-- (some MAME drivers do this on device_reset), asserting the chord
	-- BEFORE reset risked having it wiped out before the firmware's first
	-- keyboard scan ever saw it -- which matches the observed symptom
	-- (resets, but always falls through to the normal failure message).
	m:soft_reset()
	set_cell(CELL.ESC[1], CELL.ESC[2], true)
	set_cell(CELL.Z[1], CELL.Z[2], true)
	local f = io.open((os.getenv("WRITER_UI_CONTROL_FILE") or "/tmp/writer_ctrl") .. ".debug", "w")
	if f then
		f:write(string.format("master_reset_escz: soft_reset done, chord asserted at machine time %.4f\n", m.time:as_double()))
		f:close()
	end
	for _ = 1, 60 do emu.wait(0) end
	set_cell(CELL.ESC[1], CELL.ESC[2], false)
	set_cell(CELL.Z[1], CELL.Z[2], false)
end

local function type_ace135_enter()
	local seq = {CELL.A, CELL.C, CELL.E, CELL.ONE, CELL.THREE, CELL.FIVE, CELL.ENTER}
	for _, c in ipairs(seq) do
		press_release(c[1], c[2], 6)
		for _ = 1, 4 do emu.wait(0) end
	end
end

local function handle_command(line)
	local cmd, a, b, c = line:match("^(%S+)%s*(%S*)%s*(%S*)%s*(%S*)$")
	if cmd == "CELL" then
		set_cell(a, tonumber(b), c == "1")
	elseif cmd == "CHORD_ESCZ" then
		chord_escz()
	elseif cmd == "MASTER_RESET_ACE135" then
		-- Real confirmed sequence: soft_reset() + ESC+Z held through the
		-- first keyboard scan (master_reset_escz(), see its comment above).
		-- Password (ACE135+Enter) is still typed manually by the user via
		-- CELL commands from the UI/keyboard afterward -- never injected
		-- automatically. type_ace135_enter() stays defined above for
		-- manual/diagnostic use only.
		master_reset_escz()
	elseif cmd == "RESET" then
		m:soft_reset()
	elseif cmd == "EXIT" then
		m:exit()
	end
end

local function poll_control()
	if not ctrl_path then return end
	local f = io.open(ctrl_path, "r")
	if not f then return end
	local content = f:read("*a")
	f:close()
	if content and #content > 0 then
		os.remove(ctrl_path)
		for line in content:gmatch("[^\r\n]+") do
			handle_command(line)
		end
	end
end

local function snapshot_frame()
	if not frame_path then return end
	local screen = m.screens[":screen"]
	if not screen then return end
	screen:snapshot(frame_path)
end

emu.register_periodic(function()
	poll_control()
end)

local frame_counter = 0
emu.register_frame_done(function()
	frame_counter = frame_counter + 1
	if frame_counter % 6 == 0 then snapshot_frame() end
end)

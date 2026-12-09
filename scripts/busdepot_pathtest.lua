-- 버스 차고지 길 찾기 시험 (반지름 1.5, 높이 5, 점프 없음). Studio execute_luau 로 그대로 실행.
local PFS = game:GetService("PathfindingService")
local V = Vector3.new
local tests = {
	{"도로→차고 안", V(200, 27, -350), V(160, 27, -310)},
	{"도로→무너진 지붕판→지붕", V(220, 27, -345), V(190, 42, -310)},
	{"차고 지붕→다리→PG 옥상", V(274, 42, -290), V(274, 39, -250)},
	{"PG 옥상→다리→차고 지붕", V(250, 39, -240), V(140, 42, -300)},
	{"보도→바깥 철계단→사무동 2층", V(390, 27, -300), V(350, 42, -310)},
	{"사무동 1층→안 계단→2층", V(345, 27, -322), V(352, 42, -308)},
	{"사무동 2층→차고 지붕", V(340, 42, -310), V(250, 42, -300)},
	{"차고 안→남쪽 뒷문→테라스", V(161, 27, -300), V(161, 27, -272)},
	{"차고 안 서→동", V(120, 27, -300), V(320, 27, -300)},
	{"테라스 서→동 (다리 밑)", V(150, 27, -273), V(320, 27, -273)},
	{"무너진 지붕판 가운데 (x 220)", V(220, 27, -345), V(220, 42, -284), true},
}
local out, ok = {}, 0
for _, t in ipairs(tests) do
	local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false})
	local s, e = pcall(function() path:ComputeAsync(t[2], t[3]) end)
	local st = s and path.Status.Name or ("ERR " .. tostring(e))
	if st == "Success" then ok += 1 end
	local note = ""
	if t[4] and st == "Success" then -- 경사로 가운데로 가는지: z −330..−300 사이 길점의 x 범위
		local lo, hi = math.huge, -math.huge
		for _, w in ipairs(path:GetWaypoints()) do
			local p = w.Position
			if p.Z > -330 and p.Z < -300 then lo = math.min(lo, p.X); hi = math.max(hi, p.X) end
		end
		note = (" (경사로 구간 x %.1f..%.1f)"):format(lo, hi)
	end
	table.insert(out, t[1] .. ": " .. st .. note)
end
return ok .. "/" .. #tests .. "\n" .. table.concat(out, "\n")

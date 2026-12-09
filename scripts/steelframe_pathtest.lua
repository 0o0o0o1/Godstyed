-- 공사 중 철골 건물 길 찾기 시험 (반지름 1.5, 높이 5, 점프 없음). Studio execute_luau 로 그대로 실행.
local PFS = game:GetService("PathfindingService")
local tests = {
	{"보도→1층 안 (트럭 문)", Vector3.new(72, 3, -140), Vector3.new(78, 3, -182)},
	{"보도→2층 (가설 계단)", Vector3.new(72, 3, -140), Vector3.new(70, 15, -205)},
	{"언덕 위→2층 (북쪽 틈)", Vector3.new(84, 27, -285), Vector3.new(80, 15, -210)},
	{"언덕 위→크레인 밑", Vector3.new(84, 27, -285), Vector3.new(58, 23, -256)},
	{"서쪽 보도→언덕 위 (울타리 밖)", Vector3.new(44, 3, -165), Vector3.new(44, 27, -285)},
	{"동쪽 보도→언덕 위 (울타리 밖)", Vector3.new(102, 3, -160), Vector3.new(104, 27, -285)},
	{"1층 안→언덕 위 (건물 통과)", Vector3.new(78, 3, -182), Vector3.new(84, 27, -285)},
	{"오르막 도로 서쪽 차선 남→북 (쓰러진 크레인 옆)", Vector3.new(-30, 13, -235), Vector3.new(-30, 26, -290)},
	{"오르막 도로 동쪽 차선 남→북 (크레인 팔 끝 돌아감)", Vector3.new(30, 13, -235), Vector3.new(30, 26, -290)},
}
local out, ok = {}, 0
for _, t in ipairs(tests) do
	local path = PFS:CreatePath({AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false})
	local s, e = pcall(function() path:ComputeAsync(t[2], t[3]) end)
	local st = s and path.Status.Name or ("ERR " .. tostring(e))
	if st == "Success" then ok += 1 end
	table.insert(out, t[1] .. ": " .. st)
end
return ok .. "/" .. #tests .. "\n" .. table.concat(out, "\n")

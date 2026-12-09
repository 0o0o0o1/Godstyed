-- 추모 쉼터 길 찾기 시험 (반지름 1.5, 높이 5, 점프 없음). Studio execute_luau 로 그대로 실행.
local PFS = game:GetService("PathfindingService")
local tests = {
	{"보도→추모 벽 앞", Vector3.new(-160, 3, -104), Vector3.new(-160, 3, -141)},
	{"보도→정자 탁자 옆", Vector3.new(-160, 3, -104), Vector3.new(-115, 3, -143)},
	{"광장 서→동", Vector3.new(-184, 3, -146), Vector3.new(-136, 3, -114)},
	{"보도→서쪽 잔디", Vector3.new(-200, 3, -104), Vector3.new(-204, 3, -132)},
	{"정자→성당 옆", Vector3.new(-115, 3, -143), Vector3.new(-98, 3, -135)},
	{"화단 뒤→게시판 앞", Vector3.new(-160, 3, -138), Vector3.new(-147, 3, -116.5)},
	{"서쪽 잔디→정자 (담 밖 돌아감)", Vector3.new(-204, 3, -132), Vector3.new(-110, 3, -142)},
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

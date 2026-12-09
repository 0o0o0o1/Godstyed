-- 작은 상가 줄 + 버스 정류장 길 찾기 시험 16개 (마을 place, 0-14). Studio execute_luau 로 그대로 실행.
-- 반지름 1.5, 높이 5, 점프 없음. 결과: "ok n/16" + 실패 목록. (시험점이 의자·가구 안이나 1.5 안이면 NoPath — 점 잘못)
local PFS = game:GetService("PathfindingService")
local T = {
	{ "보도→편의점", Vector3.new(-645, 3.5, 330), Vector3.new(-645, 3.8, 318.5) },
	{ "편의점→창고", Vector3.new(-645, 3.8, 318.5), Vector3.new(-661, 3.8, 295) },
	{ "보도→분식집 안", Vector3.new(-580, 3.5, 330), Vector3.new(-598, 3.8, 301) },
	{ "보도→내려앉은 지붕→편의점 지붕", Vector3.new(-596, 3.5, 327), Vector3.new(-640, 18.3, 306) },
	{ "뒤뜰→세탁소", Vector3.new(-560, 3.5, 270), Vector3.new(-560, 3.8, 305) },
	{ "세탁소→보도", Vector3.new(-560, 3.8, 305), Vector3.new(-556, 3.5, 330) },
	{ "보도→미용실", Vector3.new(-490, 3.5, 330), Vector3.new(-495, 3.8, 310) },
	{ "보도→철물점", Vector3.new(-448, 3.5, 330), Vector3.new(-448, 3.8, 310) },
	{ "뒤뜰→철계단→동쪽 지붕", Vector3.new(-420, 3.5, 270), Vector3.new(-440, 18.3, 306) },
	{ "부동산→뒤뜰", Vector3.new(-400, 3.8, 308), Vector3.new(-400, 3.5, 270) },
	{ "서쪽 지붕→분식집 뒤 지붕", Vector3.new(-660, 18.3, 306), Vector3.new(-596, 18.3, 293) },
	{ "사무실 하역장 앞→상가 앞 보도", Vector3.new(-489, 3.5, 238), Vector3.new(-480, 3.5, 330) },
	{ "골목→정류장 의자 앞", Vector3.new(-523, 3, 300), Vector3.new(-598, 3.5, 332.2) },
	{ "정류장→버스 옆 도로", Vector3.new(-598, 3.5, 332.2), Vector3.new(-548, 3, 338.5) },
	{ "보도→부동산", Vector3.new(-398, 3.5, 330), Vector3.new(-398, 3.8, 308) },
	{ "뒤뜰→분식집 뒷문", Vector3.new(-588, 3.5, 270), Vector3.new(-598, 3.8, 301) },
}
local ok, fails = 0, {}
for _, t in ipairs(T) do
	local p = PFS:CreatePath({ AgentRadius = 1.5, AgentHeight = 5, AgentCanJump = false })
	local s, e = pcall(function() p:ComputeAsync(t[2], t[3]) end)
	if s and p.Status == Enum.PathStatus.Success then
		ok += 1
	else
		table.insert(fails, t[1] .. ":" .. tostring(s and p.Status or e))
	end
end
return ("ok %d/%d %s"):format(ok, #T, table.concat(fails, " | "))

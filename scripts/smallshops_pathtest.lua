-- 작은 가게 줄 길 찾기 시험 (마을 place, 0-15). Studio execute_luau 로 그대로 실행.
-- 반지름 1.5, 높이 5, 점프 없음. 결과: "ok n/N" + 실패 목록. (꽃집 점을 작업대 안 (−303,−126) 에 두면 NoPath — 점 잘못)
local PFS = game:GetService("PathfindingService")
local T = {
	{ "보도→꽃집 (경사 올라 바닥 3.1)", Vector3.new(-303, 3.5, -102), Vector3.new(-292, 6.1, -126) },
	{ "꽃집→뒷문→비탈", Vector3.new(-292, 6.1, -126), Vector3.new(-298, 6, -142) },
	{ "비탈→휴대폰 뒤 단", Vector3.new(-250, 4, -142), Vector3.new(-265, 4.8, -129) },
	{ "보도→휴대폰 (반 셔터 밑)", Vector3.new(-264, 3.5, -102), Vector3.new(-264, 3.8, -115) },
	{ "휴대폰 앞→뒤 단", Vector3.new(-264, 3.8, -115), Vector3.new(-270, 4.8, -130) },
	{ "보도→불탄 치킨집", Vector3.new(-227, 3.5, -102), Vector3.new(-220, 3.8, -122) },
	{ "치킨집→뒷문→뒤", Vector3.new(-220, 3.8, -122), Vector3.new(-218, 3.5, -145) },
	{ "보도→문구점", Vector3.new(-190, 3.5, -102), Vector3.new(-196, 3.8, -124) },
	{ "보도→정육점", Vector3.new(-155, 3.5, -102), Vector3.new(-145, 3.8, -128) },
	{ "정육점→냉동 창고", Vector3.new(-145, 3.8, -128), Vector3.new(-167, 3.8, -129) },
	{ "정육점→뒷문→뒤", Vector3.new(-145, 3.8, -128), Vector3.new(-148, 3.5, -145) },
	{ "뒤→철계단→지붕", Vector3.new(-215, 3.5, -145), Vector3.new(-260, 18.3, -122) },
	{ "지붕 서쪽 끝→동쪽 끝", Vector3.new(-315, 18.3, -122), Vector3.new(-145, 18.3, -122) },
	{ "보도 서쪽 끝→동쪽 끝", Vector3.new(-320, 3.5, -102), Vector3.new(-140, 3.5, -102) },
	{ "문구점→뒷문→뒤", Vector3.new(-196, 3.8, -124), Vector3.new(-204, 3.5, -145) },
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

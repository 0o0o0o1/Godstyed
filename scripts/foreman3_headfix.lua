-- 공장 보스 v3 머리 (foreman3_studio.lua 다음에 한 번): 고개를 세우고(+28도), 목 관절 축을 앞으로 내밀린 목 자리로 옮김.
-- 까닭: 쉬는 동작이 고개를 35도 숙임 → 안전모 챙이 눈을 가림. 목 축이 몸 가운데라 고개가 돌 때 얼굴이 가슴으로 내려앉음.
local function fix(m)
	if m:GetAttribute("HeadFixed") then return "이미 함" end
	local s = m:GetScale()
	local piv = Vector3.new(-0.14, 0.87, -1.22) * s          -- 새 목 자리 (HRP 기준, 쉬는 자세)
	local neck = Vector3.new(0, 1.099, 0) * s
	local head = m.Head
	local pHead = Vector3.new(0, 1.674, 0) * s                -- 쉬는 자세의 Head 중심
	local R = CFrame.new(piv - pHead) * CFrame.Angles(math.rad(28), 0, 0) * CFrame.new(pHead - piv)
	local n = 0
	for _, p in m:GetChildren() do
		if p:IsA("BasePart") and p.Name:find("^Head__") then
			local w = p.Attach; w.C0 = R * w.C0; n += 1
			if not m:IsDescendantOf(workspace) then p.CFrame = head.CFrame * w.C0 end
		end
	end
	m.UpperTorso.NeckRigAttachment.Position += piv - neck
	head.NeckRigAttachment.Position += piv - neck
	m:SetAttribute("HeadFixed", true)
	return "머리 메쉬 " .. n
end
return fix

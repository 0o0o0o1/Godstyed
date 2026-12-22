-- Town2 먼 풍경 가볍게 (SLIM: Model.LevelOfDetail). 모양·자리는 건드리지 않고 속성만 바꿈.
-- 쓰는 법 (Edit): _G.SLIM = { stage = 1, names = { "사무실 빌딩", ... } } 후 실행 → 켜기 (names 없으면 LIST 전부)
--                 _G.SLIM = { stage = 0 } → 전부 원래대로 (바꾼 모델마다 LodBefore 속성에 원래 값이 있음)
--                 _G.SLIM = { radius = 512 } → 스트리밍 목표 거리도 바꿈 (원래 1024, stage = 0 이면 1024 로 돌아감)
local CHS = game:GetService("ChangeHistoryService")
local cfg = _G.SLIM or { stage = 1 }
local LIST = {}
for _, m in workspace.Town2_Buildings:GetChildren() do
	if m:IsA("Model") then
		table.insert(LIST, m)
	end
end
local n, skip = 0, {}
if cfg.stage == 0 then
	for _, m in workspace:GetDescendants() do
		if m:IsA("Model") and m:GetAttribute("LodBefore") then
			m.LevelOfDetail = Enum.ModelLevelOfDetail[m:GetAttribute("LodBefore")]
			m:SetAttribute("LodBefore", nil)
			n += 1
		elseif m:IsA("Model") and m.LevelOfDetail == Enum.ModelLevelOfDetail.SLIM then
			m.LevelOfDetail = Enum.ModelLevelOfDetail.Automatic -- 표시를 지운 뒤(확정)에도 되돌릴 수 있게: 원래 값은 모두 Automatic 이었음
			n += 1
		end
	end
	local r = workspace:GetAttribute("StreamTargetBefore")
	if r then
		workspace.StreamingTargetRadius = r
		workspace:SetAttribute("StreamTargetBefore", nil)
	end
elseif cfg.stage == 1 then
	local want
	if cfg.names then
		want = {}
		for _, k in cfg.names do
			want[k] = true
		end
	end
	for _, m in LIST do
		if not want or want[m.Name] then
			local bad
			for _, d in m:GetDescendants() do
				if d:IsA("Humanoid") or d:IsA("LuaSourceContainer") or (d:IsA("BasePart") and not d.Anchored) then
					bad = d.ClassName
					break
				end
			end
			if bad then
				table.insert(skip, m.Name .. "(" .. bad .. ")")
			else
				if not m:GetAttribute("LodBefore") then
					m:SetAttribute("LodBefore", m.LevelOfDetail.Name)
				end
				m.LevelOfDetail = Enum.ModelLevelOfDetail.SLIM
				n += 1
			end
		end
	end
end
if cfg.radius then
	if not workspace:GetAttribute("StreamTargetBefore") then
		workspace:SetAttribute("StreamTargetBefore", workspace.StreamingTargetRadius)
	end
	workspace.StreamingTargetRadius = cfg.radius
end
CHS:SetWaypoint("Town2 SLIM")
return ("바꾼 모델 %d, 건너뜀 %s, 스트리밍 목표 %d"):format(n, table.concat(skip, ", "), workspace.StreamingTargetRadius)

-- Town2 최적화 2단계: 폐차 차체 12종을 줄인 메시로 갈아 끼우기 (2026-12-22)
-- 메시: scripts/wreck_body_lod.py (blender -b) → exports/wreck/lod/WreckLod_*.fbx → scripts/upload_models.py
-- workspace 안에서 원래 MeshId 를 쓰는 MeshPart 만 ApplyMesh 로 바꿈 (위치·크기·색·SurfaceAppearance·충돌 켬/끔 그대로).
-- ServerStorage 의 틀은 안 건드림 → 폐차를 틀에서 다시 놓으면 이 스크립트를 다시 돌릴 것.
-- 실행: _G.WBL_STAGE = 1 (줄인 메시로) / 0 (원래 메시로 되돌리기)
local AS = game:GetService("AssetService")
local CHS = game:GetService("ChangeHistoryService")
local STAGE = _G.WBL_STAGE or 1
-- 이름 = { 원래 메시, 줄인 메시 }
local DATA = {
	Hatch_Burnt = { 129320971400706, 128165843112725 },
	Hatch_Crash = { 86706344483706, 86686155637723 },
	Hatch_Rust = { 109434306578022, 93971675252045 },
	Pickup_Burnt = { 115708017960874, 81125673858717 },
	Pickup_Crash = { 124872539297879, 116389252595121 },
	Pickup_Rust = { 87922866546183, 90651090046633 },
	Sedan_Burnt = { 100661915581683, 96510646325682 },
	Sedan_Crash = { 85740777977799, 97458835748129 },
	Sedan_Rust = { 121562997699197, 106994476311495 },
	Van_Burnt = { 132231329278252, 98528125669261 },
	Van_Crash = { 126074205162778, 131757615611477 },
	Van_Rust = { 91543389238059, 72980084345119 },
}
local from, to = 1, 2
if STAGE == 0 then
	from, to = 2, 1
end

-- 틀을 모두 만든 뒤에만 바꾸기 시작 (중간 실패로 반만 바뀌지 않게)
local tpl = {}
for name, ids in DATA do
	local mp = AS:CreateMeshPartAsync(Content.fromAssetId(ids[to]), {
		CollisionFidelity = Enum.CollisionFidelity.Default,
		RenderFidelity = Enum.RenderFidelity.Automatic,
	})
	tpl[tostring(ids[from])] = { name = name, mp = mp }
end

local count, total, sizeOff, posOff = {}, 0, 0, 0
for _, d in workspace:GetDescendants() do
	if d:IsA("MeshPart") then
		local t = tpl[d.MeshId:match("%d+") or ""]
		if t then
			local size, cf = d.Size, d.CFrame
			d:ApplyMesh(t.mp)
			if (d.Size - size).Magnitude > 1e-3 then
				sizeOff += 1
				d.Size = size
			end
			if (d.Position - cf.Position).Magnitude > 1e-3 then
				posOff += 1
				d.CFrame = cf
			end
			count[t.name] = (count[t.name] or 0) + 1
			total += 1
		end
	end
end
for _, t in tpl do
	t.mp:Destroy()
end
CHS:SetWaypoint(STAGE == 0 and "Town2 wreck body original" or "Town2 wreck body lod")
local s = {}
for k, n in count do
	table.insert(s, k .. "=" .. n)
end
table.sort(s)
return ("바꾼 차체 %d (크기 고침 %d, 자리 고침 %d) %s"):format(total, sizeOff, posOff, table.concat(s, " "))

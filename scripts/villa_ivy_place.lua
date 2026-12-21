-- 빌라 이끼·덩굴 배치 (Town2, 2026-12-21, 인수인계 ⑦-25 ④). 마을 place 에서 실행, 다시 실행 가능.
--   python scripts/villa_ivy_place.py → exports/villa_ivy_place.lua (모델 ID·가운데 좌표를 채움, 이 파일은 틀)
-- 출력 Workspace.Town2_Villa.Ivy (Mesh 와 따로라 villa_place 를 다시 해도 남음, VL 1 은 Town2_Villa 를 통째로 지우니 그 뒤 다시 실행), 원본 ServerStorage.Assets.Villa_IvyCH.
-- 잎·줄기·이끼 재질은 경찰서 것(맵 공통: 잎 77669247244330, 줄기 Wood + Tree_Bark, 이끼 89838256211209)을 Clone 해 메시만 바꿈.
local SS, IS = game:GetService("ServerStorage"), game:GetService("InsertService")
local ORIGIN = CFrame.new(-182, 104.5, -2003)
local MODEL_ID = --@MODEL@
local CEN = {
	--@CENTERS@
}
local F = workspace.Town2_Villa
local P = workspace.Town2_Police
local REF = { IvyLeaves = P:FindFirstChild("Police_CH_I1_IvyLeaves", true), IvyStems = P:FindFirstChild("Police_CH_I1_IvyStems", true), Moss = P:FindFirstChild("Police_CH_G_Moss", true) }
assert(REF.IvyLeaves and REF.IvyStems and REF.Moss, "경찰서 덩굴 재질 본보기 없음")
local out = {}
local A = SS:FindFirstChild("Assets") or Instance.new("Folder", SS); A.Name = "Assets"
local lm = IS:LoadAsset(MODEL_ID)
local asset = lm:FindFirstChildWhichIsA("Model") or lm
for _, d in asset:GetDescendants() do if d:IsA("PackageLink") or d:IsA("LuaSourceContainer") then d:Destroy() end end
local oldA = A:FindFirstChild("Villa_IvyCH"); if oldA then oldA:Destroy() end
asset.Name = "Villa_IvyCH"; asset.Parent = A
local src = {}
for _, d in asset:GetDescendants() do if d:IsA("MeshPart") then src[d.Name] = d end end

local ivy = Instance.new("Model"); ivy.Name = "Ivy"
local n, total = 0, 0
for name, c in CEN do
	total += 1
	local s, key = src[name], name:match("_(%a+)$")
	if not s or not REF[key] then table.insert(out, "없음 " .. name); continue end
	local p = REF[key]:Clone(); local tex = p.TextureID
	p:ApplyMesh(s); if tex ~= "" then p.TextureID = tex end
	p.Name = name; p.Size = s.MeshSize; p.CFrame = ORIGIN * CFrame.new(c)
	p.Anchored = true; p.CanCollide = false; p.CanQuery = false; p.CanTouch = false
	p.CastShadow = key ~= "Moss"; p.Parent = ivy; n += 1
end
local old = F:FindFirstChild("Ivy"); if old then old:Destroy() end
ivy.Parent = F
game:GetService("ChangeHistoryService"):SetWaypoint("빌라 이끼·덩굴 배치")
local lo, hi = Vector3.one * 1e9, Vector3.one * -1e9
for _, p in ivy:GetChildren() do lo = lo:Min(p.Position - p.Size / 2); hi = hi:Max(p.Position + p.Size / 2) end
table.insert(out, ("이끼·덩굴 %d / %d, 범위 %s ~ %s"):format(n, total, tostring(lo), tostring(hi)))
return table.concat(out, "\n")

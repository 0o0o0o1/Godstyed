-- Town2 폐차 유리·금 간 앞유리 합치기 (Town2 최적화 3단계, 2026-12-22, 스킬 roblox-map-optimize)
-- 폐차(Town2_Props.Wrecks·WrecksOverpass)의 옆·뒷유리 T0.35 Glass 3c464c + 금 간 앞유리 T0.25 Glass a5aaa5
--   560조각 → 87 MeshPart (workspace.Town2_WreckGlass_Merged)
-- 메시: Studio 안에서 EditableMesh 로 합치고 AssetService:CreateAssetAsync 로 그룹(597081155) 메시 에셋으로 올림.
--   묶음 키 WG_<투명도×100>_<floor(x/192)>_<floor(z/192)>, 값 = 메시ID#조각 수.
-- 실행: _G.WGM_STAGE = 1 (놓기, 원래 조각은 ServerStorage.Town2_WreckGlass_Original 로 옮기고 각 조각에 ObjectValue OrigParent)
--       _G.WGM_STAGE = 0 (되돌리기: 합친 것 지우고 원래 조각을 OrigParent 로 되돌림)
local AS = game:GetService("AssetService")
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local STAGE = _G.WGM_STAGE or 1
local CELL = 192
local PROPS = {
	[25] = { color = Color3.fromHex("a5aaa5"), t = 0.25 },
	[35] = { color = Color3.fromHex("3c464c"), t = 0.35 },
}
local DATA = [[
WG_25_-1_-11=104490828592718#2
WG_25_-1_-5=111817749984463#2
WG_25_-1_-6=139439265901161#3
WG_25_-1_-8=92971217531826#12
WG_25_-1_-9=78659057187920#4
WG_25_-2_-7=108054619684851#4
WG_25_-2_-8=139529128175285#16
WG_25_-2_-9=106921553824034#2
WG_25_-3_-5=109929337321300#4
WG_25_-3_-6=129701887579966#6
WG_25_-3_-7=77640340555293#13
WG_25_-3_-8=71389193911319#21
WG_25_-3_-9=113203998389802#2
WG_25_0_-11=122665297804644#5
WG_25_0_-12=75232439802875#5
WG_25_0_-5=76850377860628#2
WG_25_0_-6=124617453325281#2
WG_25_0_-8=85494914570453#16
WG_25_0_-9=113794128341374#4
WG_25_1_-11=134214039264921#5
WG_25_1_-12=105462897427911#3
WG_25_1_-6=101829811229016#5
WG_25_1_-7=134195618962111#7
WG_25_1_-8=125782158775311#1
WG_25_1_-9=73195794236047#8
WG_25_2_-11=134318504198193#9
WG_25_2_-12=94764642592059#2
WG_25_2_-5=82043301306226#7
WG_25_2_-6=102847191452943#9
WG_25_2_-7=96239139489145#9
WG_25_2_-8=111530660113048#14
WG_25_2_-9=107092788522784#4
WG_25_3_-11=101589084623823#6
WG_25_3_-12=91983151148407#3
WG_25_3_-7=88936971183074#9
WG_25_3_-8=87295534642557#17
WG_25_3_-9=95045951531803#2
WG_25_4_-10=111506331895982#4
WG_25_4_-11=89845957649896#6
WG_25_4_-5=136970604805441#1
WG_25_4_-6=112477292419702#5
WG_25_4_-7=125099400830644#7
WG_25_4_-8=100856553261143#8
WG_25_4_-9=113703327251037#4
WG_35_-1_-11=135320083628268#2
WG_35_-1_-5=90567981289528#2
WG_35_-1_-6=89909918409837#3
WG_35_-1_-8=104332044898060#12
WG_35_-1_-9=112843877520655#4
WG_35_-2_-7=103726133001954#4
WG_35_-2_-8=83029419210643#17
WG_35_-2_-9=79080141327224#2
WG_35_-3_-5=133362886161402#4
WG_35_-3_-6=104845487048812#6
WG_35_-3_-7=107623602418624#15
WG_35_-3_-8=89199117180597#18
WG_35_-3_-9=96598352775407#2
WG_35_0_-11=119583632881209#5
WG_35_0_-12=116326845638512#5
WG_35_0_-5=137924412301854#2
WG_35_0_-6=77277182390043#2
WG_35_0_-8=107088469850212#17
WG_35_0_-9=102021446152414#2
WG_35_1_-11=78849856533182#6
WG_35_1_-12=139722233758613#3
WG_35_1_-6=96004257746644#7
WG_35_1_-7=130517910435805#5
WG_35_1_-8=84772672813455#1
WG_35_1_-9=134816307317906#9
WG_35_2_-11=73750552271152#8
WG_35_2_-12=76752639186041#2
WG_35_2_-5=112275905723696#7
WG_35_2_-6=134930497167186#9
WG_35_2_-7=88025438700397#10
WG_35_2_-8=114972827489284#14
WG_35_2_-9=100758835481915#4
WG_35_3_-11=136259601518786#7
WG_35_3_-12=71193646599282#3
WG_35_3_-7=89652257281598#8
WG_35_3_-8=85864184594230#18
WG_35_3_-9=81685202485524#2
WG_35_4_-10=86368261393773#4
WG_35_4_-11=113013502661375#5
WG_35_4_-6=104277689618826#6
WG_35_4_-7=119760361859184#7
WG_35_4_-8=88597841006174#7
WG_35_4_-9=139718623729260#4
]]

local function originals()
	local list = {}
	for _, name in { "Wrecks", "WrecksOverpass" } do
		for _, d in workspace.Town2_Props[name]:GetDescendants() do
			if d:IsA("MeshPart") then
				local t = math.floor(d.Transparency * 100 + 0.5)
				if PROPS[t] and d.Material == Enum.Material.Glass then
					table.insert(list, { part = d, t = t })
				end
			end
		end
	end
	return list
end

if STAGE == 0 then
	local store = SS:FindFirstChild("Town2_WreckGlass_Original")
	local back = 0
	if store then
		for _, p in store:GetChildren() do
			local ov = p:FindFirstChild("OrigParent")
			if ov and ov.Value then
				p.Parent = ov.Value
				ov:Destroy()
				back += 1
			end
		end
		if #store:GetChildren() == 0 then
			store:Destroy()
		end
	end
	local m = workspace:FindFirstChild("Town2_WreckGlass_Merged")
	if m then
		m:Destroy()
	end
	CHS:SetWaypoint("Town2 wreck glass unmerged")
	return ("되돌림 %d"):format(back)
end

if workspace:FindFirstChild("Town2_WreckGlass_Merged") then
	return "이미 있음 (먼저 _G.WGM_STAGE=0)"
end
-- 조각 수 맞는지 먼저 확인
local want = {}
for line in DATA:gmatch("[^\n]+") do
	local key, id, n = line:match("^(%S+)=(%d+)#(%d+)$")
	want[key] = { id = tonumber(id), n = tonumber(n), parts = {} }
end
local list = originals()
for _, o in list do
	local p = o.part
	local key = ("WG_%02d_%d_%d"):format(o.t, math.floor(p.Position.X / CELL), math.floor(p.Position.Z / CELL))
	if not want[key] then
		return "DATA 에 없는 묶음 " .. key .. " (폐차가 옮겨졌으면 메시를 다시 만들어야 함)"
	end
	table.insert(want[key].parts, p)
end
for key, w in want do
	if #w.parts ~= w.n then
		return ("조각 수 다름 %s: %d ≠ %d"):format(key, #w.parts, w.n)
	end
end

local folder = Instance.new("Folder")
folder.Name = "Town2_WreckGlass_Merged"
local store = SS:FindFirstChild("Town2_WreckGlass_Original") or Instance.new("Folder")
store.Name = "Town2_WreckGlass_Original"
store.Parent = SS
local made, fails = 0, {}
for key, w in want do
	local ok, mp = pcall(function()
		return AS:CreateMeshPartAsync(Content.fromAssetId(w.id), {
			CollisionFidelity = Enum.CollisionFidelity.Box,
			RenderFidelity = Enum.RenderFidelity.Precise,
		})
	end)
	if not ok then
		table.insert(fails, key)
		continue
	end
	local p0 = w.parts[1]
	-- 놓는 자리 = 메시를 만들 때 기준점(조각들 Position±Size 상자의 가운데). 메시는 이 원점 기준으로 그려짐
	-- (메시 상자 가운데를 더하면 그만큼 밀림, 2026-12-22 확인)
	local lo, hi = Vector3.one * 1e9, -Vector3.one * 1e9
	for _, p in w.parts do
		lo = lo:Min(p.Position - p.Size)
		hi = hi:Max(p.Position + p.Size)
	end
	mp.Name = key
	mp.Anchored = true
	mp.CFrame = CFrame.new((lo + hi) / 2)
	mp.Material = p0.Material
	mp.MaterialVariant = p0.MaterialVariant
	mp.Color = p0.Color
	mp.Transparency = p0.Transparency
	mp.Reflectance = p0.Reflectance
	mp.CastShadow = p0.CastShadow
	mp.CanCollide = false
	mp.CanQuery = false
	mp.CanTouch = false
	mp:SetAttribute("Pieces", w.n)
	mp.Parent = folder
	made += 1
	task.wait()
end
if #fails > 0 then
	folder:Destroy()
	return "메시 만들기 실패: " .. table.concat(fails, ",")
end
folder.Parent = workspace
for _, w in want do
	for _, p in w.parts do
		local ov = Instance.new("ObjectValue")
		ov.Name = "OrigParent"
		ov.Value = p.Parent
		ov.Parent = p
		p.Parent = store
	end
end
CHS:SetWaypoint("Town2 wreck glass merged")
return ("합친 것 %d, 옮긴 조각 %d"):format(made, #list)

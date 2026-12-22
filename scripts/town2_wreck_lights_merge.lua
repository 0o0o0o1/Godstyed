-- Town2 폐차 전조등·후미등 합치기 (Town2 최적화 1단계, 2026-12-22, 스킬 roblox-map-optimize)
-- 폐차(Town2_Props.Wrecks·WrecksOverpass) 반투명 조각 중 겹치는 층이 없는 두 종류만 합침:
--   후미등 T0.15 Glass 82201a · 전조등 T0.20 Glass cdc8b4  (560조각 → 88 MeshPart, workspace.Town2_WreckLights_Merged)
--   유리 T0.35·금 간 유리 T0.25 는 town2_wreck_glass_merge.lua 에서 따로 합침 (3단계).
-- 메시: Studio 안에서 EditableMesh 로 합치고 AssetService:CreateAssetAsync 로 그룹(597081155) 메시 에셋으로 올림.
--   묶음 키 WG_<투명도×100>_<floor(x/192)>_<floor(z/192)>, 값 = 메시ID@(기준점+메시 상자 가운데, 놓을 때 안 씀)#조각 수.
-- 실행: _G.WLM_STAGE = 1 (놓기, 원래 조각은 ServerStorage.Town2_WreckLights_Original 로 옮기고 각 조각에 ObjectValue OrigParent)
--       _G.WLM_STAGE = 0 (되돌리기: 합친 것 지우고 원래 조각을 OrigParent 로 되돌림)
local AS = game:GetService("AssetService")
local SS = game:GetService("ServerStorage")
local CHS = game:GetService("ChangeHistoryService")
local STAGE = _G.WLM_STAGE or 1
local CELL = 192
local PROPS = {
	[15] = { color = Color3.fromHex("82201a"), t = 0.15 },
	[20] = { color = Color3.fromHex("cdc8b4"), t = 0.20 },
}
local DATA = [[
WG_15_-1_-11=73967457673966@-26.841,109.843,-2073.668#2
WG_15_-1_-5=87584309212002@-15.679,5.054,-829.529#2
WG_15_-1_-6=79535481852576@-72.849,5.636,-1055.869#2
WG_15_-1_-8=84777719643107@-87.736,38.829,-1445.884#12
WG_15_-1_-9=106727258400919@-133.045,50.940,-1546.516#4
WG_15_-2_-7=122397188136198@-356.283,5.615,-1199.489#4
WG_15_-2_-8=102094635750013@-307.532,39.420,-1466.714#19
WG_15_-2_-9=117243996229993@-292.410,50.541,-1544.888#3
WG_15_-3_-5=103561106218818@-442.102,5.909,-816.631#4
WG_15_-3_-6=83927508131806@-494.736,6.053,-1124.294#6
WG_15_-3_-7=128964002508973@-472.498,5.666,-1260.916#15
WG_15_-3_-8=119399944026454@-436.287,17.475,-1445.762#16
WG_15_-3_-9=115331722446535@-405.204,72.688,-1548.702#1
WG_15_0_-11=82092765987702@123.396,109.080,-2077.188#5
WG_15_0_-12=132220472754579@125.051,109.258,-2133.509#5
WG_15_0_-5=90789166041089@13.291,5.472,-815.727#2
WG_15_0_-6=137913360846851@83.724,5.456,-1061.766#3
WG_15_0_-8=77242392455350@107.303,39.622,-1454.554#17
WG_15_0_-9=102859113538620@109.963,51.823,-1545.300#2
WG_15_1_-11=96846100348406@289.702,109.422,-2080.748#6
WG_15_1_-12=103373603666707@255.845,108.795,-2132.877#3
WG_15_1_-6=71598770154640@299.070,25.622,-1138.855#7
WG_15_1_-7=72422446119762@287.158,8.358,-1170.417#5
WG_15_1_-8=84315779852202@327.512,30.079,-1528.156#1
WG_15_1_-9=134146390385833@296.519,51.360,-1544.982#9
WG_15_2_-11=113782974536777@484.122,109.303,-2078.220#8
WG_15_2_-12=137161479911484@537.239,109.461,-2121.287#2
WG_15_2_-5=111176165412076@444.975,6.239,-859.171#7
WG_15_2_-6=95787700987784@444.628,5.803,-1061.680#9
WG_15_2_-7=132902847283860@484.115,25.250,-1204.612#10
WG_15_2_-8=89615664598229@488.031,38.763,-1443.286#14
WG_15_2_-9=102647179802384@458.593,52.014,-1544.917#4
WG_15_3_-11=123788560585617@669.769,109.295,-2082.285#7
WG_15_3_-12=113502363731274@652.908,109.422,-2146.563#3
WG_15_3_-7=83246778394708@677.328,25.372,-1250.457#9
WG_15_3_-8=129145941585376@671.136,38.848,-1450.678#18
WG_15_3_-9=126878765639573@643.657,51.866,-1541.625#2
WG_15_4_-10=128100138735959@844.223,96.213,-1826.393#4
WG_15_4_-11=124040330339094@852.950,108.324,-2015.762#5
WG_15_4_-6=115263668087801@813.933,25.323,-1057.941#6
WG_15_4_-7=110865298297059@820.219,32.463,-1253.639#7
WG_15_4_-8=122143533760594@812.297,51.874,-1445.463#6
WG_15_4_-9=113891962778593@812.981,54.234,-1592.253#4
WG_20_-1_-11=108223617386476@-25.864,108.190,-2069.383#2
WG_20_-1_-5=84518090777926@-9.117,3.437,-841.722#3
WG_20_-1_-6=123131396157418@-62.108,3.901,-1072.483#3
WG_20_-1_-8=80611843581163@-86.155,37.515,-1444.653#12
WG_20_-1_-9=82854161012892@-123.284,49.624,-1547.773#5
WG_20_-2_-7=108323147212067@-339.689,4.308,-1199.934#4
WG_20_-2_-8=92231962114110@-294.845,37.980,-1452.087#17
WG_20_-2_-9=97817799124365@-370.485,71.296,-1548.607#1
WG_20_-3_-5=115487063486047@-441.467,4.387,-808.810#4
WG_20_-3_-6=112437506163395@-515.734,9.361,-1123.076#6
WG_20_-3_-7=128938858502564@-470.153,4.958,-1254.961#13
WG_20_-3_-8=71730215353325@-439.069,15.720,-1431.815#19
WG_20_-3_-9=103631408609919@-415.243,49.914,-1544.479#3
WG_20_0_-11=93934318518616@108.779,107.784,-2072.250#5
WG_20_0_-12=105643519611034@125.305,107.735,-2132.286#5
WG_20_0_-5=89415845075651@7.894,4.047,-823.637#1
WG_20_0_-6=92195377626721@78.294,3.421,-1056.231#2
WG_20_0_-7=87270807483502@188.039,10.457,-1163.098#1
WG_20_0_-8=102908600616797@108.440,37.902,-1455.783#16
WG_20_0_-9=129455087240258@138.220,49.750,-1546.214#4
WG_20_1_-11=83551938105049@278.146,107.702,-2078.634#5
WG_20_1_-12=130513787183181@255.435,107.428,-2132.941#3
WG_20_1_-6=72087825516068@305.259,24.060,-1135.687#5
WG_20_1_-7=99947624746333@322.153,23.713,-1176.018#7
WG_20_1_-8=128685124094551@301.222,28.397,-1526.890#1
WG_20_1_-9=96768530761302@277.702,49.820,-1545.472#8
WG_20_2_-11=109109014491416@484.823,107.784,-2077.842#9
WG_20_2_-12=77724167619436@541.262,107.763,-2145.665#2
WG_20_2_-5=139856197745304@438.152,4.614,-871.637#8
WG_20_2_-6=129278540180207@437.364,3.961,-1063.921#8
WG_20_2_-7=91102258118610@475.550,23.817,-1215.903#8
WG_20_2_-8=87794576819296@491.978,37.371,-1451.113#14
WG_20_2_-9=106660308039479@447.474,49.947,-1545.261#4
WG_20_3_-11=124346789288878@661.514,107.742,-2081.773#6
WG_20_3_-12=121739397939748@655.023,107.702,-2120.246#3
WG_20_3_-7=87248665373447@656.394,23.652,-1176.874#9
WG_20_3_-8=109825004263342@669.080,37.427,-1444.975#16
WG_20_3_-9=107257698360869@642.675,50.073,-1548.688#2
WG_20_4_-10=77808528394561@839.464,93.619,-1810.991#4
WG_20_4_-11=112903592763130@827.128,107.955,-2028.505#6
WG_20_4_-5=122837623570109@826.494,43.389,-945.841#1
WG_20_4_-6=88217401590193@819.060,23.875,-1072.610#5
WG_20_4_-7=102169040807910@818.076,30.459,-1248.251#8
WG_20_4_-8=77576553681535@815.450,37.767,-1454.690#8
WG_20_4_-9=119103967724487@815.574,54.259,-1606.731#4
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
	local store = SS:FindFirstChild("Town2_WreckLights_Original")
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
	local m = workspace:FindFirstChild("Town2_WreckLights_Merged")
	if m then
		m:Destroy()
	end
	CHS:SetWaypoint("Town2 wreck lights unmerged")
	return ("되돌림 %d"):format(back)
end

if workspace:FindFirstChild("Town2_WreckLights_Merged") then
	return "이미 있음 (먼저 _G.WLM_STAGE=0)"
end
-- 조각 수 맞는지 먼저 확인
local want = {}
for line in DATA:gmatch("[^\n]+") do
	local key, id, x, y, z, n = line:match("^(%S+)=(%d+)@([%-%d%.]+),([%-%d%.]+),([%-%d%.]+)#(%d+)$")
	want[key] = { id = tonumber(id), pos = Vector3.new(tonumber(x), tonumber(y), tonumber(z)), n = tonumber(n), parts = {} }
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
folder.Name = "Town2_WreckLights_Merged"
local store = SS:FindFirstChild("Town2_WreckLights_Original") or Instance.new("Folder")
store.Name = "Town2_WreckLights_Original"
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
	-- (DATA 의 @좌표 = 기준점 + 메시 상자 가운데 — 이걸 쓰면 상자 가운데만큼 어긋남, 2026-12-22 확인)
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
CHS:SetWaypoint("Town2 wreck lights merged")
return ("합친 것 %d, 옮긴 조각 %d"):format(made, #list)

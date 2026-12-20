-- 언덕길 흰 가장자리 선 + 서쪽 고가 외팔 칸 차선 (마을 place 82342558870429, 2026-12-21, 사용자 "차선 그려줘")
--  · 언덕길: 가장자리에서 1.5 안쪽 양쪽 (굽이의 town2_hill_curve 흰 선 끝 → L2 흰 선 시작 x −40). 고가 입구 (x −557.3..−522.7) 는 비우고 고가 흰 선과 만남
--  · 고가: L1 고가와 같은 배치 — 가운데 x −540 에서 노란 실선 ±1.5, 흰 점선 ±9.2 (11 길이, 20 간격), 흰 실선 ±17.3, 끊긴 끝까지
--  · 새 조각만 만듦 (Workspace.Town2_HillLines). HT(town2_hill_top) 의 이음판이 있어야 함
-- _G.HL_STAGE : 0 지우기 / 1 그리기 / 2 검사
assert(game.PlaceId == 82342558870429, "마을 place 가 아님")
local STAGE = _G.HL_STAGE or 1
local WS = workspace
local HILL, OW, HT = WS.Town2_HillRoad, WS.Town2_OverpassWest, WS:FindFirstChild("Town2_HillTop")
local NAME = "Town2_HillLines"
local V2, V3 = Vector2.new, Vector3.new
local OUT = {}
local function log(s) table.insert(OUT, s) end
assert(HT, "Town2_HillTop 먼저 (HT 1)")
local ry = RaycastParams.new(); ry.FilterType = Enum.RaycastFilterType.Include
local inc = { HILL["차도"], HT, WS.Town2_Blockout["길"] }
for _, p in OW["외팔 칸"]:GetChildren() do if p.Name == "윗판" then table.insert(inc, p) end end   -- 바닥 판만 (분리대·철근 빼고)
ry.FilterDescendantsInstances = inc
local rng = Random.new(31)

local function build()
	local root = Instance.new("Folder"); root.Name = NAME; root.Parent = WS
	local tp, seen = { W = {}, Y = {}, D = {} }, {}
	for _, p in WS.Town2_Props.RoadPaint:GetDescendants() do
		local sa = p:IsA("MeshPart") and p:FindFirstChildWhichIsA("SurfaceAppearance")
		if sa then
			local yel = sa.Color.B < 0.4
			local k = p.Name:find("Dash10") and (not yel and "D") or (p.Name:find("Mid") or p.Name:find("End")) and (yel and "Y" or "W")
			if k and not seen[k .. p.Name] then seen[k .. p.Name] = true; table.insert(tp[k], p) end
		end
	end
	for _, l in tp do table.sort(l, function(a, b) return a.Name < b.Name end); assert(#l > 3, "본보기 없음") end
	local lastY, n, miss = 24.6, 0, 0
	local function roadY(q)
		local h = WS:Raycast(V3(q.X, lastY + 6, q.Y), V3(0, -12, 0), ry)
		if h then lastY = h.Position.Y end
		return h and h.Position.Y
	end
	local function piece(kind, a, b, w, name)
		local ya, yb = roadY(a), roadY(b)
		if not (ya and yb) then miss += 1; return end
		n += 1
		local up, side = 0, (b - a).Unit; side = V2(-side.Y, side.X)
		for k = 0, 16 do for _, e in { -0.45, 0, 0.45 } do
			local y = roadY(a:Lerp(b, k / 16) + side * w * e); if y then up = math.max(up, y - (ya + (yb - ya) * k / 16)) end
		end end
		lastY = yb
		local lift = 0.014 + (n % 2) * 0.002 + math.min(up, 0.15)
		local A, B = V3(a.X, ya + lift, a.Y), V3(b.X, yb + lift, b.Y)
		local q = tp[kind][rng:NextInteger(1, #tp[kind])]:Clone()
		q.Size = V3(w, q.Size.Y, (B - A).Magnitude * (kind == "D" and 1 or 1.05))
		q.Transparency = kind ~= "D" and n % 11 == 5 and 0.7 or rng:NextNumber(0.2, 0.48)
		q.CFrame = CFrame.lookAt((A + B) / 2, B) * CFrame.Angles(0, rng:NextInteger(0, 1) * math.pi, 0)
		q.Name = name; q.Parent = root
	end
	-- 중심선 점 목록에서 양쪽 off(점) 만큼 벗어난 선. sides: +1 = 가는 방향 오른쪽(x→z)
	local function edges(P, seg, sides, off)
		local acc = { 0 }
		for i = 2, #P do acc[i] = acc[i - 1] + (P[i] - P[i - 1]).Magnitude end
		local L = acc[#P]
		local function at(v)
			for i = 2, #P do if v <= acc[i] + 1e-6 and acc[i] > acc[i - 1] then return P[i - 1]:Lerp(P[i], (v - acc[i - 1]) / (acc[i] - acc[i - 1])) end end
			return P[#P]
		end
		local function nrm(v) local d = (at(math.min(L, v + 0.3)) - at(math.max(0, v - 0.3))).Unit; return V2(-d.Y, d.X) end
		local k = math.max(1, math.round(L / seg)); local y0 = lastY
		for _, sd in sides do
			lastY = y0
			for i = 1, k do
				local s0, s1 = L * (i - 1) / k, L * i / k; local a, b = at(s0), at(s1)
				piece("W", a + nrm(s0) * sd * off(a), b + nrm(s1) * sd * off(b), 0.9, "흰 선")
			end
		end
	end
	local function off(p) return p.Y < -2070 and p.X > -160 and 8.5 + 6 * math.clamp((p.X + 160) / 60, 0, 1) or 8.5 end
	local both = { 1, -1 }
	local cur = V2(-533.8, -1566)
	local function L(x, z, sides) local b = V2(x, z); edges({ cur, b }, 11.8, sides or both, off); cur = b end
	local function A(cx, cz, deg)
		local c = V2(cx, cz); local d = cur - c; local a0, P = math.atan2(d.Y, d.X), {}
		for i = 0, 48 do local a = a0 + math.rad(deg) * i / 48; table.insert(P, c + V2(math.cos(a), math.sin(a)) * d.Magnitude) end
		edges(P, 3, both, off); cur = P[#P]
	end
	L(-541, -1566, { 1 })                                          -- 북쪽 선은 굽이 쪽 끝 조각이 여기까지 옴
	L(-640, -1566); A(-640, -1586, 90); L(-660, -1736); A(-680, -1736, -90)
	L(-860, -1756); A(-860, -1776, 180); L(-740, -1796); A(-740, -1816, -180)
	L(-860, -1836); A(-860, -1856, 180); L(-740, -1876); A(-740, -1896, -90); A(-700, -1896, 90)
	L(-557.3, -1916); L(-522.7, -1916, { -1 })                     -- 고가 입구: 그쪽 선만 비움
	L(-334, -1916); A(-334, -1936, -90); L(-314, -2060); A(-294, -2060, 90)
	L(-160, -2080); L(-100, -2080); L(-40, -2080)
	local nHill = n
	-- 고가 외팔 칸
	local ends = {}                                                -- x 에서 바닥이 끝나는 z
	local function deckEnd(x)
		local e; for z = -1870, -1845, 0.1 do lastY = 101.4; if WS:Raycast(V3(x, 106, z), V3(0, -8, 0), ry) then e = z end end
		return e - 0.15
	end
	local function solid(kind, x, w, z0)
		local e = deckEnd(x); lastY = 104.6
		piece(kind, V2(x, z0), V2(x, -1901.5), w, kind == "Y" and "노란 선" or "흰 선")
		local k = math.round((e + 1901.5) / 12)
		for i = 1, k do piece(kind, V2(x, -1901.5 + (e + 1901.5) * (i - 1) / k), V2(x, -1901.5 + (e + 1901.5) * i / k), w, kind == "Y" and "노란 선" or "흰 선") end
	end
	for _, d in { -17.3, 17.3 } do solid("W", -540 + d, 0.84, -1907.5) end
	for _, d in { -1.5, 1.5 } do solid("Y", -540 + d, 0.67, -1904.8) end
	for _, d in { -9.2, 9.2 } do
		local e = deckEnd(-540 + d); lastY = 104.6
		for z = -1901, e, 20 do local z1 = math.min(z + 11, e); if z1 - z > 3 then piece("D", V2(-540 + d, z), V2(-540 + d, z1), 0.84, "흰 점선") end end
	end
	log(string.format("그림: 언덕길 흰 선 %d, 고가 %d, 바닥 못 찾음 %d, 끝 (%.0f,%.0f)", nHill, n - nHill, miss, cur.X, cur.Y))
end

local function check()
	local root = WS:FindFirstChild(NAME); if not root then log("없음"); return end
	local bad, hi, ex = 0, 0, {}
	for _, p in root:GetChildren() do for k = -8, 8 do for _, w in { -0.42, 0.42 } do
		local q = p.CFrame * V3(p.Size.X * w, 0, p.Size.Z * k / 17); local r = WS:Raycast(q + V3(0, 3, 0), V3(0, -6, 0), ry)
		local d = r and q.Y - r.Position.Y; if d then hi = math.max(hi, d) end
		if not d or d < 0.002 or d > 0.2 then bad += 1; if #ex < 10 then table.insert(ex, string.format("%s(%.1f,%.1f,%.1f %s)", p.Name, q.X, q.Y, q.Z, d and string.format("%.2f", d) or "없음")) end end
	end end end
	-- 연석·벽·방호벽에 걸침
	local op = OverlapParams.new(); op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { HILL["가장자리"], WS.Town2_HillCurve.Curb, HT }
	local ov = 0
	for _, p in root:GetChildren() do for _, q in WS:GetPartBoundsInBox(p.CFrame * CFrame.new(0, 0.15, 0), V3(p.Size.X, 0.1, p.Size.Z), op) do if q.Name ~= "고가 이음판" then ov += 1; if ov < 6 then table.insert(ex, q.Name .. tostring(q.Position)) end end end end
	log(string.format("선 %d: 길 밖·묻힘·뜸 %d, 가장 높은 곳 %.3f, 연석·벽에 걸침 %d %s", #root:GetChildren(), bad, hi, ov, table.concat(ex, " ")))
end

if STAGE == 0 or STAGE == 1 then local f = WS:FindFirstChild(NAME); if f then f:Destroy(); log("지움") end end
if STAGE == 1 then build() elseif STAGE == 2 then check() end
return table.concat(OUT, "\n")

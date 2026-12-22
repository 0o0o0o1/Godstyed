--!nonstrict
-- Town2 트럭 도착 장면의 길·속도·카메라 (화면 확인용으로 따로 뺌: Edit 에서도 require 해서 어느 순간이든 세워 볼 수 있음).
-- 길: 큰길 서쪽 끝(-780, -1139) → 20중 추돌 옆 빈 차로 → 가운데 로터리를 북쪽으로 돌아 → 군 대피소 쪽을 보고 정지 (2026-12-22, 추돌 더미가 남쪽을 막아 북쪽으로 돎)
local Path = {}

local P = { { -780, -1139 }, { -700, -1139 }, { -600, -1139 }, { -500, -1139.5 }, { -400, -1140.5 }, { -300, -1141 }, { -235, -1145 }, { -170, -1159 }, { -114, -1179 }, { -76, -1198 }, { -38, -1217 }, { 0, -1221 }, { 36, -1210 }, { 58, -1188 }, { 66, -1160 }, { 67, -1130 } }
Path.WHEEL_RADIUS = 2.95
Path.STOP_BEFORE_END = 12
Path.CRUISE, Path.CURVE = 64, 42 -- 곧은 길 / 로터리 속도 (스터드/초)
Path.BRAKE = 15 -- 멈출 때 줄어드는 세기
Path.HOLD = 1.8 -- 멈춘 뒤 보여 주는 시간
Path.CUT_2, Path.CUT_3, Path.CUT_4 = 3.9, 8.2, 12.6

local pts, len = {}, { 0 }
for i = 1, #P - 1 do
	local a, b, c, d = P[math.max(1, i - 1)], P[i], P[i + 1], P[math.min(#P, i + 2)]
	for k = 0, 15 do
		local t = k / 16
		local function f(p0, p1, p2, p3)
			return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t)
		end
		table.insert(pts, Vector3.new(f(a[1], b[1], c[1], d[1]), 0, f(a[2], b[2], c[2], d[2])))
	end
end
table.insert(pts, Vector3.new(P[#P][1], 0, P[#P][2]))
for i = 2, #pts do
	len[i] = len[i - 1] + (pts[i] - pts[i - 1]).Magnitude
end
local total = len[#len]

-- 길 위 거리 s 의 자리 (끝을 넘으면 곧게 이어 감)
local function at(s: number): Vector3
	if s <= 0 then
		return pts[1] + (pts[1] - pts[2]).Unit * -s
	elseif s >= total then
		return pts[#pts] + (pts[#pts] - pts[#pts - 1]).Unit * (s - total)
	end
	local lo, hi = 1, #len
	while hi - lo > 1 do
		local m = (lo + hi) // 2
		if len[m] <= s then
			lo = m
		else
			hi = m
		end
	end
	return pts[lo]:Lerp(pts[hi], (s - len[lo]) / (len[hi] - len[lo]))
end

-- 시간 → 거리·속도 표 (1/60초). 로터리 앞에서 속도를 줄이고 끝에서 고르게 멈춤
local START, STOP = 12, total - Path.STOP_BEFORE_END
local S, V = { START }, { Path.CRUISE }
while S[#S] < STOP - 0.02 and #S < 60 * 40 do
	local s, v = S[#S], V[#V]
	local want = if s < 592 then Path.CRUISE else Path.CURVE
	want = math.min(want, math.sqrt(math.max(0.02, 2 * Path.BRAKE * (STOP - s))))
	v += math.clamp(want - v, -Path.BRAKE * 1.02 / 60, 10 / 60)
	table.insert(S, math.min(STOP, s + math.max(v, 0.15) / 60))
	table.insert(V, v)
end
Path.STOP_AT = (#S - 1) / 60
Path.TOTAL = Path.STOP_AT + Path.HOLD

local function sample(t: number): (number, number)
	local i = math.clamp(t, 0, Path.STOP_AT) * 60 + 1
	local a = math.min(math.floor(i), #S)
	local b = math.min(a + 1, #S)
	return S[a] + (S[b] - S[a]) * (i - a), if t >= Path.STOP_AT then 0 else V[a]
end

-- 바닥 높이: 큰길 0.6, 로터리 보도 고리 1.1, 로터리 안 0.7 (걸침은 부드럽게)
local function groundY(p: Vector3): number
	local r = (p - Vector3.new(0, 0, -1160)).Magnitude
	if r > 124 then
		return 0.6
	elseif r > 117 then
		return 0.6 + 0.5 * (124 - r) / 7
	elseif r > 101 then
		return 1.1
	elseif r > 95 then
		return 0.7 + 0.4 * (r - 95) / 6
	end
	return 0.7
end

-- 트럭 자세: 땅에 닿은 가운데 CFrame (−Z 가 앞), 거리, 속도
function Path.truck(t: number): (CFrame, number, number)
	local s, v = sample(t)
	local f, r = at(s + 9), at(s - 9)
	f += Vector3.new(0, groundY(f), 0)
	r += Vector3.new(0, groundY(r), 0)
	local cf = CFrame.lookAt((f + r) / 2, (f + r) / 2 + (f - r))
	-- 몸체 흔들림: 달릴 때 잔떨림, 굽은 길에서 바깥으로 기움, 멈출 때 앞으로 숙였다 돌아옴
	local turn = (at(s + 14) - at(s)).Unit:Cross((at(s) - at(s - 14)).Unit).Y
	local shake = math.min(v / 50, 1)
	local pitch = 0.006 * shake * math.noise(s / 9, 3.1) * 2
	local left = Path.STOP_AT - t
	if left > 0 and left < 2.2 then
		pitch -= 0.028 * math.min(1, (2.2 - left) / 0.5)
	elseif left <= 0 then
		pitch -= 0.028 * math.max(0, 1 + left / 0.35) - 0.012 * math.sin(math.clamp(-left / 0.6, 0, 1) * math.pi)
	end
	return cf * CFrame.new(0, 0.07 * shake * math.noise(s / 6, 7.7), 0) * CFrame.Angles(pitch, 0, turn * v * 0.0032 + 0.008 * shake * math.noise(s / 11, 1.3)), s, v
end

local function smooth(a: number): number
	a = math.clamp(a, 0, 1)
	return a * a * (3 - 2 * a)
end

-- 카메라: 자리, 보는 각도
function Path.camera(t: number, truck: CFrame): (CFrame, number)
	local ground = truck.Position
	if t < Path.CUT_2 then
		-- 1: 20중 추돌 옆 길가 낮은 자리, 먼지 속에서 다가와 바로 앞을 스쳐 지나가는 트럭
		local k = t / Path.CUT_2
		local pos = Vector3.new(-560, 3.6 + 0.9 * k, -1127)
		return CFrame.lookAt(pos, ground + Vector3.new(0, 5.5, -3 * (1 - k)) + truck.LookVector * 6), 40 + 16 * smooth((k - 0.45) / 0.55)
	elseif t < Path.CUT_3 then
		-- 2: 뒤 위에서 따라가며 로터리와 도시를 보여 줌 (방향은 조금 늦게 따라옴)
		local s = sample(t)
		local dir = (at(s - 2) - at(s - 34)).Unit
		local right = dir:Cross(Vector3.yAxis)
		local k = smooth((t - Path.CUT_2) / (Path.CUT_3 - Path.CUT_2))
		local pos = ground - dir * (40 - 4 * k) + right * (-11 + 7 * k) + Vector3.new(0, 14 + 7 * k, 0)
		return CFrame.lookAt(pos, ground + dir * 26 + Vector3.new(0, 7, 0)), 68
	elseif t < Path.CUT_4 then
		-- 3: 로터리 동북쪽 보도 낮은 자리에서, 시계탑 옆으로 다가오는 트럭 (2026-12-23 시계탑이 서서 섬 가운데에서 옮김)
		local k = smooth((t - Path.CUT_3) / (Path.CUT_4 - Path.CUT_3))
		local pos = Vector3.new(94 - 5 * k, 4.6 + 0.8 * k, -1203 + 2 * k)
		local aim = (ground + Vector3.new(0, 7, 0)):Lerp(Vector3.new(0, 24, -1160), 0.42 - 0.08 * k)
		return CFrame.lookAt(pos, aim), 38 + 8 * k
	end
	-- 4: 군 대피소 쪽 길가에서 로터리를 돌아 들어와 멈추는 트럭 (멀 때는 당겨 찍고 다가오면 넓힘)
	local k = smooth((t - Path.CUT_4) / (Path.STOP_AT + 0.6 - Path.CUT_4))
	local late = math.max(0, t - Path.STOP_AT)
	local pos = Vector3.new(86 - 4 * k, 4.4 + 1.6 * k, -1094 - 5 * k - math.min(late, 12) * 0.35) + Vector3.new(0, 0.25 * math.sin(t * 0.7), 0)
	local aim = ground + Vector3.new(0, 6 + 1.5 * k, 0) + truck.LookVector * 4
	return CFrame.lookAt(pos, aim), math.clamp(math.deg(2 * math.atan(17 / (aim - pos).Magnitude)), 22, 52)
end

-- 미리 받기 순서를 정할 때 보는 자리들 (x, z): 카메라 세 자리와 길
Path.FOCUS = { { -560, -1135 }, { -640, -1160 }, { -340, -1150 }, { -160, -1161 }, { 90, -1202 }, { -40, -1217 }, { 84, -1097 }, { 67, -1150 } }
Path.STREAM = { Vector3.new(-600, 5, -1141), Vector3.new(-200, 5, -1155), Vector3.new(0, 5, -1220), Vector3.new(60, 5, -1130) }

-- 첫 컷 둘레 길 위 물건(폐차·가로등…) 수. 서버(다 있음)와 클라이언트(들어온 만큼)가 같은 방법으로 셈. CanQuery 가 꺼진 폐차가 있어 공간 질의는 안 씀
function Path.countNear(center: Vector3): number
	local props = workspace:FindFirstChild("Town2_Props")
	local root = props and (props:FindFirstChild("LodCells") or props:FindFirstChild("Wrecks"))
	local n = 0
	for _, d in root and root:GetDescendants() or {} do
		if d:IsA("BasePart") and (d.Position - center).Magnitude < 200 then
			n += 1
		end
	end
	return n
end

return Path

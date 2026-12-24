-- 빈 맵(Baseplate, 저장 안 한 place)의 편집 모드에서 execute_luau 로 한 번: 게시된 진짜 코드 묶음에서 공용 도구만 꺼내고, 올려 둔 폭발 모듈을 넣고, 조명을 마을 플레이 때 값으로.
-- 마을 place 에는 절대 돌리지 않는다. 고친 모듈만 다시 받을 때도 이걸 다시 돌리면 됨 (플레이는 멈추고).
assert(game.PlaceId == 0, "빈 맵에서만")
local IS = game:GetService("InsertService")
local RS, SPS, L = game.ReplicatedStorage, game.StarterPlayer.StarterPlayerScripts, game.Lighting
for _, x in { RS:FindFirstChild("Shared") or false, SPS:FindFirstChild("SkillController") or false, SPS:FindFirstChild("Run") or false } do if x then x:Destroy() end end
local sh, ct, b = IS:LoadAsset(135710242377375), IS:LoadAsset(80045793841419), IS:LoadAsset(107260175619525) -- Shared, Controllers, 폭발 묶음(upload.py)
local function F(n, p) local f = Instance.new("Folder") f.Name = n f.Parent = p return f end
local util, sc = sh:FindFirstChild("Util", true), ct:FindFirstChild("SkillController", true)
local U = F("Util", F("Shared", RS)) util.GameClock:Clone().Parent = U util.CameraShake:Clone().Parent = U
local S = F("SkillController", SPS) sc.VfxKit:Clone().Parent = S sc.RotationLock:Clone().Parent = S
local V, mods = F("Vfx", S), {}
for _, p in string.split(b:FindFirstChildWhichIsA("StringValue", true).Value, "--@@@") do
	local n, body = p:match("^(%w+)\n(.*)$")
	if n then local m = Instance.new("ModuleScript") m.Name, m.Source = n, body mods[n] = m end
end
-- 한 화면에 드는 계산 시간 재기 (_G.PF)
local s = mods.FrostBurst.Source
s = s:gsub("ctx:step%(life, function%(clock%)", "local PF = { n = 0, sum = 0, max = 0 } _G.PF = PF local function timed(fn) return function(c) local a = tick() fn(c) local e = (tick() - a) * 1000 PF.n += 1 PF.sum += e PF.max = math.max(PF.max, e) end end ctx:step(life, timed(function(clock)", 1)
s = s:gsub("\t\t\tgive%(rig%)\n\t\tend\n\tend%)", "\t\t\tgive(rig)\n\t\tend\n\tend))", 1)
mods.FrostBurst.Source = s
mods.Data.Parent = mods.FrostBurst mods.Preview.Parent = mods.FrostBurst mods.FrostBurst.Parent = V
local run = Instance.new("LocalScript") run.Name = "Run" run.Source = 'require(script.Parent:WaitForChild("SkillController").Vfx.FrostBurst)' run.Parent = SPS
sh:Destroy() ct:Destroy() b:Destroy()

for _, c in L:GetChildren() do if not c:IsA("Sky") then c:Destroy() end end
L.Brightness, L.ExposureCompensation, L.EnvironmentDiffuseScale, L.EnvironmentSpecularScale, L.ShadowSoftness = 2.6, 0.1, 0.35, 0.4, 0.35
L.Ambient, L.OutdoorAmbient, L.ColorShift_Top = Color3.fromRGB(34, 30, 26), Color3.fromRGB(122, 106, 86), Color3.fromRGB(255, 212, 160)
local function N(c, p) local x = Instance.new(c) for k, v in p do x[k] = v end x.Parent = L end
N("Atmosphere", { Density = 0.42, Offset = 0, Haze = 3, Glare = 0, Color = Color3.fromRGB(150, 128, 100), Decay = Color3.fromRGB(120, 92, 64) })
N("ColorCorrectionEffect", { Saturation = -0.12, Contrast = 0.1, TintColor = Color3.fromRGB(255, 238, 210) })
N("BloomEffect", { Intensity = 0.7, Size = 30, Threshold = 1.6 })
local base = workspace:FindFirstChild("Baseplate")
if base then base.Material, base.Color = Enum.Material.Concrete, Color3.fromRGB(112, 102, 90) for _, c in base:GetChildren() do if c:IsA("Texture") then c:Destroy() end end end
local sp = workspace:FindFirstChildWhichIsA("SpawnLocation") if sp then sp.Transparency = 1 for _, d in sp:GetChildren() do d:Destroy() end end
-- 견본의 길과 같은지
local FB, D, worst = require(mods.FrostBurst), require(mods.Data), 0
for _, d in D do for _, c in d.check do worst = math.max(worst, (FB.pathAt(d.fly[c[1] + 1], c[2]) - Vector3.new(c[3], c[4], c[5])).Magnitude) end end
return "길 오차 " .. worst .. ", 코드 " .. tostring(select(2, loadstring(s)) or "정상")

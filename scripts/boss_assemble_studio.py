# 공장 보스 등장 "고철이 모여 조립" 코드(scripts/packages/Controllers/Assemble/*.lua)를 한 묶음으로 올림.
#   python scripts/boss_assemble_studio.py   → 모델 ID 출력
# Studio 편집 모드에서: loadstring(<그 모델의 StringValue>.Value)()("install") 하면
#   BossEventController 아래 Assemble(+Body Fx Stage Scrap) 을 만들거나 Source 를 갱신한다. ("check" = 문법만)
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts/packages/Controllers/Assemble")
db = json.load(open(os.path.join(ROOT, "exports/texture_ids.json"), encoding="utf-8"))
t, model = db["CraneScrap"]["Scrap"], db["_models"]["CraneScrap"]
out = ["local SRC = {}"]
for n in ("Assemble", "Body", "Fx", "Stage"):
    s = open(os.path.join(SRC, n + ".lua"), encoding="utf-8").read()
    assert "]====]" not in s
    out.append("SRC.%s = [====[\n%s]====]" % (n, s))
out.append("local TEX = { ColorMap = %s, NormalMap = %s, RoughnessMap = %s, MetalnessMap = %s }\nlocal MODEL = %s" % (t["Color"], t["Normal"], t["Roughness"], t["Metalness"], model))
out.append(r'''
return function(mode)
	local bad = {}
	for n, s in SRC do
		local f, e = loadstring(s, n)
		if not f then table.insert(bad, e) end
	end
	if #bad > 0 or mode == "check" then
		return if #bad > 0 then table.concat(bad, "\n") else "문법 정상"
	end
	local host = game.StarterPlayer.StarterPlayerScripts.Controllers.BossEventController
	local main = host:FindFirstChild("Assemble")
	if not main then
		main = Instance.new("ModuleScript")
		main.Name = "Assemble"
	end
	main.Source = SRC.Assemble .. "\n"
	for _, n in { "Body", "Fx", "Stage" } do
		local c = main:FindFirstChild(n)
		if not c then
			c = Instance.new("ModuleScript")
			c.Name = n
			c.Parent = main
		end
		c.Source = SRC[n] .. "\n"
	end
	local count = 0
	if not main:FindFirstChild("Scrap") or mode == "scrap" then
		if main:FindFirstChild("Scrap") then main.Scrap:Destroy() end
		local got = game:GetService("InsertService"):LoadAsset(MODEL)
		local f = Instance.new("Folder")
		f.Name = "Scrap"
		for _, p in got:GetDescendants() do
			if p:IsA("MeshPart") then
				local q = p:Clone()
				q:ClearAllChildren()
				q.Size, q.TextureID = q.MeshSize, ""
				q.Anchored, q.CanCollide, q.CanQuery, q.CanTouch, q.Massless = true, false, false, false, true
				q.Color, q.Material = Color3.fromRGB(84, 54, 38), Enum.Material.CorrodedMetal
				q.CFrame = CFrame.identity
				local s = Instance.new("SurfaceAppearance")
				for k, id in TEX do s[k] = "rbxassetid://" .. id end
				s.Parent = q
				q.Parent = f
				count += 1
			end
		end
		f.Parent = main
		got:Destroy()
	end
	-- 그림을 미리 받기 위한 보스 메쉬 사본 (화면에 안 나옴). 보스 모델을 바꾸면 다시 돌릴 것
	if main:FindFirstChild("Skin") then main.Skin:Destroy() end
	local skin = Instance.new("Folder")
	skin.Name = "Skin"
	for _, p in game.ServerStorage.Assets.Enemies.Foreman:GetChildren() do
		if p:IsA("MeshPart") and p.Name:find("__", 1, true) then
			local q = p:Clone()
			for _, d in q:GetChildren() do
				if not d:IsA("SurfaceAppearance") then d:Destroy() end
			end
			q.Anchored, q.CFrame = true, CFrame.identity
			q.Parent = skin
		end
	end
	skin.Parent = main
	main.Parent = host
	game:GetService("ChangeHistoryService"):SetWaypoint("Boss assemble " .. tostring(os.clock()))
	return ("넣음: 고철 %d, 글자 %d"):format(count, #main.Source)
end''')
p = os.path.join(ROOT, "exports", "boss_assemble_bundle.lua")
open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
sys.exit(subprocess.call([sys.executable, os.path.join(ROOT, "scripts/upload_luau.py"), "BossAssemble", p]))

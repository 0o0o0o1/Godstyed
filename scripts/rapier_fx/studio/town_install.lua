-- 마을 편집 모드에서 execute_luau 로: upload.py 로 올린 묶음을 받아 Controllers SkillController.Vfx.FrostBurst 와 그 아래(Data·Preview·Swarm)에 넣음.
--   글이 같은 모듈은 건드리지 않음. 끝에 빈 줄을 남기고 SetWaypoint → 패키지 수정 표시 (CLAUDE.md 규칙). 돌려주는 숫자는 checksum.py 와 견줌
--   먼저 마을 편집본이 마지막 커밋과 같은지 볼 것 (다른 사람이 고친 것을 덮지 않게): 아래 DRY = true 로 한 번 → python checksum.py HEAD
local DRY = false
local V = game.StarterPlayer.StarterPlayerScripts.Controllers.SkillController.Vfx
local function sum(s) s = s:gsub("%s+$", "") local h = 0 for i = 1, #s do h = (h * 31 + s:byte(i)) % 4294967291 if i % 200000 == 0 then task.wait() end end return #s .. " " .. string.format("%d", h) end
local out = {}
if not DRY then
	local b = game:GetService("InsertService"):LoadAsset(107260175619525)
	for _, p in string.split(b:FindFirstChildWhichIsA("StringValue", true).Value, "--@@@") do
		local n, body = p:match("^(%w+)\n(.*)$")
		if n then
			body = body:gsub("%s+$", "") .. "\n\n"
			local m = if n == "FrostBurst" then V:FindFirstChild(n) else V.FrostBurst:FindFirstChild(n)
			if not m then m = Instance.new("ModuleScript") m.Name = n m.Source = body m.Parent = V.FrostBurst table.insert(out, "새로 " .. n)
			elseif m.Source:gsub("%s+$", "") ~= body:gsub("%s+$", "") then m.Source = body table.insert(out, "고침 " .. n) end
			local ok, err = loadstring(body) if not ok then table.insert(out, "글 오류 " .. n .. " " .. tostring(err)) end
		end
	end
	b:Destroy()
	game:GetService("ChangeHistoryService"):SetWaypoint("FrostBurst swarm")
end
for _, m in { V.FrostBurst, V.FrostBurst.Data, V.FrostBurst.Preview, V.FrostBurst:FindFirstChild("Swarm") or false, game.ServerScriptService.Services.Skill.SwarmState, game.ServerScriptService.Services.Skill.Weapons.OneHanded, game.ReplicatedStorage.Shared.Data.Skills.OneHandedSkills } do
	if m then table.insert(out, m.Name .. " " .. sum(m.Source)) end
end
return table.concat(out, "\n")

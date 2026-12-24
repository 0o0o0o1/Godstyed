# 서리날개 2번 스킬 코드 다섯 개를 묶음 하나로 만들어 올림 → Studio 편집 모드에서 받아 한 번에 넣음 (긴 코드를 대화로 붙여 넣지 않으려고)
#   python scripts/rapier_fx/flurry_bundle.py   → exports/rapier_fx/flurry_install.lua 만들고 upload_luau.py 로 올림
# 넣는 쪽: 문법을 먼저 보고(하나라도 틀리면 아무것도 안 넣음), Source 끝에 "\n" 을 남기고 SetWaypoint (패키지 수정 표시)
import os, subprocess, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."); P = os.path.join(R, "scripts", "packages")
FILES = [("Shared/Skills_OneHandedSkills.lua", "ReplicatedStorage.Shared.Data.Skills.OneHandedSkills"), ("Services/Skill_SwarmState.lua", "ServerScriptService.Services.Skill.SwarmState"),
         ("Services/Skill_Weapons_OneHanded.lua", "ServerScriptService.Services.Skill.Weapons.OneHanded"), ("Controllers/Vfx_FrostFlurry.lua", "StarterPlayer.StarterPlayerScripts.Controllers.SkillController.Vfx.FrostFlurry"),
         ("Controllers/Vfx_FrostFlurry_Data.lua", "StarterPlayer.StarterPlayerScripts.Controllers.SkillController.Vfx.FrostFlurry.Data")]
def quote(s):
    k = 1
    while "]" + "=" * k + "]" in s: k += 1
    return "[" + "=" * k + "[\n" + s + "]" + "=" * k + "]"
o = ["local files = {"] + ['\t{ "%s", %s },' % (path, quote(open(os.path.join(P, f), encoding="utf-8").read().replace("\r\n", "\n"))) for f, path in FILES] + ["}", '''local out, bad = {}, false
for _, f in files do
	local ok, err = loadstring(f[2], f[1])
	if not ok then
		bad = true
		table.insert(out, "문법 틀림 " .. f[1] .. ": " .. tostring(err))
	end
end
if bad then
	return table.concat(out, "\\n")
end
for _, f in files do
	local at: any = game
	local names = string.split(f[1], ".")
	for i, name in names do
		local child = at:FindFirstChild(name)
		if not child then
			if i < #names then
				return "없음: " .. f[1]
			end
			child = Instance.new("ModuleScript")
			child.Name = name
			child.Parent = at
		end
		at = child
	end
	local want = f[2] .. "\\n"
	if at.Source ~= want then
		at.Source = want
		table.insert(out, "넣음 " .. names[#names] .. " " .. #want)
	else
		table.insert(out, "같음 " .. names[#names])
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Frostwing flurry")
return table.concat(out, "\\n")''']
p = os.path.join(R, "exports", "rapier_fx", "flurry_install.lua"); open(p, "w", encoding="utf-8", newline="\n").write("\n".join(o)); subprocess.run([sys.executable, os.path.join(R, "scripts", "upload_luau.py"), "FrostFlurryInstall", p], check=True)

-- 2번 스킬(빠르게 3번 + 강하게 1번) 소리 싱크 재기. 마을 플레이, Client 로 execute_luau 에 그대로 붙임. 2026-12-24
--   _G.fclear() 로 비우고 스킬을 쓴 뒤 _G.freport() = 소리마다: 튼 때 → 들리기 시작한 때 → 번쩍임이 그려진 장 (초, 스킬 신호가 온 때가 0)
--   찌르기: 번쩍임이 그려진 장에 파일의 몇 초 자리가 들리고 있었나(자리). 0.03 근처면 얼음이 돋는 순간과 맞음
--   깨짐·폭발: 들리기 시작한 때 - 번쩍임. 0 근처면 맞음 (한 장 = 0.017초)
local RS, RUN, SS = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("SoundService")
local P = game.Players.LocalPlayer
local NAME = {
	["116369366960420"] = "찌르기1", ["117094829115512"] = "찌르기2", ["111451430107983"] = "찌르기3", ["126489550012061"] = "깨짐", ["73384262854033"] = "깨짐(데이사이드)",
	["122896349011128"] = "폭발", ["102868160063796"] = "폭발", ["101256898705044"] = "두 번째", ["123753569648351"] = "타격음", ["70776261994777"] = "유리 톡",
}
local FLASH = "108287489283271"
local T0, log, live, lit = os.clock(), {}, {}, {}
local function now() return os.clock() - T0 end
local function note(kind, extra)
	local e = { kind = kind, t = now(), extra = extra }
	table.insert(log, e)
	return e
end
local function seen(d)
	if d:IsA("Sound") and not (d.Parent and d.Parent.Name == "SkillSounds") then
		local n = NAME[d.SoundId:match("%d+") or ""]
		if n then
			local e = note(n)
			e.where = if d.Parent == SS then "화면 전체" else "그 자리"
			table.insert(live, { s = d, e = e })
			task.defer(function() e.vol, e.speed, e.loaded = d.Volume, d.PlaybackSpeed, d.IsLoaded end)
		end
	end
end
if _G.fconns then for _, c in _G.fconns do c:Disconnect() end end
_G.fconns = {
	SS.DescendantAdded:Connect(seen), workspace.DescendantAdded:Connect(seen),
	RS.Remotes.SkillFx.OnClientEvent:Connect(function(id, _, p)
		if type(p) == "table" and p.phase then
			if p.phase == "flurry" then T0 = os.clock() table.clear(log) end
			note("신호 " .. p.phase, p.index)
		end
	end),
}
-- 이펙트는 RenderStepped 연결로 그려서, 그 뒤에 도는 PreAnimation 에서 봐야 같은 장으로 잡힘 (BindToRenderStep 은 먼저 돌아 한 장 늦게 잡힘)
table.insert(_G.fconns, RUN.PreAnimation:Connect(function()
	for i = #live, 1, -1 do
		local l = live[i]
		if not l.s.Parent then
			l.e.gone = now()
			table.remove(live, i)
		else
			local k = l.s.PlaybackLoudness
			if k > 0 and not l.e.heard then l.e.heard = now() end
			l.e.loud = math.max(l.e.loud or 0, k)
			l.e.pos = l.s.TimePosition
			l.e.last = l.s.Volume
		end
	end
	for _, f in workspace:GetChildren() do
		if (f.Name == "FrostFlurryRig" or f.Name == "FrostBurstRig") and f:FindFirstChild("Air") then
			local k = 0
			for _, b in f.Air:GetChildren() do
				if b:IsA("Beam") and b.Texture:find(FLASH, 1, true) then
					k += 1
					local on = b.Enabled
					if on and not lit[b] then
						local e = note("  번쩍임 " .. (if f.Name == "FrostBurstRig" then "폭발" elseif k <= 3 then "찌르기" .. k elseif k == 4 then "깨짐" else "겹" .. k))
						local at = {}
						for _, l in live do table.insert(at, l.e.kind .. " " .. string.format("%.3f", l.s.TimePosition)) end
						e.extra = "자리 " .. table.concat(at, ", ")
					end
					lit[b] = on
				end
			end
		end
	end
end))
_G.fclear = function() table.clear(log) T0 = os.clock() end
_G.freport = function()
	local out = {}
	for _, e in log do
		table.insert(out, string.format("%.3f %s%s%s", e.t, e.kind, if e.extra ~= nil then " " .. tostring(e.extra) else "",
			if e.vol then string.format(" | 들림 %s 크기 %d (볼륨 %.2f 빠르기 %.2f %s) 받음 %s%s", if e.heard then string.format("%.3f", e.heard) else "안 들림", e.loud or 0, e.vol, e.speed, e.where, tostring(e.loaded),
				if e.gone then string.format(" | 끝 %.3f (파일 %.2f초 자리, 볼륨 %.2f)", e.gone, e.pos or -1, e.last or -1) else "") else ""))
	end
	for _, l in game:GetService("LogService"):GetLogHistory() do
		if l.message:find("FrostFlurry") or l.message:find("연출 오류") then table.insert(out, "로그: " .. l.message:sub(1, 200)) end
	end
	return table.concat(out, "\n")
end
return "준비 " .. tostring(P.Character:GetAttribute("HeldGrade")) .. " " .. tostring(P.Character:GetAttribute("HeldWeaponId"))

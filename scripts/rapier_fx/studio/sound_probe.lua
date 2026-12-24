-- 소리 싱크 재기 (마을 플레이, Client 로 execute_luau). swarm_setup.lua 로 자리를 잡은 뒤 부름. 2026-12-24
--   _G.sreport() = 소리마다: 화면이 바뀐 장 → 소리를 튼 때 → 실제로 소리가 들리기 시작한 때 (초)
--   화면 = 맞힌 횟수가 바뀐 때(칼이 번쩍), 번쩍임이 그려진 장(폭발), 타격음 = 평타가 닿은 때
--   들리기 시작한 때는 Sound.PlaybackLoudness 가 처음 0 을 넘은 장이라 한 장(0.017초)만큼 늦게 잡힐 수 있음
local RS, RUN, SS = game:GetService("ReplicatedStorage"), game:GetService("RunService"), game:GetService("SoundService")
local P = game.Players.LocalPlayer
local NAME = {
	["109058297417387"] = "날갯짓", ["101718479740246"] = "스밈", ["87563177648988"] = "다 스밈", ["70776261994777"] = "맞힘", ["96995870777088"] = "한 대 남음",
	["122896349011128"] = "폭발", ["102868160063796"] = "폭발", ["101256898705044"] = "두 번째", ["123753569648351"] = "타격음",
}
local T0 = os.clock()
_G.SLog, _G.Live = {}, {}
local function note(kind, extra) table.insert(_G.SLog, { kind = kind, t = os.clock() - T0, extra = extra }) return _G.SLog[#_G.SLog] end
local function seen(d)
	if d:IsA("Sound") then
		local n = NAME[d.SoundId:match("%d+") or ""]
		if n and not (d.Parent and d.Parent.Name == "SkillSounds") then
			local e = note(n)
			table.insert(_G.Live, { s = d, e = e })
			task.defer(function() e.vol, e.speed, e.loaded = d.Volume, d.PlaybackSpeed, d.IsLoaded end)
		end
	end
end
SS.DescendantAdded:Connect(seen) workspace.DescendantAdded:Connect(seen)
P.Character:GetAttributeChangedSignal("HitTouched"):Connect(function() note("닿음") end)
P.Character:GetAttributeChangedSignal("SwarmHits"):Connect(function() note("횟수", P.Character:GetAttribute("SwarmHits")) end)
RS.Remotes.SkillFx.OnClientEvent:Connect(function(_, _, p) if type(p) == "table" and p.phase then note("신호 " .. p.phase) end end)
local lit = {}
RUN:BindToRenderStep("SoundProbe", Enum.RenderPriority.Last.Value + 95, function()
	for i = #_G.Live, 1, -1 do
		local l = _G.Live[i]
		if not l.s.Parent then table.remove(_G.Live, i)
		else
			local k = l.s.PlaybackLoudness
			if k > 0 and not l.e.heard then l.e.heard = os.clock() - T0 end
			l.e.loud = math.max(l.e.loud or 0, k)
			l.e.pos = l.e.pos or (l.s.TimePosition > 0 and string.format("%.3f@%.3f", l.s.TimePosition, os.clock() - T0 - l.e.t)) or nil
		end
	end
	for _, f in workspace:GetChildren() do
		if f.Name == "FrostBurstRig" and f:FindFirstChild("Air") then
			local n = 0
			for _, b in f.Air:GetChildren() do if b:IsA("Beam") and b.Enabled and b.Brightness == 3 and b.Width0 > 3 then n += 1 end end
			if n > 0 and not lit[f] then note("번쩍임") end
			lit[f] = n > 0
		end
	end
end)
_G.sreport = function(from)
	local out = {}
	for _, e in _G.SLog do
		if e.t >= (from or 0) then
			table.insert(out, string.format("%.3f %s%s%s", e.t, e.kind, if e.extra ~= nil then "=" .. tostring(e.extra) else "",
				if e.vol then string.format(" | 들림 %s 크기 %d (볼륨 %.2f 빠르기 %.2f) 받음 %s 자리 %s", if e.heard then string.format("+%.3f", e.heard - e.t) else "안 들림", e.loud or 0, e.vol, e.speed, tostring(e.loaded), tostring(e.pos)) else ""))
		end
	end
	return table.concat(out, "\n")
end
_G.sclear = function() table.clear(_G.SLog) T0 = os.clock() end
return "준비 " .. tostring(P.Character:GetAttribute("HeldGrade")) .. " " .. tostring(P.Character:GetAttribute("HeldWeaponId"))

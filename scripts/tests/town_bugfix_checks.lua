-- 2026-12-24 버그 수정 확인 (마을 place 편집 모드에서 execute_luau 로 실행, timeout 600). 가짜 플레이어 2명.
-- 모든 스킬을 적·다른 플레이어 옆에서 한 번씩 써서 오류를 모으고, 고친 것들을 하나씩 확인한다. 줄마다 "통과/실패".
local QUICK = false -- true 면 스킬 전부 써 보기(6번)는 건너뜀
local STS = game:GetService("StudioTestService")
local SSS, SPS, RS = game:GetService("ServerScriptService"), game:GetService("StarterPlayer").StarterPlayerScripts, game:GetService("ReplicatedStorage")
local story = SSS.Services.StoryQuest.Source
local a = story:find("local function canAbsorb", 1, true)
local b = select(2, story:find("\nend\n", a, true))
local absorb = story:sub(a, b)
local remote = Instance.new("RemoteEvent") remote.Name = "TmpFixProbe" remote.Parent = RS
local server = Instance.new("Script") server.Name = "TmpFixServer"
server.Source = "local QUICK = " .. tostring(QUICK) .. "\n" .. [==[
local STS, Players, RS = game:GetService("StudioTestService"), game:GetService("Players"), game:GetService("ReplicatedStorage")
local Sv = game.ServerScriptService.Services
local InventoryService, LevelService = require(Sv.Inventory), require(Sv.Level)
local ItemDatabase = require(RS.Shared.Data.ItemDatabase)
local Enhance
for _, m in RS.Shared:GetDescendants() do if m:IsA("ModuleScript") and not Enhance then local ok, r = pcall(function() return m.Name:find("Enhance") and require(m) end) if ok and type(r) == "table" and r.itemLevel then Enhance = r end end end
if not Enhance then for _, m in Sv:GetDescendants() do if m:IsA("ModuleScript") and m.Name:find("Enhance") then local ok, r = pcall(require, m) if ok and type(r) == "table" and r.itemLevel then Enhance = r break end end end end
]==] .. absorb .. [==[
local remote = RS:WaitForChild("TmpFixProbe")
local log, errs, noise = {}, {}, 0
local function add(s) table.insert(log, s) end
local function check(name, ok, info) add((ok and "통과 " or "실패 ") .. name .. (info and " — " .. tostring(info) or "")) end
local function isNoise(m) return m:find("TexturePack") or m:find("MaterialService") or m:find("does not have permission") or m:find("RESOURCE_EXHAUSTED") end
local function err(side, m) if isNoise(m) then noise += 1 elseif #errs < 25 then table.insert(errs, side .. m:sub(1, 260)) end end
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then err("S ", m) end end)
local replies = {}
remote.OnServerEvent:Connect(function(p, kind, v) if kind == "err" then err("C ", tostring(v)) else replies[p] = v end end)
local O = Vector3.new(6000, 400, 6000)
local arena = Instance.new("Model") arena.Name = "TmpArena" arena.ModelStreamingMode = Enum.ModelStreamingMode.Persistent
local function part(x0, x1, y0, y1, z0, z1) local p = Instance.new("Part") p.Anchored = true p.Size = Vector3.new(x1 - x0, y1 - y0, z1 - z0) p.Position = O + Vector3.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) p.Parent = arena return p end
part(-150, 150, -4, 0, -150, 150)
part(-150, 150, -4, 0, 270, 330)
do local w = Instance.new("WedgePart") w.Anchored = true w.Size = Vector3.new(60, 23, 40) w.CFrame = CFrame.new(O + Vector3.new(20, 11.5, 300)) * CFrame.Angles(0, math.rad(90), 0) w.Parent = arena end
part(40, 90, 19, 23, 270, 330)
arena.Parent = workspace
task.spawn(function()
	local ok, e = pcall(function()
		local t0 = os.clock()
		local function ready(p) local c = p and p.Character local h = c and c:FindFirstChildOfClass("Humanoid") return h and h.Health > 0 and c:FindFirstChild("HumanoidRootPart") end
		repeat task.wait(0.5) until (#Players:GetPlayers() >= 2 and ready(Players:GetPlayers()[1]) and ready(Players:GetPlayers()[2])) or os.clock() - t0 > 100
		local p, q = Players:GetPlayers()[1], Players:GetPlayers()[2]
		task.wait(14)
		add("부팅 오류 " .. #errs)
		local function place(pl, pos, dir) if not ready(pl) then pl:LoadCharacterAsync() task.wait(4) end local h = pl.Character.Humanoid h.MaxHealth = 1e6 h.Health = 1e6 replies[pl] = nil remote:FireClient(pl, "place", O + pos, dir) local s = os.clock() repeat task.wait(0.05) until replies[pl] or os.clock() - s > 6 end
		-- 1. NPC 는 안 맞음
		local Dealer = require(Sv.Combat.DamageDealer)
		for _, npc in workspace.Lobby.NPCs:GetChildren() do local h = npc:FindFirstChildOfClass("Humanoid") if h then local before = h.Health local got = Dealer.deal(p, h, 50) check("마을 NPC 안 다침 " .. npc.Name, got == 0 and h.Health == before) break end end
		-- 2. 최대 체력 줄였다 늘려도 공짜 회복 없음
		local Stats = require(Sv.Stats)
		place(p, Vector3.new(0, 3, 0), Vector3.xAxis)
		p:LoadCharacterAsync() task.wait(4)
		local h = p.Character.Humanoid
		Stats.setExtraBonus(p, "Health", 100) task.wait(0.2) h.Health = 50 task.wait(0.2)
		local m1 = h.MaxHealth
		for _ = 1, 4 do Stats.setExtraBonus(p, "Health", 0) task.wait(0.15) Stats.setExtraBonus(p, "Health", 100) task.wait(0.15) end
		check("갑옷 벗고 입기 공짜 회복 없음", h.Health < 62, ("%.0f/%.0f (처음 50/%.0f)"):format(h.Health, h.MaxHealth, m1))
		Stats.setExtraBonus(p, "Health", 0)
		-- 3. 성유물 교환: 티어 붙은 id 거절
		local Logic = require(Sv.Inventory.InventoryLogic)
		local GC = require(RS.Shared.Config.GodwoundConfig)
		local st = InventoryService.getState(p)
		do -- 가짜 플레이어도 저장이 남는다 → 지난 시험에서 넣은 것을 비우고 시작
			local eq = {} for _, uid in st.equipment do eq[uid] = true end
			for s, x in st.bag do if not (x.uid and eq[x.uid]) then st.bag[s] = nil end end
			for uid in st.weapons do if not eq[uid] then st.weapons[uid] = nil end end
		end
		Logic.addItemForced(st, GC.SHARD_ITEM, GC.EXCHANGE_COST * 2)
		do local z = game:GetService("CollectionService"):GetTagged(require(RS.Shared.Config.RelicConfig).ZONE_TAG)[1] place(p, z.Position - O, Vector3.xAxis) task.wait(0.5) end
		replies[p] = nil remote:FireClient(p, "relic") local s = os.clock() repeat task.wait(0.1) until replies[p] or os.clock() - s > 8
		add("성유물 교환 결과: " .. tostring(replies[p]))
		-- 4. 흡수 단계: 가능한 짝이 없으면 막히지 않음
		if Enhance and canAbsorb then
			local ws = {} for _, w in st.weapons do table.insert(ws, w.id .. " Lv" .. Enhance.itemLevel(w)) end
			add("흡수 가능 판정 " .. tostring(canAbsorb(p)) .. " / 무기 " .. table.concat(ws, ", ") .. " / 레벨 " .. tostring(LevelService.getLevel(p)))
			-- 레벨 5로 올리고 4레벨 검을 하나 넣으면 짝이 생긴다. 모든 무기가 4레벨이면 다시 짝 없음
			do local src for _, w in st.weapons do src = w end local extra = table.clone(src) extra.uid = "tmpAbsorbTest" extra.level = 1 extra.sockets = {} Logic.addWeapon(st, extra, true) end -- 장착 안 한 무기 하나 (새 플레이어는 두 자루를 모두 장착함)
			local list = {} for uid, w in st.weapons do table.insert(list, w) end
			pcall(LevelService.setLevel, p, 5)
			local lv = LevelService.getLevel(p) or 1
			if #list >= 2 and lv >= 4 then
				local eq = {} for _, uid in st.equipment do eq[uid] = true end
				local old = {} for i, w in list do old[i] = w.level end
				for i, w in list do w.level = if w.uid == "tmpAbsorbTest" then 4 else 1 end
				local yes = canAbsorb(p)
				for _, w in list do w.level = 4 end
				local no = canAbsorb(p)
				for i, w in list do w.level = old[i] end
				check("흡수 단계 판정 (4레벨 검 있음 / 모두 4레벨)", yes == true and no == false, tostring(yes) .. " / " .. tostring(no))
			else add("   (레벨 " .. lv .. " 이라 4레벨 검 판정은 못 해 봄)") end
		else add("흡수 판정 시험 못 함") end
		-- 5. 가방이 가득해도 보상은 들어감
		do -- 무기로 빈 칸을 다 채운다 (무기는 안 겹침) → 보통 넣기는 0개여야 진짜 가득 찬 것
			local filled = 0 while Logic.addWeapon(st, Logic.newWeapon("novice's_sword")) do filled += 1 if filled > 200 then break end end
			for _, x in st.bag do if x.id == "bandage" then x.amount = require(RS.Shared.Data.ItemDatabase).get("bandage").stackMax end end
			local normal = Logic.addItem(st, "bandage", 5)
			local n0 = Logic.countItem(st, "bandage") Logic.addItemForced(st, "bandage", 5)
			check("가득 찬 가방 보상", normal == 0 and Logic.countItem(st, "bandage") == n0 + 5, ("무기 %d자루로 채움, 보통 넣기 %s개, 보상 넣기 +%d개"):format(filled, tostring(normal), Logic.countItem(st, "bandage") - n0))
		end
		-- 6. 모든 스킬 한 번씩 (적 셋, 다른 플레이어 옆)
		local Enemy = require(Sv.Enemy)
		local Skills = require(RS.Shared.Data.Skills)
		local MODS = {} for _, m in Sv.Skill.Weapons:GetChildren() do local o, r = pcall(require, m) if o and type(r) == "table" and r.kinds then MODS[m.Name] = r end end
		local function fresh() for _, m in workspace.Enemies:GetChildren() do if (m:GetPivot().Position - O).Magnitude < 600 then m:Destroy() end end return Enemy.spawnTemporary("slag_walker", O + Vector3.new(9, 0, 0), 3, 3) end
		local names = {} for id, sk in Skills do if type(sk) == "table" and sk.kind then table.insert(names, id) end end table.sort(names) if QUICK then names = {} end
		local bad, hitAlly = {}, {}
		for _, id in names do
			local sk = Skills[id]
			place(p, Vector3.new(0, 3, 0), Vector3.xAxis) place(q, Vector3.new(6, 3, 3), Vector3.xAxis)
			local es = fresh() task.wait(0.3)
			for _, em in es do local eh = em:FindFirstChildOfClass("Humanoid") if eh then eh.MaxHealth = 1e6 eh.Health = 1e6 end end
			local qh = q.Character.Humanoid qh.Health = qh.MaxHealth
			local root, look = p.Character.HumanoidRootPart, Vector3.xAxis
			local found = false
			for _, m in MODS do local k = m.kinds[sk.kind] if k and not found then found = true
				local o, payload, apply = pcall(k, p, p.Character, root, look, sk, nil, nil, look, root.Position)
				if not o then table.insert(bad, id .. " 계획: " .. tostring(payload)) else
					RS.Remotes.SkillFx:FireAllClients(id, p.Character, payload)
					if apply then task.spawn(function() local o2, e2 = pcall(apply, 10) if not o2 then table.insert(bad, id .. " 판정: " .. tostring(e2)) end end) end
				end
			end end
			if not found then table.insert(bad, id .. " (" .. tostring(sk.kind) .. ") 따로 처리하는 종류") end
			local t1, touched = os.clock(), false
			while os.clock() - t1 < 1.6 do if q.Character and (q.Character:GetAttribute("Flinching") or q.Character:GetAttribute("Rooted") or q.Character:GetAttribute("Stunned")) then touched = true end task.wait(0.05) end
			if touched then table.insert(hitAlly, id) end
		end
		add("스킬 " .. #names .. "개 실행, 문제 " .. #bad) for _, x in bad do add("   " .. x) end
		if not QUICK then check("모든 스킬에서 보호되는 플레이어가 안 굳음", #hitAlly == 0, table.concat(hitAlly, ",")) end
		-- 6-1. 보호되는 플레이어 (레벨이 낮으면 보호). 같은 자리에서 레벨만 바꿔, 높으면 맞고 낮으면 안 맞는지 (맞는 쪽이 있어야 시험이 맞음)
		do
			local min = require(RS.Shared.Config.CombatConfig).PVP_MIN_LEVEL
			local lp, lq = p:GetAttribute("Level"), q:GetAttribute("Level")
			for _, id in { "flash_slash", "piercing_lunge", "flash_slash", "ground_slam" } do
				local sk, got = Skills[id], {}
				for _, high in { true, false } do
					for _, m in workspace.Enemies:GetChildren() do if (m:GetPivot().Position - O).Magnitude < 600 then m:Destroy() end end
					p:SetAttribute("Level", high and min or 1) q:SetAttribute("Level", high and min or 1) task.wait(0.5) -- 레벨을 바꾸면 최대 체력이 다시 계산되므로 place(체력 100만) 보다 먼저
					place(p, Vector3.new(0, 3, 0), Vector3.xAxis) place(q, Vector3.new(9, 3, 0), Vector3.xAxis) task.wait(0.3)
					local qh, qr = q.Character.Humanoid, q.Character.HumanoidRootPart local at, hp = qr.Position, qh.Health local flinch = false local dist, from = -1, Vector3.zero
					for _, m in MODS do if sk and m.kinds[sk.kind] then
						from = p.Character.HumanoidRootPart.Position
						local payload, apply = m.kinds[sk.kind](p, p.Character, p.Character.HumanoidRootPart, Vector3.xAxis, sk) dist = payload.distance or -1
						RS.Remotes.SkillFx:FireAllClients(id, p.Character, payload) task.spawn(apply, 10) break
					end end
					local s5, moved = os.clock(), 0
					while os.clock() - s5 < 1.8 do flinch = flinch or q.Character:GetAttribute("Flinching") ~= nil moved = math.max(moved, (qr.Position - at).Magnitude) task.wait() end
					local info = {} for k, v in q.Character:GetAttributes() do if v == true then table.insert(info, k) end end for k, v in p.Character:GetAttributes() do if v == true then table.insert(info, "시전자 " .. k) end end
					got[high] = { info = ("[거리 %.1f, 자리 %s → %s, 상태 %s]"):format(dist, tostring((from - O)), tostring(at - O), table.concat(info, ",")), flinch = flinch, hurt = hp - qh.Health, moved = moved }
				end
				local h1, l1 = got[true], got[false]
				check("보호 " .. id, (h1.flinch or h1.hurt > 0) and not l1.flinch and l1.hurt == 0, ("레벨 높음: 굳음 %s 피해 %.0f 밀림 %.1f / 낮음(보호): 굳음 %s 피해 %.0f 밀림 %.1f %s"):format(tostring(h1.flinch), h1.hurt, h1.moved, tostring(l1.flinch), l1.hurt, l1.moved, h1.info))
			end
			p:SetAttribute("Level", lp) q:SetAttribute("Level", lq)
		end
		-- 7. 은신 뒤 내 분신은 대상이 아님
		for _, m in workspace.Enemies:GetChildren() do if (m:GetPivot().Position - O).Magnitude < 600 then m:Destroy() end end
		place(p, Vector3.new(0, 3, -100), Vector3.xAxis) place(q, Vector3.new(0, 3, 100), Vector3.xAxis)
		local stealth, stealthMod for id, sk in Skills do if type(sk) == "table" and sk.kind == "stealth" then stealth = sk for _, m in MODS do if m.kinds.stealth then stealthMod = m end end end end
		if stealth and stealthMod then
			local root = p.Character.HumanoidRootPart
			local _, apply = stealthMod.kinds.stealth(p, p.Character, root, Vector3.xAxis, stealth) apply(10) task.wait(0.5)
			local decoys = workspace:FindFirstChild("StealthDecoys")
			local t = MODS.Dagger.blinkTarget(p.Character, root, Vector3.xAxis, Skills.shadow_step or { maxDistance = 30, aimAssist = 180 })
			check("은신 분신을 대상으로 안 잡음", t == nil, "분신 " .. tostring(decoys and #decoys:GetChildren()))
			require(Sv.Skill.StealthState).finish(p, "skill")
			-- 은신에서 바로 섬광 베기 (게임과 같은 순서: 은신을 풀고 → 스킬 판정). 앞에 있는 플레이어(레벨 높음)가 맞아야 함
			local min = require(RS.Shared.Config.CombatConfig).PVP_MIN_LEVEL
			local lp, lq = p:GetAttribute("Level"), q:GetAttribute("Level") p:SetAttribute("Level", min) q:SetAttribute("Level", min) task.wait(0.5)
			place(p, Vector3.new(0, 3, 0), Vector3.xAxis) place(q, Vector3.new(9, 3, 0), Vector3.xAxis) task.wait(0.3)
			local _, apply2 = stealthMod.kinds.stealth(p, p.Character, p.Character.HumanoidRootPart, Vector3.xAxis, stealth) apply2(10) task.wait(1)
			require(Sv.Skill.StealthState).finish(p, "skill")
			local r0, hp = p.Character.HumanoidRootPart, q.Character.Humanoid.Health
			local payload, apply3 for _, m in MODS do if m.kinds.lunge then payload, apply3 = m.kinds.lunge(p, p.Character, r0, Vector3.xAxis, Skills.flash_slash) end end
			RS.Remotes.SkillFx:FireAllClients("flash_slash", p.Character, payload) task.spawn(apply3, 10) task.wait(1.2)
			check("은신 직후 섬광 베기가 맞음", q.Character.Humanoid.Health < hp, ("시작 자리 %s 피해 %.0f"):format(tostring(payload.origin.Position - O), hp - q.Character.Humanoid.Health))
			p:SetAttribute("Level", lp) q:SetAttribute("Level", lq)
			-- 남의 분신은 돌진을 막지 않음: q 가 은신해 남긴 분신을 p 가 뚫고 지나감
			place(q, Vector3.new(8, 3, 0), Vector3.xAxis) task.wait(0.3)
			local _, apply4 = stealthMod.kinds.stealth(q, q.Character, q.Character.HumanoidRootPart, Vector3.xAxis, stealth) apply4(10) task.wait(0.3)
			q.Character:PivotTo(CFrame.new(O + Vector3.new(0, 3, 100)))
			place(p, Vector3.new(0, 3, 0), Vector3.xAxis) task.wait(0.3)
			local d, solid = workspace:FindFirstChild("StealthDecoys"), {}
			local flips = 0 for _, x in d and d:GetDescendants() or {} do if x:IsA("BasePart") then x:GetPropertyChangedSignal("CanCollide"):Connect(function() flips += 1 end) end end task.wait(1) add("   분신 충돌이 1초에 바뀐 횟수 " .. flips)
			for _, x in d and d:GetDescendants() or {} do if x:IsA("BasePart") and x.CanCollide then table.insert(solid, x.Name) end end
			for _, id in { "piercing_lunge", "flash_slash" } do
				place(p, Vector3.new(0, 3, 0), Vector3.xAxis)
				local r1, n1 = p.Character.HumanoidRootPart, d and #d:GetChildren()
				for _, m in MODS do if m.kinds.lunge then local pl = m.kinds.lunge(p, p.Character, r1, Vector3.xAxis, Skills[id]) replies[p] = nil remote:FireClient(p, "watch", O) RS.Remotes.SkillFx:FireAllClients(id, p.Character, pl) local s6 = os.clock() repeat task.wait(0.05) until replies[p] or os.clock() - s6 > 5
					check("분신이 돌진을 안 막음 " .. id, pl.distance > 40 and tonumber(tostring(replies[p]):match("앞으로 ([%d%.%-]+)")) > 35, ("서버 %.1f, %s, 분신 %s, 부딪히는 부품 %s"):format(pl.distance, tostring(replies[p]), tostring(n1), table.concat(solid, ","))) break end end
			end
			require(Sv.Skill.StealthState).finish(q, "skill")
		end
		-- 8. 연출 멈춤 뒤에도 적은 서버 소유
		local es = fresh() task.wait(1)
		local dbg = game.ServerStorage:FindFirstChild("GamePauseDebug")
		if dbg then dbg:Invoke("pause") task.wait(1) dbg:Invoke("resume") task.wait(0.5)
			local r = es[1] and es[1]:FindFirstChild("HumanoidRootPart") check("멈춤 뒤 적 서버 소유", r and not r:GetNetworkOwnershipAuto() and r:GetNetworkOwner() == nil and not r.Anchored) end
		-- 9. 못 돌아오는 적은 집으로 옮겨짐
		local em = es[1] local er = em and em:FindFirstChild("HumanoidRootPart")
		if er then
			local home = O + Vector3.new(9, 0, 0) place(p, Vector3.new(0, 3, 145), Vector3.xAxis) place(q, Vector3.new(0, 3, 140), Vector3.xAxis)
			local far = O + Vector3.new(-120, 3, 300) for _, w in { { -140, -138, 280, 320 }, { -102, -100, 280, 320 }, { -140, -100, 280, 282 }, { -140, -100, 318, 320 } } do part(w[1], w[2], 0, 30, w[3], w[4]) end em:PivotTo(CFrame.new(far))
			local s2 = os.clock() repeat task.wait(0.25) until not er.Parent or ((er.Position - home) * Vector3.new(1, 0, 1)).Magnitude < 15 or os.clock() - s2 > 60
			check("길 막힌 적이 집으로 돌아옴", er.Parent and ((er.Position - home) * Vector3.new(1, 0, 1)).Magnitude < 15, ("%.0f초"):format(os.clock() - s2))
		end
		-- 10. 보스 부품이 회복하면 돌아옴
		local EDB = require(RS.Shared.Data.EnemyDatabase)
		for _, bossId in { "foreman", "shutterback" } do local boss = EDB.get(bossId)
			local bm = Enemy.spawnTemporary(boss.id, O + Vector3.new(-100, 0, 0), 1, 0)[1]
			place(p, Vector3.new(-70, 3, 0), -Vector3.xAxis) task.wait(1.5)
			local bh = bm and bm:FindFirstChildOfClass("Humanoid")
			local pname for _, list in boss.breakParts do pname = list[1] break end
			local bp = bm and pname and bm:FindFirstChild(pname, true)
			if bh and bp then local was = bp.Transparency bh.Health = bh.MaxHealth * 0.1 task.wait(3) local broke = bp.Transparency bh.Health = bh.MaxHealth local s4 = os.clock() repeat task.wait(0.2) until bp.Transparency == was or os.clock() - s4 > 20 check("보스 부품 되돌아옴 " .. boss.id, broke == 1 and bp.Transparency == was, ("%s: %.1f → %.1f → %.1f"):format(pname, was, broke, bp.Transparency)) else add("보스 부품 시험 못 함 " .. tostring(pname)) end
			if bm then bm:Destroy() end
		end
		-- 11. 경사 오르기, 세게 밀려 떨어지기
		for _, id in { "piercing_lunge", "flash_slash", "shoulder_charge" } do
			place(p, Vector3.new(-8, 3, 300), Vector3.xAxis)
			local sk, root = Skills[id], p.Character.HumanoidRootPart
			for _, m in MODS do if m.kinds[sk.kind] then local payload = m.kinds[sk.kind](p, p.Character, root, Vector3.xAxis, sk) replies[p] = nil remote:FireClient(p, "watch", O) RS.Remotes.SkillFx:FireAllClients(id, p.Character, payload) local s3 = os.clock() repeat task.wait(0.05) until replies[p] or os.clock() - s3 > 5 add(("경사 오르기 %s: 서버 %.1f, %s"):format(id, payload.distance or -1, tostring(replies[p]))) break end end
		end
	end)
	if not ok then add("시험 스크립트 오류 " .. tostring(e)) end
	add("--- 오류 " .. #errs .. " (그림 권한·업로드 잡음 " .. noise .. ")") for _, x in errs do add(x) end
	STS:EndTest(table.concat(log, "\n"))
end)
]==]
server.Parent = SSS
local client = Instance.new("LocalScript") client.Name = "TmpFixClient"
client.Source = [==[
local RS, Players, RunService = game:GetService("ReplicatedStorage"), game:GetService("Players"), game:GetService("RunService")
local remote = RS:WaitForChild("TmpFixProbe", 60)
game:GetService("LogService").MessageOut:Connect(function(m, t) if t == Enum.MessageType.MessageError then remote:FireServer("err", m:sub(1, 260)) end end)
remote.OnClientEvent:Connect(function(mode, x, dir)
	local c = Players.LocalPlayer.Character
	if mode == "place" then
		local root = c:WaitForChild("HumanoidRootPart")
		for _ = 1, 15 do root.CFrame = CFrame.lookAt(x, x + dir) root.AssemblyLinearVelocity = Vector3.zero RunService.Heartbeat:Wait() end
		task.wait(0.3) remote:FireServer("ok", true)
	elseif mode == "relic" then
		local r = RS.Remotes.RelicRequest
		local out = {}
		for _, id in { "relic_parry@99", "relic_parry@2", "relic_parry" } do local ok, a, b = pcall(r.InvokeServer, r, "exchange", id) table.insert(out, id .. " → " .. tostring(a) .. " " .. tostring(b)) task.wait(0.6) end
		remote:FireServer("ok", table.concat(out, " / "))
	elseif mode == "watch" then
		local root = c.HumanoidRootPart local from, top, maxV, t0 = root.Position, -1e9, 0, os.clock()
		while os.clock() - t0 < 1.8 do top = math.max(top, root.Position.Y - x.Y) maxV = math.max(maxV, root.AssemblyLinearVelocity.Y) RunService.Heartbeat:Wait() end
		remote:FireServer("ok", ("앞으로 %.1f 높이 %.1f→%.1f 최고 %.1f"):format(root.Position.X - from.X, from.Y - x.Y, root.Position.Y - x.Y, top))
	end
end)
]==]
client.Parent = SPS
local ok, result = pcall(function() return STS:ExecuteMultiplayerTestAsync(2, "fix") end)
server:Destroy() client:Destroy() remote:Destroy()
return (ok and "끝\n" or "실패\n") .. tostring(result)

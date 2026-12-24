-- 구운 무기를 게임 모델로 조립 (Studio execute_luau 에서 씀). studio_table.py 가 만든 표 T 를 앞에 붙이고, 뒤에 build(이름, T[이름], 파티클 여부) 를 부름
--   모델 = Handle(투명 Part, PrimaryPart, TrailBase·TrailTip) + Body(MeshPart 하나 + SurfaceAppearance, 발광 지도 포함) + (데이사이드만) FxArea(투명 Part, 파티클)
--   Blender (x, y, z) → Roblox (-x, z, y): 칼날·큰 도끼날이 -Z 쪽. 손잡이 축 = Handle +Y
local IS = game:GetService("InsertService")
local FXT = { ash = 115688052834109, fly = 80927137867626, sliver = 115785934555846, smoke = 99226251404202, dot = 85363479331004 }
-- drop = 등급별로 자루가 아래로 늘어난 길이 (sword_axe.py 의 LONG × 0.00848). 쥐는 높이를 그만큼 내려 손과 자루 끝 사이가 다른 등급과 같게 함 (2026-12-24)
local KIND = {
	battle_axe = { scale = 0.88, gripZ = 2.7, drop = { epic = 0.678, legendary = 1.526, deicide = 1.526 }, gripY = 0, handle = 2, trail = { 5.0, 10.0 }, tipY = 0, glow = 0.45, area = { z = { 5.3, 9.6 }, y = { -2.9, 1.5 }, x = 0.4 } },
	frostwing_rapier = { scale = 0.76, gripZ = 1.2, gripY = 0, handle = 1.4, trail = { 2.9, 9.5 }, tipY = 0, glow = 0.8, area = { z = { 1.8, 8.6 }, y = { -0.9, 0.9 }, x = 0.4 } },
	cinderbrand = { scale = 0.77, gripZ = 1.3, gripY = 0.13, handle = 1.4, trail = { 3.0, 9.5 }, tipY = 0.55, glow = 0.8, area = { z = { 2.4, 8.6 }, y = { -0.3, 0.5 }, x = 0.3 } },
}
local function NS(t) local k = {} for i = 1, #t, 2 do table.insert(k, NumberSequenceKeypoint.new(t[i], t[i + 1])) end return NumberSequence.new(k) end
local function CS(...) local a = { ... } local k = {} for i, c in a do table.insert(k, ColorSequenceKeypoint.new((i - 1) / (#a - 1), Color3.fromRGB(c[1], c[2], c[3]))) end return ColorSequence.new(k) end
local function emitter(part, name, tex, p)
	local e = Instance.new("ParticleEmitter") e.Name = name e.Texture = "rbxassetid://" .. tex e.SpreadAngle = Vector2.new(180, 180) e.LightInfluence = 0 e.EmissionDirection = Enum.NormalId.Top
	if p.grid then e.FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4 e.FlipbookMode = p.once and Enum.ParticleFlipbookMode.OneShot or Enum.ParticleFlipbookMode.Loop if not p.once then e.FlipbookFramerate = p.grid e.FlipbookStartRandom = true end end
	for k, v in p do if k ~= "grid" and k ~= "once" then (e :: any)[k] = v end end
	e.Parent = part
end
local FX = {
	cinderbrand = function(a)
		emitter(a, "Ash", FXT.ash, { grid = NumberRange.new(11, 17), Rate = 6, Lifetime = NumberRange.new(1.3, 2.4), Size = NS { 0, 0, 0.12, 0.26, 0.75, 0.20, 1, 0 }, Transparency = NS { 0, 0.4, 0.1, 0, 0.7, 0.1, 1, 1 }, Speed = NumberRange.new(0.3, 0.9), Acceleration = Vector3.new(0, 0.7, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-70, 70), Drag = 0.7, LightEmission = 0.1, Brightness = 1.8 })
		emitter(a, "Embers", FXT.dot, { Rate = 17, Lifetime = NumberRange.new(0.6, 1.5), Size = NS { 0, 0, 0.15, 0.11, 0.6, 0.07, 1, 0 }, Transparency = NS { 0, 0.2, 0.7, 0.1, 1, 1 }, Color = CS({ 255, 214, 120 }, { 255, 120, 30 }, { 170, 24, 8 }), Speed = NumberRange.new(0.2, 1.0), Acceleration = Vector3.new(0, 1.6, 0), Drag = 0.5, LightEmission = 1, Brightness = 3 })
		emitter(a, "Fume", FXT.smoke, { grid = 1, once = true, Rate = 2.5, Lifetime = NumberRange.new(1.2, 2.0), Size = NS { 0, 0.5, 1, 1.3 }, Transparency = NS { 0, 1, 0.25, 0.72, 1, 1 }, Color = CS({ 60, 44, 40 }, { 24, 20, 22 }), Speed = NumberRange.new(0.1, 0.4), Acceleration = Vector3.new(0, 0.8, 0), Rotation = NumberRange.new(-25, 25), LightEmission = 0, LightInfluence = 0.6 })
	end,
	frostwing_rapier = function(a)
		emitter(a, "Frostflies", FXT.fly, { grid = NumberRange.new(20, 28), Rate = 2, Lifetime = NumberRange.new(1.8, 3.0), Size = NS { 0, 0, 0.15, 0.42, 0.8, 0.38, 1, 0 }, Transparency = NS { 0, 1, 0.12, 0, 0.75, 0.05, 1, 1 }, Speed = NumberRange.new(0.5, 1.2), Acceleration = Vector3.new(0, 0.3, 0), Rotation = NumberRange.new(-40, 40), RotSpeed = NumberRange.new(-28, 28), Drag = 0.4, LightEmission = 0.55, Brightness = 1.7 })
		emitter(a, "IceSlivers", FXT.sliver, { grid = NumberRange.new(12, 18), Rate = 6, Lifetime = NumberRange.new(0.9, 1.8), Size = NS { 0, 0, 0.15, 0.17, 0.75, 0.13, 1, 0 }, Transparency = NS { 0, 0.3, 0.7, 0.1, 1, 1 }, Color = CS({ 214, 244, 255 }, { 110, 196, 255 }), Speed = NumberRange.new(0.2, 0.6), Acceleration = Vector3.new(0, -0.5, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-60, 60), Drag = 0.5, LightEmission = 0.5, Brightness = 1.6 })
		emitter(a, "Frost", FXT.dot, { Rate = 14, Lifetime = NumberRange.new(0.8, 1.7), Size = NS { 0, 0, 0.25, 0.08, 0.7, 0.06, 1, 0 }, Transparency = NS { 0, 1, 0.2, 0.1, 0.5, 0.5, 0.7, 0.1, 1, 1 }, Color = CS({ 225, 248, 255 }, { 120, 205, 255 }), Speed = NumberRange.new(0.1, 0.4), Acceleration = Vector3.new(0, -0.25, 0), Drag = 0.5, LightEmission = 1, Brightness = 2 })
	end,
	battle_axe = function(a)
		emitter(a, "BlackMist", FXT.smoke, { grid = 1, once = true, Rate = 7, Lifetime = NumberRange.new(1.0, 1.9), Size = NS { 0, 0.8, 1, 2.0 }, Transparency = NS { 0, 1, 0.2, 0.30, 0.6, 0.55, 1, 1 }, Color = CS({ 12, 12, 16 }, { 4, 4, 7 }), Speed = NumberRange.new(0.1, 0.5), Acceleration = Vector3.new(0, 0.6, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-22, 22), Drag = 0.5, LightEmission = 0 })
		emitter(a, "SteelSlivers", FXT.sliver, { grid = NumberRange.new(13, 20), Rate = 7, Lifetime = NumberRange.new(0.8, 1.6), Size = NS { 0, 0, 0.12, 0.24, 0.75, 0.18, 1, 0 }, Transparency = NS { 0, 0.3, 0.7, 0.05, 1, 1 }, Speed = NumberRange.new(0.3, 0.9), Acceleration = Vector3.new(0, 0.5, 0), Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-80, 80), Drag = 0.6, LightEmission = 0.35, Brightness = 1.7 })
		emitter(a, "WhiteSparks", FXT.dot, { Rate = 15, Lifetime = NumberRange.new(0.4, 1.0), Size = NS { 0, 0, 0.15, 0.10, 0.6, 0.06, 1, 0 }, Transparency = NS { 0, 0.1, 0.7, 0.1, 1, 1 }, Color = CS({ 255, 255, 255 }, { 205, 216, 255 }), Speed = NumberRange.new(0.4, 1.4), Acceleration = Vector3.new(0, 1.0, 0), Drag = 0.8, LightEmission = 1, Brightness = 3 })
	end,
}
local function ghost(name, size, parent)
	local p = Instance.new("Part") p.Name = name p.Size = size p.Transparency = 1 p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Massless = true p.CastShadow = false p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth p.Parent = parent return p
end
local function weld(h, p) local c = Instance.new("WeldConstraint") c.Part0 = h c.Part1 = p c.Parent = p end
-- Body.Color 는 어둡게: 그림을 다 받기 전에는 이 색이 발광 세기만큼 빛나서, 흰색이면 무기 전체가 하얗게 번쩍임 (받은 뒤에는 색이 안 보임)
local MESH = {}
local function meshId(id) -- 모델 에셋 안의 메시 ID
	if not MESH[id] then local a = IS:LoadAsset(id) MESH[id] = a:FindFirstChildWhichIsA("MeshPart", true).MeshId a:Destroy() end
	return MESH[id]
end
local function build(name, w, fx)
	local kindName = name:match("^(.*)_%a+$") local K = KIND[kindName] local k = K.scale
	local gripZ = K.gripZ - (K.drop and K.drop[name:match("_(%a+)$")] or 0)
	local function at(y, z) return Vector3.new(0, (z - gripZ) * k, (y - K.gripY) * k) end
	local m = Instance.new("Model") m.Name = name
	local h = ghost("Handle", Vector3.new(0.2, K.handle, 0.2), m)
	local b = IS:CreateMeshPartAsync(meshId(w.model), Enum.CollisionFidelity.Box, Enum.RenderFidelity.Automatic)
	b.Name = "Body" b.Size = b.Size * k b.Material = Enum.Material.Metal b.Color = Color3.fromRGB(40, 40, 44) b.CanCollide = false b.CanQuery = false b.CanTouch = false b.Massless = true
	b.CFrame = h.CFrame * CFrame.new(Vector3.new(-(w.lo[1] + w.hi[1]) / 2 * k, 0, 0) + at((w.lo[2] + w.hi[2]) / 2, (w.lo[3] + w.hi[3]) / 2)) b.Parent = m
	local sa = Instance.new("SurfaceAppearance")
	sa.ColorMapContent = Content.fromAssetId(w.Color) sa.NormalMapContent = Content.fromAssetId(w.Normal) sa.MetalnessMapContent = Content.fromAssetId(w.Metalness) sa.RoughnessMapContent = Content.fromAssetId(w.Roughness)
	if w.Emissive then sa.EmissiveMaskContent = Content.fromAssetId(w.Emissive) sa.EmissiveStrength = w.emis * K.glow end
	sa.Parent = b weld(h, b)
	for n, p in { TrailBase = at(K.gripY, K.trail[1]), TrailTip = at(K.gripY + K.tipY, K.trail[2]) } do local a = Instance.new("Attachment") a.Name = n a.Position = p a.Parent = h end
	if fx then
		local A = K.area local p = ghost("FxArea", Vector3.new(A.x, (A.z[2] - A.z[1]) * k, (A.y[2] - A.y[1]) * k), m)
		p.CFrame = h.CFrame * CFrame.new(at((A.y[1] + A.y[2]) / 2, (A.z[1] + A.z[2]) / 2)) FX[kindName](p) weld(h, p)
	end
	m.PrimaryPart = h m:SetAttribute("GripRotation", 0) -- 0 이어야 칼날·큰 도끼날(-Z)이 휘두르는 쪽을 향함 (180 이면 등으로 때림, 2026-12-23 플레이로 잼)
	m:SetAttribute("GripFromBottom", K.handle / 2)
	return m
end

-- 구운 무기 한 자루를 게임 모델로 조립 (Studio execute_luau 에서 씀). studio_table.py 가 만든 표 T 와 함께 실행
--   모델 = Handle(투명 Part, PrimaryPart, TrailBase·TrailTip) + Body(MeshPart 하나 + SurfaceAppearance, 발광 지도 포함)
--   Blender (x 앞, y 칼등, z 위) → Roblox (-x, z, y). 날은 -Z, 칼등은 +Z → GripRotation 180
local AS, IS = game:GetService("AssetService"), game:GetService("InsertService")
local function build(name, w)
	local kind = w.kind
	local k = kind.scale
	local function at(y, z) return Vector3.new(0, (z - kind.gripZ) * k, (y - kind.gripY) * k) end
	local m = Instance.new("Model") m.Name = name
	local h = Instance.new("Part") h.Name = "Handle" h.Size = Vector3.new(0.2, kind.handle, 0.2) h.Transparency = 1 h.Anchored = false h.CanCollide = false h.CanQuery = false h.CanTouch = false h.Massless = true h.CastShadow = false h.TopSurface = Enum.SurfaceType.Smooth h.BottomSurface = Enum.SurfaceType.Smooth h.Parent = m
	local b = IS:CreateMeshPartAsync(w.mesh, Enum.CollisionFidelity.Box, Enum.RenderFidelity.Automatic)
	b.Name = "Body" b.Size = b.Size * k
	b.CFrame = h.CFrame * CFrame.new(-(w.lo[1] + w.hi[1]) / 2 * k, ((w.lo[3] + w.hi[3]) / 2 - kind.gripZ) * k, ((w.lo[2] + w.hi[2]) / 2 - kind.gripY) * k)
	b.Material = Enum.Material.Metal b.Color = Color3.new(1, 1, 1) b.Anchored = false b.CanCollide = false b.CanQuery = false b.CanTouch = false b.Massless = true b.Parent = m
	local sa = Instance.new("SurfaceAppearance") sa.AlphaMode = Enum.AlphaMode.Overlay
	sa.ColorMapContent = Content.fromAssetId(w.Color) sa.NormalMapContent = Content.fromAssetId(w.Normal) sa.MetalnessMapContent = Content.fromAssetId(w.Metalness) sa.RoughnessMapContent = Content.fromAssetId(w.Roughness)
	if w.Emissive then sa.EmissiveMaskContent = Content.fromAssetId(w.Emissive) sa.EmissiveStrength = w.emis * (kind.glow or 1) end
	sa.Parent = b
	local c = Instance.new("WeldConstraint") c.Part0 = h c.Part1 = b c.Parent = h
	for n, p in { TrailBase = kind.trail[1], TrailTip = kind.trail[2] } do local a = Instance.new("Attachment") a.Name = n a.Position = at(p[1], p[2]) a.Parent = h end
	m.PrimaryPart = h
	m:SetAttribute("GripRotation", kind.rot) m:SetAttribute("GripFromBottom", kind.handle / 2)
	return m
end

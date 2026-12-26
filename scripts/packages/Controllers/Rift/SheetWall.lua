--!nonstrict
-- 보스 등장 "차원 균열"의 큰 연기 장면 재생 (2026-12-26). 세워 둔 판 하나에 유체 시뮬레이션 장면을 통째로 틀어 준다.
--   그림: 저장소 scripts/vfx_boss_roar.py (포효 먼지 벽) / scripts/vfx_boss_burst_wall.py (셔터 폭발 연기) / scripts/vfx_boss_burst.py (불덩이·불티). 그룹 소유, exports/texture_ids.json BossRoar·BossBurst
--   시트 4장 x 8칸(2열 4행, 칸 512x256) = 32칸. 첫 칸·끝 칸은 완전히 투명
--   시트마다 라벨 두 장(이번 칸·다음 칸)을 고정해 두고 투명도로만 섞음 → 재생 중 Image 를 바꾸면 비어 보이고, 섞지 않으면 뚝뚝 끊김

local SheetWall = {}
SheetWall.__index = SheetWall

SheetWall.ROAR = { "rbxassetid://117609855561518", "rbxassetid://136980591702373", "rbxassetid://75960810220988", "rbxassetid://124100150277079" }
SheetWall.BURST = { "rbxassetid://104044580351253", "rbxassetid://118651509341903", "rbxassetid://125698541382640", "rbxassetid://87381888271047" }
SheetWall.FIRE = "rbxassetid://106403393462921" -- 불덩이 4x4, 한 번 (첫 칸·끝 칸 투명)
SheetWall.SPARK = "rbxassetid://94129505217977" -- 불티 줄기 4x4, 칸마다 다른 모양 (머리가 위)

local CELL = Vector2.new(512, 256)
local CELLS = 32

export type Options = {
	ids: { string },
	parent: Instance,
	at: Vector3, -- 판 아래 가운데 (땅)
	facing: Vector3, -- 판이 보는 쪽 (수평)
	size: Vector2, -- 스터드
	time: number, -- 전체 재생 시간
	alpha: number?,
	color: Color3?,
	influence: number?, -- 주변 빛을 받는 정도
	flip: boolean?, -- 좌우 뒤집기
	delay: number?,
	soft: number?, -- 아래쪽을 땅에 스미듯 옅게 하는 높이 (판 높이의 비율)
}

function SheetWall.new(o: Options)
	local self = setmetatable({ time = o.time, alpha = o.alpha or 1, delay = o.delay or 0, flip = o.flip == true, sheets = {} }, SheetWall)
	local at = o.at + Vector3.yAxis * (o.size.Y / 2 - 0.9) -- 곧은 아래 끝은 땅속
	local p = Instance.new("Part")
	p.Name = "SheetWall"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.new(o.size.X, o.size.Y, 0.05)
	p.CFrame = CFrame.lookAt(at, at + o.facing)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.LightInfluence = o.influence or 0.7
	gui.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
	gui.CanvasSize = Vector2.new(1024, 512)
	gui.ResetOnSpawn = false
	for i, id in o.ids do
		self.sheets[i] = {}
		for k = 1, 2 do
			local label = Instance.new("ImageLabel")
			label.BackgroundTransparency = 1
			label.Size = UDim2.fromScale(1, 1)
			label.Image = id
			label.ImageColor3 = o.color or Color3.new(1, 1, 1)
			label.ImageTransparency = 1
			label.ImageRectSize = if self.flip then Vector2.new(-CELL.X, CELL.Y) else CELL
			if o.soft then
				local g = Instance.new("UIGradient")
				g.Rotation = 90
				g.Transparency = NumberSequence.new({
					NumberSequenceKeypoint.new(0, 0),
					NumberSequenceKeypoint.new(1 - o.soft, 0),
					NumberSequenceKeypoint.new(1 - o.soft * 0.45, 0.45),
					NumberSequenceKeypoint.new(1, 1),
				})
				g.Parent = label
			end
			label.Parent = gui
			self.sheets[i][k] = label
		end
	end
	gui.Parent = p
	p.Parent = o.parent
	return self
end

-- u = 시작 뒤 초
function SheetWall:update(u: number)
	local x = math.clamp((u - self.delay) / self.time, 0, 1) * (CELLS - 1)
	local cell = math.min(math.floor(x), CELLS - 2)
	local f = x - cell
	for i, pair in self.sheets do
		for k, label in pair do
			-- k = 1 은 짝수 칸, 2 는 홀수 칸을 맡음 → 한 칸이 떠 있는 동안 라벨이 바뀌지 않음
			local c = if cell % 2 == k - 1 then cell else cell + 1
			if c // 8 == i - 1 then
				local w = if c == cell then 1 - f else f
				local inSheet = c % 8
				label.ImageRectOffset = Vector2.new((inSheet % 2 + (if self.flip then 1 else 0)) * CELL.X, (inSheet // 2) * CELL.Y)
				label.ImageTransparency = 1 - self.alpha * w ^ 0.7 -- 두 겹이 겹칠 때 옅어지지 않게 (반반일 때 0.62씩)
			else
				label.ImageTransparency = 1
			end
		end
	end
end

return SheetWall

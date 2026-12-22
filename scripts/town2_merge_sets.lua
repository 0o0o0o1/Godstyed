-- Town2 합치기 묶음 모음 (Town2 최적화, 스킬 roblox-map-optimize, 도구 scripts/town2_merge_tool.lua)
-- 쓰는 법 (Edit): _G.TMS = { set = "CarGlass", stage = 1 } 후 이 소스 실행 → 놓기 / stage = 0 되돌리기
--   _G.TMS = nil 로 실행하면 정의만 불러옴 (_G.SETS, _G.MT) — 메시를 새로 만들 때 MT.scan → MT.make → MT.data
-- 원래 조각은 ServerStorage.Town2_<이름>_Original 에 그대로 있음. 조각을 옮기거나 지웠으면 그 묶음은 메시를 다시 만들 것.
local IS = game:GetService("InsertService")
local function run(id)
	local m = IS:LoadAsset(id)
	local s = m:FindFirstChildWhichIsA("StringValue", true).Value
	m:Destroy()
	return loadstring(s)()
end
run(140197170420973) -- town2_merge_tool
local MT = _G.MT

local T = Enum.AlphaMode.Transparency
local function noHit(d)
	return not d.CanQuery and not d.CanCollide
end
local function sa(d)
	return d:FindFirstChildOfClass("SurfaceAppearance")
end
local function alphaSA(d)
	local s = sa(d)
	return s and s.AlphaMode == T and noHit(d)
end
-- 텍스처를 UV 로 쓰는 불투명 조각 + 무늬 없는 SmoothPlastic (다른 재질은 무늬가 파트 기준이라 합치면 밀림)
local function plainOpaque(d)
	if not noHit(d) or d.Transparency > 0 then
		return false
	end
	local s = sa(d)
	if s then
		return s.AlphaMode == Enum.AlphaMode.Overlay
	end
	return d.TextureID == "" and d.MaterialVariant == "" and d.Material == Enum.Material.SmoothPlastic
end

local FLOOR = {}
for _, n in { "SidewalkDamage5", "Overpass7", "RoadDamage4", "RoadDamage2", "RoadDamage", "Nature10", "Puddles11", "WallRubble12", "SidewalkWeeds7" } do
	table.insert(FLOOR, "Town2_Props/" .. n)
end

local S = {}
-- 폐차·주차장·경찰차의 유리·전조등·후미등 (Glass 는 다른 투명 물체보다 먼저 그려져 이펙트 순서가 안 바뀜 — 시험함)
S.CarGlass = {
	cell = 768,
	roots = { "Town2_Props/Wrecks", "Town2_Props/WrecksOverpass", "Town2_Parking", "Town2_PoliceCars" },
	pick = function(d)
		return d.Transparency > 0.01 and d.Material == Enum.Material.Glass and not sa(d) and noHit(d)
	end,
}
S.RoadPaint = {
	cell = 384,
	roots = { "Town2_Props/RoadPaint", "Town2_ParkingRoad/Paint", "Town2_RampEntry/RoadPaint" },
	pick = function(d)
		return sa(d) ~= nil and noHit(d)
	end,
}
-- 납작한 바닥 투명 조각 (파트 투명도 0 인 것만: 불투명처럼 그려져 이펙트 순서가 안 바뀜 — 시험함)
S.FloorFlat = {
	cell = 384,
	maxTri = 12,
	roots = FLOOR,
	pick = function(d)
		return alphaSA(d) and d.Transparency == 0
	end,
}
-- 언덕 차선: 투명도가 조각마다 달라 꼭짓점 알파로 옮겨 합침 (언덕 위에서 드로우콜 160~185 를 차지했음)
S.HillPaint = { cell = 768, alpha = true, glass = true, roots = { "Town2_HillLines", "Town2_HillCurve/Paint" }, pick = alphaSA }
-- 바닥 얼룩 (이미 구역별로 합친 102개): 같은 그림인데 색조만 조금씩 달라 나뉨 → 차이 4/255 이하는 한 색으로
S.FloorStain = {
	cell = 1024,
	tint = 4,
	glass = true,
	min = 2,
	roots = { "Town2_FloorWear_Merged" },
	pick = alphaSA,
}
-- 건물(사무실·창고·빌라·상가 줄)은 합치지 않음: 2026-12-22 시험 결과 드로우콜 14~42 만 줄고 삼각형은 1~4만 늘며,
-- 그림자 있는 메시를 합치면 충돌 모양이 바뀌어 실내 빛 색이 달라짐.
for name, s in S do
	s.name = name
end
_G.SETS = S

local DATA = {
	CarGlass = [[
CarGlass_p1_-1_-2=123147357482983#32
CarGlass_p1_-1_-3=98554516288056#9
CarGlass_p1_-2_-3=78191715898123#3
CarGlass_p1_0_-2=115491715234469#38
CarGlass_p1_0_-3=75510910743373#49
CarGlass_p1_1_-2=126099778582016#9
CarGlass_p1_1_-3=109621628300799#11
CarGlass_p2_-1_-2=70510327484755#66
CarGlass_p2_-1_-3=130894115906900#24
CarGlass_p2_-2_-3=97857880755604#7
CarGlass_p2_0_-2=94230312807254#68
CarGlass_p2_0_-3=73590181456962#67
CarGlass_p2_1_-2=113095580008822#17
CarGlass_p2_1_-3=139946768822264#16
CarGlass_p3_-1_-2=112419486243831#31
CarGlass_p3_-1_-3=138069256140260#9
CarGlass_p3_-2_-3=135238939331969#4
CarGlass_p3_0_-2=140478545027163#38
CarGlass_p3_0_-3=84333098518867#49
CarGlass_p3_1_-2=86564070116276#9
CarGlass_p3_1_-3=77725691810330#11
CarGlass_p4_0_-3=84199693168071#1
CarGlass_p5_-1_-2=124276949642725#45
CarGlass_p5_-1_-3=101304727660636#18
CarGlass_p5_-2_-3=91339498381443#6
CarGlass_p5_0_-2=79460993692971#54
CarGlass_p5_0_-3=80617265448905#57
CarGlass_p5_1_-2=138586916348818#11
CarGlass_p5_1_-3=109729876930983#11
CarGlass_p6_-1_-2=138248553818350#5
]],
	FloorFlat = [[
FloorFlat_p1_-1_-4=91648712632833#52
FloorFlat_p1_-2_-5=100992911015411#11
FloorFlat_p1_-3_-5=98765223713768#17
FloorFlat_p1_0_-5=81948625884297#66
FloorFlat_p2_0_-3=79654245209995#25
FloorFlat_p2_0_-4=87131815309562#21
FloorFlat_p2_1_-4=94933388576933#20
FloorFlat_p2_2_-4=110170354408626#1
FloorFlat_p3_-1_-4=89608930144368#331
FloorFlat_p3_-1_-5=126518570963915#255
FloorFlat_p3_-1_-6=70768314775657#19
FloorFlat_p3_-2_-3=137081690662414#329
FloorFlat_p3_-2_-4=87883311711574#296
FloorFlat_p3_-2_-5=90810451596837#22
FloorFlat_p3_-3_-3=103821972652555#49
FloorFlat_p3_-3_-4=121832869639734#54
FloorFlat_p3_0_-4=121815206766623#332
FloorFlat_p3_0_-5=110985734613257#394
FloorFlat_p3_0_-6=91587769718834#252
FloorFlat_p3_1_-3=130222185231899#311
FloorFlat_p3_1_-4=135867886128645#575
FloorFlat_p3_1_-5=107173587834096#108
FloorFlat_p3_1_-6=107970153128285#230
FloorFlat_p3_2_-3=74920414042461#25
FloorFlat_p3_2_-4=75299136489179#35
FloorFlat_p3_2_-5=124899327904347#8
FloorFlat_p3_2_-6=108343563616991#135
FloorFlat_p4_1_-4=83631711863760#40
FloorFlat_p5_1_-4=118774366176393#40
FloorFlat_p6_-1_-3=117319024150438#5
FloorFlat_p6_-1_-4=89620120927492#26
FloorFlat_p6_-1_-5=123294971264126#13
FloorFlat_p6_-2_-3=126020430311820#7
FloorFlat_p6_-2_-4=89948609715081#16
FloorFlat_p6_-3_-4=88422328628439#1
FloorFlat_p6_0_-3=91771508365968#3
FloorFlat_p6_0_-4=107506695558601#37
FloorFlat_p6_0_-5=138863366214424#7
FloorFlat_p6_0_-6=122241186546999#3
FloorFlat_p6_1_-3=138801631740087#25
FloorFlat_p6_1_-4=118143813300512#47
FloorFlat_p6_1_-5=93690963729777#16
FloorFlat_p6_1_-6=119719923065106#3
FloorFlat_p6_2_-3=129652141399072#15
FloorFlat_p6_2_-4=140456292805370#23
FloorFlat_p6_2_-5=80561137211867#17
FloorFlat_p6_2_-6=103848609332592#17
]],
	FloorStain = [[
FloorStain_p10_0_-2=131046683622334#3
FloorStain_p11_-1_-2=104892386253907#2
FloorStain_p11_0_-2=113055847234912#4
FloorStain_p12_0_-2=97383350658388#2
FloorStain_p13_0_-3=109999954140359#2
FloorStain_p15_0_-2=131788524246261#2
FloorStain_p18_-1_-2=90838505835723#2
FloorStain_p18_0_-1=102363185701616#2
FloorStain_p18_0_-2=132933866455258#3
FloorStain_p19_-1_-2=135375647986334#2
FloorStain_p19_0_-2=121819046871643#4
FloorStain_p1_-1_-2=119708704607458#3
FloorStain_p1_0_-1=131973278019596#2
FloorStain_p1_0_-2=103145976172982#4
FloorStain_p20_-1_-2=120564671588982#2
FloorStain_p20_0_-1=139557316342041#2
FloorStain_p20_0_-2=78426200558961#4
FloorStain_p2_-1_-2=135441183682106#3
FloorStain_p2_0_-2=128300263689597#4
FloorStain_p4_-1_-1=133844504953767#2
FloorStain_p4_0_-2=139133701503437#4
FloorStain_p6_-1_-2=131400814676258#3
FloorStain_p6_0_-1=135470977639433#2
FloorStain_p6_0_-2=140674442669374#2
FloorStain_p8_-1_-2=119032441371863#3
FloorStain_p8_0_-2=77649625038259#5
FloorStain_p9_-1_-2=96729078089981#2
FloorStain_p9_0_-1=139967341071979#2
]],
	HillPaint = [[
HillPaint_p1_-1_-3=83738374246391#392
HillPaint_p1_-2_-3=104048580433534#148
HillPaint_p2_-1_-2=81431677137678#7
HillPaint_p2_-1_-3=137859146762261#394
HillPaint_p2_-2_-3=128385454140552#148
]],
	RoadPaint = [[
RoadPaint_p1_-1_-3=96147051405811#21
RoadPaint_p1_-1_-4=92372234033649#146
RoadPaint_p1_-1_-5=95778711626662#33
RoadPaint_p1_-1_-6=134580660836768#6
RoadPaint_p1_-2_-3=129908545731738#58
RoadPaint_p1_-2_-4=120615913092734#124
RoadPaint_p1_-2_-5=86673672593258#5
RoadPaint_p1_-3_-4=123020228846718#22
RoadPaint_p1_0_-3=94937242917724#21
RoadPaint_p1_0_-4=123795542770237#143
RoadPaint_p1_0_-5=88924153047902#32
RoadPaint_p1_0_-6=89364827056248#64
RoadPaint_p1_1_-3=107217028747097#58
RoadPaint_p1_1_-4=135797312020326#223
RoadPaint_p1_1_-5=89152616675872#70
RoadPaint_p1_1_-6=86419178145255#64
RoadPaint_p1_2_-3=92558319051522#44
RoadPaint_p1_2_-4=136259512130902#84
RoadPaint_p1_2_-5=121488649549498#70
RoadPaint_p1_2_-6=101118021374016#36
RoadPaint_p2_-1_-3=93577551191062#96
RoadPaint_p2_-1_-4=118577667335219#238
RoadPaint_p2_-1_-5=131116812430248#77
RoadPaint_p2_-1_-6=120590408250972#6
RoadPaint_p2_-2_-3=122564342315172#116
RoadPaint_p2_-2_-4=138594885488887#145
RoadPaint_p2_-2_-5=103895942981343#12
RoadPaint_p2_-3_-3=130804090263685#16
RoadPaint_p2_-3_-4=100922254432582#16
RoadPaint_p2_0_-3=88427234716518#119
RoadPaint_p2_0_-4=107558044547532#254
RoadPaint_p2_0_-5=95054191816638#76
RoadPaint_p2_0_-6=138234807124519#64
RoadPaint_p2_1_-3=129850253951684#167
RoadPaint_p2_1_-4=103056907478607#354
RoadPaint_p2_1_-5=85749349936540#150
RoadPaint_p2_1_-6=76582266351102#64
RoadPaint_p2_2_-3=88524602589209#81
RoadPaint_p2_2_-4=89163642984138#129
RoadPaint_p2_2_-5=87209117112469#113
RoadPaint_p2_2_-6=117157118747539#67
]],
}
_G.MDATA = DATA

local a = _G.TMS
if not a then
	return "정의만 불러옴"
end
_G.TMS = nil
local s = S[a.set]
if a.stage == 0 then
	return a.set .. " " .. MT.restore(s)
end
local r = MT.place(s, DATA[a.set])
MT.free(s)
return a.set .. " " .. r

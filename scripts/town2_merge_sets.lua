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
S.HillPaint = { cell = 384, roots = { "Town2_HillLines", "Town2_HillCurve/Paint" }, pick = alphaSA }
-- 건물: 건물마다 따로 (구역 안 나눔)
for key, path in {
	Office = "Town2_Buildings/사무실 빌딩",
	ShopStrip = "Town2_Buildings/작은 상가 줄 ShopStrip",
	Warehouse = "Town2_Warehouse",
	Villa = "Town2_Villa",
} do
	S["B_" .. key] = { cell = 1e5, min = 2, roots = { path }, pick = plainOpaque }
end
for name, s in S do
	s.name = name
end
_G.SETS = S

local DATA = {
	B_Office = [[
B_Office_p10_0_-1s1=103960748703000#2
B_Office_p10_0_-1s2=123248280531884#2
B_Office_p12_0_-1s1=98609784472250#3
B_Office_p12_0_-1s3=107014805187543#2
B_Office_p13_0_-1=83266183305566#5
B_Office_p15_0_-1=108718888775521#6
B_Office_p16_0_-1=95261682543864#6
B_Office_p17_0_-1=90682432026273#5
B_Office_p18_0_-1=87163188818369#5
B_Office_p19_0_-1=89033137733907#4
B_Office_p1_0_-1=126655512238987#2
B_Office_p20_0_-1=140723871606280#7
B_Office_p21_0_-1s1=95014120068064#2
B_Office_p21_0_-1s2=119965404657617#2
B_Office_p21_0_-1s3=128877326708053#2
B_Office_p22_0_-1=73016957731346#6
B_Office_p23_0_-1=140071146954763#5
B_Office_p24_0_-1=108203516969365#5
B_Office_p26_0_-1=111081973767758#6
B_Office_p27_0_-1=89932587680346#2
B_Office_p2_0_-1=135342897186816#3
B_Office_p3_0_-1=131751703387538#5
B_Office_p4_0_-1=103623607018932#4
B_Office_p5_0_-1=105831547216677#4
B_Office_p8_0_-1=103558241526575#2
B_Office_p9_0_-1=116613452906425#2
]],
	B_ShopStrip = [[
B_ShopStrip_p10_-1_-1=127112255942447#3
B_ShopStrip_p11_-1_-1=129381025548666#2
B_ShopStrip_p13_-1_-1=70765041734733#2
B_ShopStrip_p18_-1_-1=115065067371198#4
B_ShopStrip_p19_-1_-1=82783222688389#2
B_ShopStrip_p1_-1_-1=95552470291613#2
B_ShopStrip_p20_-1_-1=94180086365151#2
B_ShopStrip_p21_-1_-1=92133155016080#3
B_ShopStrip_p25_-1_-1=103933208892752#2
B_ShopStrip_p2_-1_-1=110285350097250#2
B_ShopStrip_p3_-1_-1=106115741829076#2
B_ShopStrip_p4_-1_-1=73279143605471#2
B_ShopStrip_p5_-1_-1=106500157345304#2
B_ShopStrip_p7_-1_-1=78444580351353#2
B_ShopStrip_p8_-1_-1=136899683813928#4
B_ShopStrip_p9_-1_-1=132884001509644#2
]],
	B_Villa = [[
B_Villa_p14_-1_-1=137508180075384#3
B_Villa_p17_-1_-1=105850226934045#2
B_Villa_p19_-1_-1=140506272178080#2
B_Villa_p1_-1_-1=109261011988982#6
B_Villa_p20_-1_-1=106176447364890#3
B_Villa_p22_-1_-1=113045619073613#4
B_Villa_p23_-1_-1=99302429438978#2
B_Villa_p24_-1_-1=98853341287104#4
B_Villa_p25_-1_-1=85941824863048#2
B_Villa_p27_-1_-1=108122863209153#3
B_Villa_p2_-1_-1s1=101728135573350#4
B_Villa_p2_-1_-1s2=133483743086831#3
B_Villa_p30_-1_-1=135391439695619#3
B_Villa_p32_-1_-1=116924406155223#3
B_Villa_p34_-1_-1=110502688580321#3
B_Villa_p36_-1_-1=137761086177409#3
B_Villa_p37_-1_-1=121218222213929#2
B_Villa_p39_-1_-1=96849954126881#2
B_Villa_p40_-1_-1=108234840720851#2
B_Villa_p41_-1_-1=75087029576973#3
B_Villa_p42_-1_-1s1=116302442014567#2
B_Villa_p43_-1_-1=123145383430017#2
B_Villa_p4_-1_-1=83332175892213#2
B_Villa_p6_-1_-1s1=130724318382453#7
B_Villa_p7_-1_-1=131804798264024#5
B_Villa_p8_-1_-1=137459143317568#3
B_Villa_p9_-1_-1=81264623315472#3
]],
	B_Warehouse = [[
B_Warehouse_p12_-1_-1=122830915557277#10
B_Warehouse_p14_-1_-1=102106098094397#16
B_Warehouse_p15_-1_-1=113673476498544#2
B_Warehouse_p16_-1_-1=116858265907691#4
B_Warehouse_p17_-1_-1=126703071931660#4
B_Warehouse_p18_-1_-1=108854225367336#7
B_Warehouse_p19_-1_-1=79599896104519#4
B_Warehouse_p1_-1_-1=103522164028135#3
B_Warehouse_p20_-1_-1=108008134904524#2
B_Warehouse_p22_-1_-1=121965457230503#3
B_Warehouse_p24_-1_-1=111519187957587#2
B_Warehouse_p25_-1_-1=72038499812478#8
B_Warehouse_p26_-1_-1=101885583551134#2
B_Warehouse_p27_-1_-1=75735966940846#9
B_Warehouse_p28_-1_-1=139212851309570#6
B_Warehouse_p30_-1_-1=116834474977360#10
B_Warehouse_p31_-1_-1=74498044170545#4
B_Warehouse_p32_-1_-1=71136761808583#2
B_Warehouse_p33_-1_-1=133277828712922#6
B_Warehouse_p34_-1_-1=107503088150815#2
B_Warehouse_p39_-1_-1=114995864834022#2
B_Warehouse_p3_-1_-1=87150330326523#2
B_Warehouse_p42_-1_-1=84766494417534#4
B_Warehouse_p44_-1_-1=100309712557858#3
B_Warehouse_p45_-1_-1=114542866536610#4
B_Warehouse_p4_-1_-1s1=111941276939438#7
B_Warehouse_p4_-1_-1s2=73819028914052#2
B_Warehouse_p5_-1_-1=101237375711280#2
B_Warehouse_p6_-1_-1=73600171657214#2
B_Warehouse_p7_-1_-1=119887778307299#3
]],
	CarGlass = [[
CarGlass_p1_-1_-2=111236340990488#86
CarGlass_p1_-1_-3=97580377287440#10
CarGlass_p1_0_-2=106521803807878#100
CarGlass_p1_0_-3=73865053326563#73
CarGlass_p1_1_-2=86568410370529#20
CarGlass_p1_1_-3=134940754251174#13
CarGlass_p2_-1_-2=136233619881651#85
CarGlass_p2_-1_-3=90875055770504#10
CarGlass_p2_0_-2=73204388112188#102
CarGlass_p2_0_-3=108639433046513#73
CarGlass_p2_1_-2=85720306835853#19
CarGlass_p2_1_-3=89951067183073#13
CarGlass_p3_-1_-2=101437010040339#86
CarGlass_p3_-1_-3=105709700153336#10
CarGlass_p3_0_-2=91148771150770#98
CarGlass_p3_0_-3=108801968535873#73
CarGlass_p3_1_-2=99699388783234#21
CarGlass_p3_1_-3=109156882704807#14
CarGlass_p4_0_-3=90865061329605#1
CarGlass_p5_-1_-2=124099611299375#86
CarGlass_p5_-1_-3=120992538316178#11
CarGlass_p5_0_-2=139103306472363#96
CarGlass_p5_0_-3=102322899881326#73
CarGlass_p5_1_-2=130254006251414#22
CarGlass_p5_1_-3=87008897362112#14
CarGlass_p6_-1_-2=92280433293918#5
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

-- Town2 폐차 다시 놓기 (2026-12-22): 추돌 더미(물리로 부딪혀 멈춘 자리) + 드문드문 외톨이 + 떨어진 조각.  만든 것: make_place.py
-- 쓰기(Edit): _G.PL={stage="cars"|"remove"} 후 실행. remove = 원래 배치(ServerStorage.Town2_WrecksBefore)로 되돌림.
-- 차는 Town2_Props.Wrecks(지상·언덕) / WrecksOverpass(고가) 에 이름 P_<더미>_<번호>_<모델>, 조각은 Town2_Props.WreckBits.
--@DATA
local SS=game:GetService("ServerStorage") local T=workspace.Town2_Props local LIB=SS.Assets.Wrecks local BK=SS:FindFirstChild("Town2_WrecksBefore")
local stage=(_G.PL and _G.PL.stage) or "cars" local V=Vector3.new local rng=Random.new(20261222) local out={}
assert(BK,"보관본 없음")
if workspace:FindFirstChild("Town2_CarGlass_Merged") then return "먼저 유리 합친 것을 되돌릴 것 (_G.TMS={set='CarGlass',stage=0})" end
for _,n in {"Wrecks","WrecksOverpass"} do T[n]:ClearAllChildren() for i,m in BK[n]:GetChildren() do m:Clone().Parent=T[n] if i%40==0 then task.wait() end end end
local old=T:FindFirstChild("WreckBits") if old then old:Destroy() end
if stage=="remove" then return "원래 배치로 되돌림 "..#T.Wrecks:GetChildren().."+"..#T.WrecksOverpass:GetChildren() end
local function P(m) return m:GetPivot().Position end
-- 1) 더미 차 놓기 ---------------------------------------------------------
local cars={} local newp={} local fails={}
for name,c in PILE do local i=0 for s in c.d:gmatch("[^;]+") do i+=1 local kind,p,r=s:match("^([^|]+)|([^|]+)|(.+)$") local src=LIB:FindFirstChild("Wreck_"..kind)
	if not src then table.insert(fails,kind) continue end
	local a=p:split(",") local b=r:split(",") for k=1,3 do a[k]=tonumber(a[k]) end for k=1,9 do b[k]=tonumber(b[k]) end
	local want=CFrame.new(a[1],a[2],a[3],b[1],b[2],b[3],b[4],b[5],b[6],b[7],b[8],b[9]):Orthonormalize()
	local m=src:Clone() local key=kind:match("^(%a+_%a+)") local bd=BODY[key] local body=m:FindFirstChild("Wreck_"..key.."_Body",true)
	local org=CFrame.new(body.Position+V(bd[1],-bd[3],-bd[2])) m:PivotTo(want*org:Inverse()*m:GetPivot()) m.Name=("P_%s_%02d_%s"):format(name,i,kind) m:SetAttribute("Pile",name)
	m.Parent=(name:sub(1,1)=="O") and T.WrecksOverpass or T.Wrecks table.insert(cars,{m=m,p=want.Position,c=c,name=name,up=want.UpVector.Y}) table.insert(newp,want.Position) if #cars%20==0 then task.wait() end end end
-- 2) 원래 차 솎기: 더미 가까이·서로 다닥다닥 붙은 것은 치우고 드문드문 남김 -----------------
local GAP={Wrecks=74,WrecksOverpass=92} local kept,gone=0,0 local keepP={}
local function off(m) local s=tostring(m:GetAttribute("Slot") or "") return s:find("Lot_") or s=="" end
for _,fn in {"Wrecks","WrecksOverpass"} do local l={} for _,m in T[fn]:GetChildren() do if not m.Name:find("^P_") then table.insert(l,m) end end
	table.sort(l,function(a,b) return a.Name<b.Name end) for i=#l,2,-1 do local j=rng:NextInteger(1,i) l[i],l[j]=l[j],l[i] end
	for _,m in l do local p=P(m) local lot=(m:GetAttribute("Slot") and tostring(m:GetAttribute("Slot")):find("Lot_"))~=nil local ok=true
		for _,q in newp do local d=q-p if math.abs(d.Y)<16 and V(d.X,0,d.Z).Magnitude<(lot and 26 or 46) then ok=false break end end
		if ok and not lot then for _,q in keepP do local d=q-p if math.abs(d.Y)<16 and V(d.X,0,d.Z).Magnitude<GAP[fn] then ok=false break end end end
		-- 트럭 지나는 길 (큰길 서쪽 남쪽 차로 · 로터리 북쪽 고리)
		if ok and math.abs(p.Y)<6 and p.X>-800 and p.X<-90 and p.Z>-1158 and p.Z<-1128 then ok=false end
		if ok then kept+=1 if not lot then table.insert(keepP,p) end else gone+=1 m:Destroy() end end task.wait() end
-- 3) 떨어진 조각 -------------------------------------------------------------
local bits=Instance.new("Folder") bits.Name="WreckBits" bits.Parent=T local rp=RaycastParams.new() rp.FilterType=Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances={bits,T.SidewalkWeeds7,T.Nature10} rp.RespectCanCollide=true
local op=OverlapParams.new() op.FilterType=Enum.RaycastFilterType.Include op.FilterDescendantsInstances={T.Wrecks,T.WrecksOverpass} local nb=0
local KIND={"Wheel","Bumper","Wheel","Hood","Door","Wheel","Bumper"} local COL={Hood={"White","Red","Blue"},Door={"White","Beige","Sky"}}
for name,c in PILE do local mine={} for _,x in cars do if x.name==name then table.insert(mine,x) end end local want=math.clamp(math.floor(c.n*.55),2,9) local got=0
	for t=1,want*12 do if got>=want or #mine==0 then break end local x=mine[rng:NextInteger(1,#mine)] local a=rng:NextNumber(0,2*math.pi) local r=rng:NextNumber(11,26) local k=KIND[(got+#name+t%2)%#KIND+1]
		local q=x.p+V(math.cos(a)*r,0,math.sin(a)*r) local h=workspace:Raycast(V(q.X,c.y+9+(math.abs(x.p.Y-c.y)),q.Z),V(0,-26,0),rp) if not h or h.Normal.Y<.9 or math.abs(h.Position.Y-x.p.Y)>6 and x.up>.9 then continue end
		local n=k..(COL[k] and "_"..COL[k][rng:NextInteger(1,3)] or "") local src=LIB:FindFirstChild("Bit_"..n) if not src then table.insert(fails,"Bit_"..n) break end
		if h.Instance:FindFirstAncestor("Wrecks") or h.Instance:FindFirstAncestor("WrecksOverpass") or #workspace:GetPartBoundsInBox(CFrame.new(h.Position+V(0,2,0)),src:GetExtentsSize()*V(.9,1,.9)+V(0,2,0),op)>0 then continue end
		local m=src:Clone() local up=h.Normal local f=CFrame.fromAxisAngle(up,rng:NextNumber(0,6.28)) local rx=up:Cross(V(0,0,1)).Unit local base=CFrame.fromMatrix(h.Position+up*.02,rx,up)
		m:PivotTo(CFrame.new(h.Position)*f*(base-h.Position)*CFrame.Angles(math.rad(rng:NextNumber(-3,3)),0,math.rad(rng:NextNumber(-3,3)))) m.Name="Bit_"..name.."_"..got.."_"..k m.Parent=bits got+=1 nb+=1 end task.wait() end
-- 4) 급정거 타이어 자국 (바깥쪽 차 뒤로 길게) ------------------------------------------
local SK={A={77896256732356,V(-23.22,0,-2)},B={132246116261202,V(-23,0,-6.49)}} local IS=game:GetService("InsertService") local skid={} for k,s in SK do local a=IS:LoadAsset(s[1]) local p=a:FindFirstChildWhichIsA("MeshPart",true) p.Parent=nil a:Destroy()
	p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false p.CastShadow=false p.Material=Enum.Material.SmoothPlastic p.Color=Color3.new(1,1,1) p.Name="Skid_"..k p.PivotOffset=CFrame.new(s[2]) local sa=Instance.new("SurfaceAppearance") sa.ColorMap="rbxassetid://121974684193054" sa.AlphaMode=Enum.AlphaMode.Transparency sa.Parent=p skid[k]=p end
local rs=RaycastParams.new() rs.FilterType=Enum.RaycastFilterType.Exclude rs.FilterDescendantsInstances={bits,T.SidewalkWeeds7,T.Nature10,T.Wrecks,T.WrecksOverpass,T.StreetFurniture} rs.RespectCanCollide=true local ns=0
for _,x in cars do if x.up>.93 and rng:NextNumber()<.62 then local a=math.rad(x.c.ang) local d=V(math.cos(a),0,math.sin(a)) local u=(x.p-V(x.c.x,x.p.Y,x.c.z)):Dot(d) if math.abs(u)<9 then continue end
	local hd=-d*math.sign(u) local yaw=CFrame.Angles(0,math.rad(rng:NextNumber(-7,7)),0) hd=yaw*hd local function g(q) local h=workspace:Raycast(q+V(0,7,0),V(0,-22,0),rs) return h and h.Position end
	local p0,p1,pm=g(x.p),g(x.p-hd*44),g(x.p-hd*22) if not p0 or not p1 or not pm or math.abs(p0.Y-p1.Y)>6 or math.abs((p0.Y+p1.Y)/2-pm.Y)>.06 then continue end
	local f=(p0-p1).Unit local side=f:Cross(V(0,1,0)).Unit local l,r=g(x.p-hd*20+side*5),g(x.p-hd*20-side*5) if not l or not r or math.abs(l.Y-pm.Y)>.12 or math.abs(r.Y-pm.Y)>.12 then continue end
	local up=side:Cross(f).Unit local m=skid[rng:NextNumber()<.6 and "A" or "B"]:Clone() m:PivotTo(CFrame.fromMatrix(p0+up*.06,-f,up)) m.Parent=bits ns+=1 end end
return ("자국 %d, 더미 차 %d, 남긴 차 %d(치운 차 %d), 합 %d, 조각 %d, 실패 %s"):format(ns,#cars,kept,gone,#cars+kept,nb,table.concat(fails," "))

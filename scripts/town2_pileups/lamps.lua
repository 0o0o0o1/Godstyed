-- 가로등 빠진 길 채우기 (2026-12-22): 로터리 둘레 · 구불구불한 언덕길 · 고가 · 큰거리. 폐차를 놓은 뒤 실행 (차와 안 겹치게 피함).
-- 쓰기(Edit): 그냥 실행 = 새로 만듦, _G.LP={remove=true} = 지움. 결과 Town2_Props.StreetLamps2 (원본 StreetFurniture.StreetLamp / StreetLampFallen 복제)
local T=workspace.Town2_Props local V=Vector3.new local old=T:FindFirstChild("StreetLamps2") if old then old:Destroy() end if _G.LP and _G.LP.remove then return "지움" end
local SRC,FALL=T.StreetFurniture:FindFirstChild("StreetLamp"),T.StreetFurniture:FindFirstChild("StreetLampFallen") local out=Instance.new("Folder") out.Name="StreetLamps2" out.Parent=T
local rng=Random.new(77123) local rp=RaycastParams.new() rp.FilterType=Enum.RaycastFilterType.Exclude rp.FilterDescendantsInstances={T.Wrecks,T.WrecksOverpass,T.WreckBits,T.SidewalkWeeds7,T.Nature10,out,T.StreetFurniture}
local op=OverlapParams.new() op.FilterType=Enum.RaycastFilterType.Include op.FilterDescendantsInstances={T.Wrecks,T.WrecksOverpass}
local have={} for _,m in T:GetDescendants() do if m:IsA("Model") and m.Name:find("^StreetLamp") then table.insert(have,m:GetPivot().Position) end end
local n,tilt,fall,skip,why=0,0,0,0,{} local function no(k) why[k]=(why[k] or 0)+1 skip+=1 return false end
local function hit(p,h) return workspace:Raycast(p+V(0,h or 9,0),V(0,-(h or 9)-9,0),rp) end
-- base = 기둥 밑, toward = 길 쪽 (수평)
local function put(base,toward,gap,mode)
	for _,q in have do local d=q-base if math.abs(d.Y)<9 and V(d.X,0,d.Z).Magnitude<gap then return no("가까운 가로등") end end
	if #workspace:GetPartBoundsInBox(CFrame.new(base+V(0,5,0)),V(5,9,5),op)>0 then return no("폐차") end
	local r=rng:NextNumber() local dir=V(toward.X,0,toward.Z).Unit local z=dir:Cross(V(0,1,0)) -- -X 가 길 쪽
	local cf=CFrame.fromMatrix(base,-dir,V(0,1,0)) if mode=="fall" or (not mode and r<.07) then
		local m=FALL:Clone() local s=m:GetExtentsSize() m:PivotTo(CFrame.new(base-dir*1.5)*CFrame.Angles(0,rng:NextNumber(-.2,.2)+math.atan2(-z.X,-z.Z)+math.pi/2,0)) m.Parent=out fall+=1 n+=1 table.insert(have,base) return true end
	local ang=0 if mode=="tilt" or (not mode and r<.33) then ang=math.rad(rng:NextNumber(3,11)) tilt+=1 end
	local a=rng:NextNumber(0,6.28) local m=SRC:Clone() local tl=CFrame.fromAxisAngle(V(math.cos(a),0,math.sin(a)),ang)
	m:PivotTo(CFrame.new(base-V(0,ang>0 and .25 or .05,0))*tl*cf.Rotation*CFrame.Angles(0,math.rad(rng:NextNumber(-5,5)),0)*CFrame.new(-2.4,0,0)) m.Parent=out n+=1 table.insert(have,base) return true
end
-- 로터리: 보도 고리 안쪽 끝, 길 어귀 사이마다 3개 (하나 쓰러짐, 하나 빠짐)
local k=0 for q=0,3 do for _,a in {26,45,64} do k+=1 if k==8 then continue end local t=math.rad(q*90+a+rng:NextNumber(-3.5,3.5)) local d=V(math.cos(t),0,math.sin(t)) local p=V(0,1.1,-1160)+d*105.2 local h=hit(p) if h then put(h.Position,-d,24,k==5 and "fall" or (k==3 or k==10) and "tilt" or "ok") end end end
local round=n
-- 길 따라: 양옆을 훑어 연석이면 바깥 흙·보도에, 방호벽이면 길 안쪽 끝에
local R={
	{"언덕",60,true,{{-500,24.6,-1570},{-560,24.6,-1566},{-640,24.6,-1566},{-660,24.6,-1590},{-660,24.6,-1720},{-684,26,-1750},{-720,28,-1756},{-860,44,-1756},{-882,47,-1776},{-860,50,-1796},{-740,60,-1796},{-722,65,-1816},{-740,69,-1836},{-860,79,-1836},{-882,83,-1856},{-860,87,-1876},{-740,98,-1876},{-716,102,-1900},{-690,104,-1916},{-335,104.6,-1916},{-313,104.6,-1940},{-313,104.6,-2060},{-290,104.6,-2080},{-110,104.6,-2080}}},
	{"고가남북",78,false,{{840,104,-2040},{840,89,-1800},{840,70,-1600},{840,64,-1450},{840,50,-1300},{840,40.5,-1177},{840,40.5,-930}}},
	{"고가큰길",78,false,{{250,40.5,-1162},{800,40.5,-1162}}},{"고가L1서",78,false,{{-405,68,-1536},{-110,68,-1536}}},{"고가L1동",78,false,{{110,68,-1536},{790,68,-1536}}},
	{"큰거리북",56,true,{{0,.6,-1405},{0,.6,-1275}}},{"큰거리남",56,true,{{0,.6,-1045},{0,.6,-805}}},{"주차장길",62,true,{{718,24.6,-1580},{718,24.6,-1860}}},
}
local res={} for _,road in R do local n0=n local step,side=0,1 local nxt=rng:NextNumber(12,30) local pts=road[4] for i=1,#pts-1 do local a,b=V(table.unpack(pts[i])),V(table.unpack(pts[i+1])) local L=(b-a).Magnitude local d=(b-a).Unit local lat=V(-d.Z,0,d.X).Unit
	while nxt<L do local c=a+d*nxt side=-side local placed=false for _,sg in {side,-side} do local h0,h1=hit(c+lat*3.2),hit(c-lat*3.2) if not h0 or not h1 then break end local y=math.min(h0.Position.Y,h1.Position.Y) local base
		for o=4,30,.5 do local p=V(c.X,y,c.Z)+lat*sg*o local h=hit(p,8) if not h then break end local nm=h.Instance.Name
			if nm:find("방호벽") or nm:find("난간") or nm:find("갓돌") or h.Position.Y>y+1.9 then local g=hit(V(c.X,y,c.Z)+lat*sg*(o-1.3),8) if g and math.abs(g.Position.Y-y)<.8 then base=g.Position end break
			elseif nm:find("연석") then local g=hit(V(c.X,y,c.Z)+lat*sg*(o+2.6),8) if g and math.abs(g.Position.Y-y)<1.6 and not g.Instance.Name:find("차도") then base=g.Position else g=hit(V(c.X,y,c.Z)+lat*sg*(o-1.2),8) if g then base=g.Position end end break end end
		if base and put(base,-lat*sg,road[2]*.62) then placed=true break end end
		nxt+=road[2]+rng:NextNumber(-13,13) end nxt-=L task.wait() end table.insert(res,road[1].." "..n-n0) end
local w={} for k,v in why do table.insert(w,k.." "..v) end
return ("가로등 %d (로터리 %d, %s), 기운 것 %d, 쓰러진 것 %d, 건너뜀 %s"):format(n,round,table.concat(res,", "),tilt,fall,table.concat(w,", "))

-- 심하게 찌그러진 폐차 16종 × 페인트 3 + 떨어진 조각 4종을 ServerStorage.Assets.Wrecks 에 넣음 (2026-12-22). 원본 scripts/wreck_smash_build.py · wreck_bits_build.py
-- 이름 Wreck_<차종>_<Front|Rear|Side|Roof>_<색>, 조각 Bit_<Hood|Door|Wheel|Bumper>. 피벗 = 차 가운데 바닥 (Blender 원점). 이미 있으면 새로 만듦.
local D={
["Wreck_Hatch_Front"]={id=85380326473518,b={-1.5204,0.3092,4.1499},lo={-11.0,8.0,1.2,5.7},cab={-10.0,1.5,5.7,7.5}},
["Wreck_Hatch_Rear"]={id=87064407795868,b={0.9561,0.3513,4.352},lo={-9.3,11.0,1.2,4.4},cab={-8.1,1.4,4.4,7.6}},
["Wreck_Hatch_Roof"]={id=121302427581690,b={-0.001,-0.0389,3.74},lo={-11.0,11.0,1.2,4.9},cab={-9.5,-0.0,4.9,6.2}},
["Wreck_Hatch_Side"]={id=95930442009688,b={-0.0056,-0.8331,4.4856},lo={-11.0,11.0,1.2,5.0},cab={-10.1,1.5,5.0,7.8}},
["Wreck_Pickup_Front"]={id=117879341222420,b={-1.6948,0.2043,5.1208},lo={-13.1,9.7,1.2,6.0},cab={-1.7,2.4,6.0,8.9}},
["Wreck_Pickup_Rear"]={id=70622651125840,b={1.3112,0.3327,5.249},lo={-10.5,13.1,1.2,6.0},cab={-1.8,2.2,6.0,8.7}},
["Wreck_Pickup_Roof"]={id=85864008828152,b={0.0022,-0.0698,4.6806},lo={-13.2,13.2,1.2,6.0},cab={-1.3,1.4,6.0,7.4}},
["Wreck_Pickup_Side"]={id=135830353676077,b={0.0026,-1.1862,5.3795},lo={-13.3,13.3,1.2,6.0},cab={-1.9,2.4,6.0,8.9}},
["Wreck_Sedan_Front"]={id=96759780429920,b={-1.5034,0.3242,4.129},lo={-12.7,9.7,1.2,5.6},cab={-6.4,3.3,5.6,7.5}},
["Wreck_Sedan_Rear"]={id=88235265608824,b={1.0281,0.285,4.3909},lo={-10.6,12.7,1.2,5.4},cab={-6.5,3.2,5.4,7.7}},
["Wreck_Sedan_Roof"]={id=95832766933108,b={-0.0038,-0.0472,3.7179},lo={-12.8,12.8,1.2,4.8},cab={-6.1,2.1,4.8,6.1}},
["Wreck_Sedan_Side"]={id=117875346535434,b={0.008,-0.9911,4.4707},lo={-12.7,12.8,1.2,4.9},cab={-6.6,3.3,4.9,7.7}},
["Wreck_Van_Front"]={id=92212741630073,b={-1.1647,0.1697,5.6592},lo={-13.3,11.0,1.2,6.0},cab={-12.4,5.8,6.0,10.2}},
["Wreck_Van_Rear"]={id=90498378793935,b={1.0635,0.3224,5.7281},lo={-10.5,13.2,1.2,5.0},cab={-10.2,5.7,5.0,10.0}},
["Wreck_Van_Roof"]={id=104434684995974,b={-0.1629,0.4038,4.9797},lo={-13.7,13.3,1.2,6.0},cab={-12.7,4.8,6.0,8.2}},
["Wreck_Van_Side"]={id=125147214994756,b={-0.1342,-1.127,5.7739},lo={-13.6,13.4,1.2,6.0},cab={-12.7,5.8,6.0,9.9}},
}
local BIT={Hood={83245114634003,"Sedan"},Door={131095334517971,"Van"},Wheel={119907034337149},Bumper={82169923713942}}
local W=game:GetService("ServerStorage").Assets.Wrecks local IS=game:GetService("InsertService") local out,fails={},{}
local function look(key) return W.Wreck_Sedan_Crash_Red:FindFirstChild("Wreck_Sedan_Crash_"..key,true) end
local LK={Interior=look("Interior"),Trim=look("Trim"),Light=look("Light"),TailLight=look("TailLight"),Metal=look("Metal"),Tire=look("Wheel_Tire"),Hub=look("Wheel_Hub")}
local PAINT={Sedan={"White","Red","Blue"},Hatch={"Green","Yellow","White"},Pickup={"Blue","Gray","Red"},Van={"White","Beige","Sky"}}
local function dress(m,typ,paint)
	local body for _,p in m:GetDescendants() do if p:IsA("BasePart") then
		p.Anchored=true p.CanCollide=false p.CanTouch=false p.CanQuery=false
		for _,s in p:GetChildren() do if s:IsA("SurfaceAppearance") then s:Destroy() end end
		local key=p.Name:match("_(%a+)$")
		if key=="Body" then body=p p.Material=Enum.Material.Plastic p.Color=Color3.new(1,1,1)
			local s=W["Wreck_"..typ.."_Crash_"..paint]:FindFirstChild("Wreck_"..typ.."_Crash_Body",true):FindFirstChildOfClass("SurfaceAppearance"):Clone() s.Parent=p
		elseif LK[key] then local r=LK[key] p.Material=r.Material p.MaterialVariant=r.MaterialVariant p.Color=r.Color p.Transparency=r.Transparency p.Reflectance=r.Reflectance p.CastShadow=r.CastShadow
		else table.insert(fails,m.Name..":"..p.Name) end end end
	return body
end
local jobs,done=0,0 local function get(id,fn) jobs+=1 task.spawn(function() local ok,e=pcall(function() local a=IS:LoadAsset(id) local m=a:FindFirstChildWhichIsA("Model") or a m.Parent=nil fn(m) end) if not ok then table.insert(fails,tostring(id)..":"..tostring(e)) end done+=1 end) end
for k,d in D do get(d.id,function(src) local typ,st=k:match("^Wreck_(%a+)_(%a+)$") for _,paint in PAINT[typ] do local nm=k.."_"..paint local old=W:FindFirstChild(nm) if old then old:Destroy() end
	local m=Instance.new("Model") for _,p in src:GetDescendants() do if p:IsA("BasePart") then p:Clone().Parent=m end end m.Name=nm local body=dress(m,typ,paint)
	local org=CFrame.new(body.Position+Vector3.new(d.b[1],-d.b[3],-d.b[2])) if (body.CFrame.Rotation:ToOrientation())~=0 then table.insert(fails,k.." 각도") end
	local function box(n,x0,x1,z0,z1,hw) local p=Instance.new("Part") p.Name=nm..n p.Anchored=true p.Transparency=1 p.CanCollide=true p.CanTouch=false p.CanQuery=true p.CastShadow=false p.Size=Vector3.new(x1-x0,z1-z0,hw*2) p.CFrame=org*CFrame.new(-(x0+x1)/2,(z0+z1)/2,0) p.Parent=m end
	box("_Collider",d.lo[1],d.lo[2],d.lo[3],d.lo[4],5.2) box("_Collider2",d.cab[1],d.cab[2],d.cab[3],d.cab[4],4.4)
	m.WorldPivot=org m:SetAttribute("WreckType",typ) m:SetAttribute("WreckState",st) m:SetAttribute("WreckPaint",paint) m.Parent=W table.insert(out,nm) end src:Destroy() end) end
for k,b in BIT do get(b[1],function(src) for _,paint in (b[2] and PAINT[b[2]] or {""}) do local nm="Bit_"..k..(paint~="" and "_"..paint or "") local old=W:FindFirstChild(nm) if old then old:Destroy() end
	local m=Instance.new("Model") for _,p in src:GetDescendants() do if p:IsA("BasePart") then p:Clone().Parent=m end end m.Name=nm dress(m,b[2],paint) local c,s=m:GetBoundingBox() m.WorldPivot=CFrame.new(c.Position-Vector3.new(0,s.Y/2,0)) m.Parent=W table.insert(out,nm) end src:Destroy() end) end
while done<jobs do task.wait(.1) end
local b=W:FindFirstChild("Wreck_Sedan_Front_Red") return ("만듦 %d, 실패 %s, 몸통 크기 %s, 상자 %s"):format(#out,table.concat(fails," / "),tostring(b and b:FindFirstChild("Wreck_Sedan_Front_Body").Size),tostring(b and b:GetExtentsSize()))

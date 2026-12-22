"""트럭 장면 스크립트 셋을 하나의 설치 Luau 로 묶어 올림 → Studio 에서 실행하면 ReplicatedFirst.Town2Arrival 을 새로 만듦."""
import subprocess, sys, os
d = os.path.dirname(os.path.abspath(__file__)); q = lambda f: '[==[' + '\n' + open(os.path.join(d, f), encoding='utf-8').read() + ']==]'
src = f'''local RF = game:GetService("ReplicatedFirst") local old = RF:FindFirstChild("Town2Arrival") if old then old:Destroy() end
local s = Instance.new("LocalScript") s.Name = "Town2Arrival" s.Source = {q("Town2Arrival.lua")}
for name, code in {{ Path = {q("Path.lua")}, Preload = {q("Preload.lua")} }} do local m = Instance.new("ModuleScript") m.Name = name m.Source = code m.Parent = s end
s:SetAttribute("TruckParts", #game.ReplicatedStorage.Assets.Vehicles.RaidVehicle:GetDescendants()) s.Parent = RF local SS = game:GetService("ServerScriptService") local os = SS:FindFirstChild("Town2ArrivalStream") if os then os:Destroy() end local v = Instance.new("Script") v.Name = "Town2ArrivalStream" v.Source = {q("Town2ArrivalStream.lua")} v.Parent = SS game:GetService("ChangeHistoryService"):SetWaypoint("Town2Arrival") return "설치 " .. #s.Source'''
out = sys.argv[1]; open(out, 'w', encoding='utf-8', newline='\n').write(src)
print(subprocess.run([sys.executable, os.path.join(d, '..', 'upload_luau.py'), 'town2_arrival_install', out], capture_output=True, text=True, encoding='utf-8').stdout.strip().splitlines()[-1])

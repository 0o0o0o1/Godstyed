-- Town2 보도 색 하나로 (2026-12-23, 사용자 "보도블럭 수정해줘": 모퉁이 보도만 푸르게 보임)
-- 바닥 통일 때 Town2_Blockout 만 바꿔서 모퉁이·언덕길·주차장 길 등은 옛 색(eee8dc)이 남아 있었음 → 모두 e8cdb5.
-- 되돌리기 _G.SU = "undo" (원래 색 = 속성 SwPrevColor)
assert(game.PlaceId == 82342558870429)
local TO = Color3.fromHex("e8cdb5")
local n, by = 0, {}
for _, p in workspace:GetDescendants() do
	if p:IsA("BasePart") and p.MaterialVariant == "Town2_Sidewalk" then
		if _G.SU == "undo" then
			local c = p:GetAttribute("SwPrevColor")
			if c then p.Color = c p:SetAttribute("SwPrevColor", nil) n += 1 end
		elseif p.Color:ToHex() ~= "e8cdb5" then
			local top = p while top.Parent ~= workspace do top = top.Parent end
			p:SetAttribute("SwPrevColor", p.Color)
			if p:IsA("PartOperation") then p.UsePartColor = true end
			p.Color = TO n += 1 by[top.Name] = (by[top.Name] or 0) + 1
		end
	end
end
game:GetService("ChangeHistoryService"):SetWaypoint("Town2 sidewalk colour")
local s = {} for k, v in by do s[#s + 1] = k .. " " .. v end
return n .. "개: " .. table.concat(s, ", ")

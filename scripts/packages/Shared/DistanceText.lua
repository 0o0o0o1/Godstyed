--!strict
-- 화면에 띄우는 거리 표시 공용 계산 (2026-12-08): 두 위치 사이 3D 직선 거리를 스터드 그대로 반올림해 "%dm".
-- 팀원 표시(PartyMarkerController)와 보스 표시(BossEventController)가 같이 쓴다 — 같은 거리면 같은 숫자.
-- 대상 위치는 몸 중심(HumanoidRootPart)으로 넘긴다 (머리 위 표시점 아님).

local DistanceText = {}

function DistanceText.value(from: Vector3, to: Vector3): number
	return math.floor((to - from).Magnitude + 0.5)
end

function DistanceText.format(from: Vector3, to: Vector3): string
	return ("%dm"):format(DistanceText.value(from, to))
end

return DistanceText

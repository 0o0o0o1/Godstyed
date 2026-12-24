# 레이피어 동작 아홉 개(chain1~3 = 이어 치기 판, link1~2 = 움직이며 이어 칠 때 상체, move_*)의 관절 값 → KeyframeSequence(.rbxmx) → 그룹 소유 애니메이션으로 올림.
#   python scripts/rapier/make_anims.py                      → exports/anims/Rapier_*.rbxmx 만 만들고 되읽어 검사
#   python scripts/rapier/make_anims.py upload [Walk Idle …] → 올리고 exports/texture_ids.json 의 "RapierAnims" 에 ID 기록 (이름을 적으면 그것만. 올릴 때마다 새 ID 가 생기므로 CombatConfig·MovementConfig 의 ID 도 바꿀 것)
# 키 사이는 곧게(Linear) 이음 — '키로 남길 프레임' 을 고를 때 그렇게 이어질 것으로 계산했기 때문. 들기(Hold)·이어 가기(Link)는 상체만: 다리 칸은 아예 없고 골반은 무게 0 이라 점프·낙하 동작이 다리를 맡는다.
import json, os, sys, uuid
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from pose import J, frm, ROOT, HERE
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from anim_kit import TREE

PART = {c: j for j, (_, c, _, _) in J.items()}      # 부위 → 관절
CLIP = {  # 이름: (json, 되풀이, 우선순위(표시용, 게임 코드가 다시 정함), 마커 {프레임: 이름})
    "Attack1": ("chain1", False, 3, {10: "TrailStart", 17: "TrailEnd"}), "Attack2": ("chain2", False, 3, {10: "TrailStart", 17: "TrailEnd"}), "Attack3": ("chain3", False, 3, {10: "TrailStart", 17: "TrailEnd"}),
    "Flurry": ("flurry", False, 3, {6: "TrailStart", 9: "TrailEnd", 12: "TrailStart", 15: "TrailEnd", 18: "TrailStart", 21: "TrailEnd", 31: "TrailStart", 38: "TrailEnd"}),      # 2번 스킬 (flurry.py)
    "Link1": ("link1", False, 3, {}), "Link2": ("link2", False, 3, {}),      # 움직이며 이어 칠 때 상체만
    "Idle": ("move_idle", True, 2, {}), "Hold": ("move_hold", True, 2, {}), "Walk": ("move_walk", True, 0, {}), "Sprint": ("move_sprint", True, 1, {})}
HIT = 16                                              # 맞는 순간은 꼭 키로 남김


def build(name):
    src, looped, prio, marks = CLIP[name]; d = json.load(open(os.path.join(HERE, src + ".json"), encoding="utf-8")); F = d["프레임"]
    ks = sorted(set(d["키로 남길 프레임"]) | set(marks) | ({HIT} if name.startswith("Attack") else set())); upper = name == "Hold" or name.startswith("Link"); n = [0]
    def ref(): n[0] += 1; return f"RBX{n[0]}"
    def cf(p, R): return '<CoordinateFrame name="CFrame"><X>%.6g</X><Y>%.6g</Y><Z>%.6g</Z>' % tuple(p) + "".join(f"<R{i}{j}>{R[i][j]:.7f}</R{i}{j}>" for i in range(3) for j in range(3)) + "</CoordinateFrame>"
    def pose(part, f):
        off = part == "HumanoidRootPart" or (upper and part == "LowerTorso"); R = np.eye(3) if off else frm(f["joints"][PART[part]]); p = f["root"] if part == "LowerTorso" and not off else (0, 0, 0)
        kids = "".join(pose(c, f) for c in TREE.get(part, []) if not (upper and "Leg" in c))
        return f'<Item class="Pose" referent="{ref()}"><Properties><string name="Name">{part}</string>{cf(p, R)}<token name="EasingDirection">0</token><token name="EasingStyle">0</token><float name="Weight">{0 if off else 1}</float></Properties>{kids}</Item>\n'
    out = [f'<roblox version="4"><Item class="KeyframeSequence" referent="{ref()}"><Properties><string name="Name">Rapier_{name}</string><bool name="Loop">{str(looped).lower()}</bool><token name="Priority">{prio}</token></Properties>']
    for i in ks:
        m = f'<Item class="KeyframeMarker" referent="{ref()}"><Properties><string name="Name">{marks[i]}</string><string name="Value"></string></Properties></Item>' if i in marks else ""
        out.append(f'<Item class="Keyframe" referent="{ref()}"><Properties><string name="Name">Keyframe</string><float name="Time">{F[i]["t"]:.6g}</float></Properties>\n{pose("HumanoidRootPart", F[i])}{m}</Item>')
    p = os.path.join(ROOT, "exports", "anims", f"Rapier_{name}.rbxmx"); os.makedirs(os.path.dirname(p), exist_ok=True); s = "\n".join(out) + "</Item></roblox>"; open(p, "w", encoding="utf-8").write(s)
    import xml.etree.ElementTree as ET; r = ET.fromstring(s); assert len([x for x in r.iter("Item") if x.get("class") == "Keyframe"]) == len(ks)
    print(f"{name}: 키 {len(ks)}장, 길이 {F[ks[-1]]['t']:.3f}초, 부위 {len({x.text for q in r.iter('Item') if q.get('class') == 'Pose' for x in q.find('Properties') if x.get('name') == 'Name'})}개, {len(s) // 1024}KB"); return p


def upload(name):
    from upload_images import _req, wait, GROUP, API
    key = os.environ["ROBLOX_API_KEY"]; path = os.path.join(ROOT, "exports", "anims", f"Rapier_{name}.rbxmx"); b = uuid.uuid4().hex
    req = {"assetType": "Animation", "displayName": f"Rapier_{name}", "description": "rapier animation", "creationContext": {"creator": {"groupId": GROUP}}}
    body = (f'--{b}\r\nContent-Disposition: form-data; name="request"\r\nContent-Type: application/json\r\n\r\n{json.dumps(req)}\r\n--{b}\r\nContent-Disposition: form-data; name="fileContent"; filename="Rapier_{name}.rbxmx"\r\nContent-Type: model/x-rbxm\r\n\r\n').encode() + open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    try: op = _req("POST", API + "assets", key, body, "multipart/form-data; boundary=" + b); return (name, *wait(op.get("operationId") or op["path"].split("/")[-1], key))
    except Exception as e: return name, None, str(e)


if __name__ == "__main__":
    a = sys.argv[1:]; pick = [n for n in CLIP if n in a] or list(CLIP); [build(n) for n in pick]
    if "upload" in a:
        from upload_images import JSON_PATH
        res = list(ThreadPoolExecutor(3).map(upload, pick)); db = json.load(open(JSON_PATH, encoding="utf-8")); ids = db.setdefault("RapierAnims", {})
        for n, i, st in res: print(n, i, st); ids.update({n: str(i)} if i else {})
        json.dump(db, open(JSON_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

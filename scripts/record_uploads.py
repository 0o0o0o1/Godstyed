# MCP open_cloud_invoke 로 올린 그림 번호를 Claude 대화 기록(jsonl)에서 뽑아 exports/texture_ids.json 에 적음 (로컬 ROBLOX_API_KEY 가 안 될 때, 손으로 옮겨 적지 않게)
#   python scripts/record_uploads.py <묶음키> [대화 기록.jsonl]      displayName 이 "<묶음키>_<재질>_<채널>" 인 것만. 기록을 안 주면 가장 최근 것.
#   operations/<ID> 를 GET 한 결과가 대화에 있어야 함. 승인(Approved) 안 된 것은 알려 줌.
import sys, os, re, glob, json, collections
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "texture_ids.json")
key = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else max(glob.glob(os.path.expanduser("~/.claude/projects/D--god/*.jsonl")), key=os.path.getmtime)
t = open(src, encoding="utf-8").read().replace('\\"', '"')
d = json.load(open(P, encoding="utf-8"), object_pairs_hook=collections.OrderedDict); g = d.setdefault(key, collections.OrderedDict()); seen, bad = {}, []
for aid, mat, ch, st in re.findall(r'"assetId":"(\d+)","displayName":"%s_(\w+?)_(Color|Normal|Roughness|Metalness)".{0,200}?"moderationState":"(\w+)"' % re.escape(key), t):
    seen[(mat, ch)] = (aid, st)
for (mat, ch), (aid, st) in sorted(seen.items()):
    g.setdefault(mat, collections.OrderedDict())[ch] = aid
    if st != "Approved":
        bad.append((mat, ch, st))
json.dump(d, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("적음 %d, 승인 안 됨 %s" % (len(seen), bad or "없음"))

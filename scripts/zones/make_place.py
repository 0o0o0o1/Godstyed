# 구역 FBX 와 놓기 코드를 올림: python scripts/zones/make_place.py <이름> [--lua]   (--lua = 모델은 그대로, 코드만)
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", ".."); E = os.path.join(R, "exports", "zones"); n = sys.argv[1]; J = os.path.join(R, "exports", "texture_ids.json")
run = lambda *a: subprocess.Popen([sys.executable, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
known = ("Zone_%s" % n) in json.load(open(J, encoding="utf-8")).get("_models", {}); pm = None       # 번호를 이미 알면 모델과 코드를 동시에 올림 (번호 파일은 겹쳐 쓰지 않게 코드 쪽을 나중에 저장)
if "--lua" not in sys.argv:
    pm = run(os.path.join(R, "scripts", "upload_models.py"), os.path.join(E, "Zone_%s.fbx" % n))
    if not known: print(pm.communicate()[0][-300:]); pm = None
ids = json.load(open(J, encoding="utf-8")); I = json.load(open(os.path.join(E, "%s_info.json" % n), encoding="utf-8")); num = lambda v: ", ".join("%g" % round(q, 4) for q in v); keys = {m[2] for m in I["meshes"]}
def tex(k):
    g, cn, nn, rn, mn, tone, _ = I["skin"][k]; q = lambda a, ch: a if a and a.isdigit() else str(ids[g][a][ch]) if a and ch in ids.get(g, {}).get(a, {}) else "false"; return "%s = { %s, %s, %s, %s, RGB(%s) }," % (k, q(cn, "Color"), q(nn, "Normal"), q(rn, "Roughness"), q(mn, "Metalness"), num(tone))
rep = {"NAME": '"%s", %d' % (I["extra"]["folder"], int(ids["_models"]["Zone_%s" % n])), "SKIN": "\n\t".join(tex(k) for k in sorted(keys) if k in I["skin"]), "MAT": "\n\t".join('%s = { Enum.Material.%s, "%s", RGB(%s) },' % (k, *I["mat"][k][:2], num(I["mat"][k][2])) for k in sorted(keys) if k in I["mat"]),
       "MESH": "\n\t".join('{ "%s", "%s", "%s", V(%s), %s },' % (a, b, k, num(c), "false" if k in I["noshadow"] else "true") for a, b, k, c in I["meshes"]), "COLS": "\n\t".join('{ "%s", { %s }, V(%s) },' % (a, num(b), num(c)) for a, b, c in I["cols"]),
       "ITEMS": "\n\t".join('{ "%s", "%s", "%s", %s },' % (*i[:3], num(i[3:])) for i in I["items"]), "UNDER": " ".join("{ %s }," % num(u) for u in I.get("under", [])), "REPL": ", ".join('"%s"' % p for p in I["extra"].get("replace", []))}
s = open(os.path.join(H, "place.lua"), encoding="utf-8").read()
for k, v in rep.items(): assert s.count("--@%s@" % k) == 1, k; s = s.replace("--@%s@" % k, v)
o = os.path.join(E, "place_%s.lua" % n); open(o, "w", encoding="utf-8", newline="\n").write(s)
pl = run(os.path.join(R, "scripts", "upload_luau.py"), "Zone_" + n, o)
for p in (pl, pm):
    if p: print(p.communicate()[0][-200:].strip())

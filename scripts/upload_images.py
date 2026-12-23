# 이미지 여러 장을 그룹 소유로 한 번에 업로드 → 승인 확인 → exports/texture_ids.json 기록 (크레딧 절약용, CLAUDE.md 참고)
#
#   python scripts/upload_images.py <묶음키> <png 파일 또는 폴더...> [--prefix Office_] [--lua] [--dry-run]
#
#   예) python scripts/upload_images.py Office exports/textures/office/decal_*.png --prefix Office_ --lua
#
# - API 키: 환경 변수 ROBLOX_API_KEY (사용자가 직접 넣음. 권한 = Assets read/write, 그룹 597081155 에 대해).
#     PowerShell 한 번만:  [Environment]::SetEnvironmentVariable("ROBLOX_API_KEY", "<키>", "User")  → 새 터미널부터 적용
# - 파일 이름 "<재질>_<채널>.png" → json[묶음키][재질][채널] = 에셋 ID  (채널 없는 이름은 "Id").
#   이미 있는 값은 덮어씀 (다시 구운 텍스처 올릴 때 그대로 쓰면 됨).
# - 출력은 파일마다 한 줄 + 실패 목록만 (대화에 긴 결과가 쌓이지 않게). --lua 는 SurfaceAppearance 용 Luau 표 한 줄.
import sys, os, json, time, uuid, glob, collections, urllib.request, urllib.error
from progress import track, Progress      # 진행 막대 창 (scripts/progress.py)

GROUP = "597081155"
API = "https://apis.roblox.com/assets/v1/"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
JSON_PATH = os.path.join(ROOT, "exports", "texture_ids.json")


def _req(method, url, key, body=None, ctype=None):
    h = {"x-api-key": key}
    if ctype:
        h["Content-Type"] = ctype
    for attempt in range(4):
        try:
            r = urllib.request.Request(url, data=body, headers=h, method=method)
            with urllib.request.urlopen(r, timeout=120) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:200]
            if e.code >= 500 or e.code == 429:
                time.sleep(2 + attempt * 3)
                continue
            raise RuntimeError("%d %s" % (e.code, msg))
        except urllib.error.URLError:
            time.sleep(2 + attempt * 3)
    raise RuntimeError("재시도 4번 실패")


CHANNELS = {"Color", "Normal", "Roughness", "Metalness", "Emissive"}


def _split(stem):
    """band_Color → (band, Color), decal_ceil_hole → (decal_ceil_hole, Id)."""
    if "_" in stem and stem.rsplit("_", 1)[1] in CHANNELS:
        return tuple(stem.rsplit("_", 1))
    return stem, "Id"


def upload(path, name, key):
    req = {"assetType": "Image", "displayName": name, "description": "texture",
           "creationContext": {"creator": {"groupId": GROUP}}}
    b = uuid.uuid4().hex
    with open(path, "rb") as f:
        data = f.read()
    body = (("--%s\r\nContent-Disposition: form-data; name=\"request\"\r\nContent-Type: application/json\r\n\r\n%s\r\n" % (b, json.dumps(req))).encode()
            + ("--%s\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"%s\"\r\nContent-Type: image/png\r\n\r\n" % (b, os.path.basename(path))).encode()
            + data + ("\r\n--%s--\r\n" % b).encode())
    return _req("POST", API + "assets", key, body, "multipart/form-data; boundary=" + b)["operationId"]


def wait(op, key, limit=180):
    t0 = time.time()
    while time.time() - t0 < limit:
        r = _req("GET", API + "operations/" + op, key)
        if r.get("done"):
            resp = r.get("response", {})
            return resp.get("assetId"), resp.get("moderationResult", {}).get("moderationState", "?")
        time.sleep(2)
    return None, "timeout"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else True) for a in sys.argv[1:] if a.startswith("--")}
    if "--prefix" in sys.argv:
        i = sys.argv.index("--prefix"); flags["--prefix"] = sys.argv[i + 1]
        if sys.argv[i + 1] in args:
            args.remove(sys.argv[i + 1])
    if len(args) < 2:
        print(__doc__ or open(__file__, encoding="utf-8").read().split("import")[0]); sys.exit(1)
    group_key, targets = args[0], args[1:]
    prefix = flags.get("--prefix", group_key + "_")
    files = []
    for t in targets:
        if os.path.isdir(t):
            files += sorted(glob.glob(os.path.join(t, "*.png")))
        else:
            files += sorted(glob.glob(t))
    if not files:
        print("파일 없음"); sys.exit(1)
    if "--dry-run" in flags:
        for f in files:
            print("올릴 것:", prefix + os.path.splitext(os.path.basename(f))[0])
        return
    key = os.environ.get("ROBLOX_API_KEY")
    if not key:
        print("ROBLOX_API_KEY 환경 변수가 없음 — 사용자가 직접 넣어야 함 (파일 맨 위 설명)."); sys.exit(2)

    ops = []
    for f in track(files, "이미지 올리기 " + group_key, os.path.basename):      # 먼저 전부 보내고
        stem = os.path.splitext(os.path.basename(f))[0]
        try:
            ops.append((stem, upload(f, prefix + stem, key)))
        except Exception as e:
            ops.append((stem, None)); print("업로드 실패", stem, e)
    d = json.load(open(JSON_PATH, encoding="utf-8"), object_pairs_hook=collections.OrderedDict) if os.path.exists(JSON_PATH) else collections.OrderedDict()
    grp = d.setdefault(group_key, collections.OrderedDict())
    ok, bad = 0, []
    bar = Progress("승인 확인 " + group_key, len(ops), stall=200)      # wait 가 한 장에 최대 180초
    for stem, op in ops:                                 # 그다음 결과 모음
        bar.now(stem)
        if not op:
            bad.append(stem); bar.step(ok=False); continue
        aid, state = wait(op, key)
        mat, ch = _split(stem)
        if aid:                                          # 검토 중(Reviewing)이어도 ID 는 기록 (나중에 승인됨, 다시 올리면 중복)
            grp.setdefault(mat, collections.OrderedDict())[ch] = str(aid)
            print(stem, aid, "" if state == "Approved" else state)
        if aid and state == "Approved":
            ok += 1
        else:
            bad.append("%s(%s)" % (stem, state))
        bar.step(ok=bool(aid))
    bar.done()
    json.dump(d, open(JSON_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("완료 %d / %d, 실패: %s" % (ok, len(ops), ", ".join(bad) or "없음"))
    if "--lua" in flags:
        mats = sorted({_split(s)[0] for s, _ in ops})
        print("{" + ",".join('["%s"]={%s}' % (m, ",".join('%s="rbxassetid://%s"' % (c, i) for c, i in grp.get(m, {}).items() if not c.startswith("_")))
                             for m in mats if isinstance(grp.get(m), dict)) + "}")


if __name__ == "__main__":
    main()

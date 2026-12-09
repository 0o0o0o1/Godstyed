# FBX 여러 개를 그룹 소유 모델 에셋으로 한 번에 올림 (같은 이름이 있으면 새 버전으로 갱신) → exports/texture_ids.json "_models" 에 기록.
#
#   python scripts/upload_models.py exports/wreck/Wreck_Sedan_*.fbx
#
# - API 키: 환경 변수 ROBLOX_API_KEY (upload_images.py 와 같음). 이름 = 파일 이름(확장자 뺌).
# - Studio 쪽: insert_asset(ID) 또는 InsertService:LoadAsset(ID) → 모델 안 MeshPart 이름 = Blender 오브젝트 이름.
import sys, os, json, uuid, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upload_images import _req, wait, GROUP, API, JSON_PATH


def upload(path, key, ids):
    name = os.path.splitext(os.path.basename(path))[0]
    data = open(path, "rb").read()
    old = ids.get(name)
    req = {"assetType": "Model", "displayName": name, "description": "Town2 wreck kit"}
    if old:
        req["assetId"] = old
    else:
        req["creationContext"] = {"creator": {"groupId": GROUP}}
    b = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"request\"\r\nContent-Type: application/json\r\n\r\n%s\r\n" % (b, json.dumps(req))).encode()
            + ("--%s\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"%s.fbx\"\r\nContent-Type: model/fbx\r\n\r\n" % (b, name)).encode()
            + data + ("\r\n--%s--\r\n" % b).encode())
    url = API + ("assets/%s?updateMask=displayName" % old if old else "assets")
    op = _req("PATCH" if old else "POST", url, key, body, "multipart/form-data; boundary=" + b)
    op = op.get("operationId") or op.get("path", "").split("/")[-1]
    aid, state = wait(op, key, limit=300)
    aid = aid or old
    return name, aid, state


def main():
    key = os.environ["ROBLOX_API_KEY"]
    files = []
    for a in sys.argv[1:]:
        files += sorted(glob.glob(a)) or [a]
    db = json.load(open(JSON_PATH, encoding="utf-8")) if os.path.exists(JSON_PATH) else {}
    ids = db.setdefault("_models", {})
    fails = []
    for f in files:
        try:
            name, aid, state = upload(f, key, ids)
            if aid:
                ids[name] = aid
                json.dump(db, open(JSON_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("%s: %s (%s)" % (name, aid, state))
        except Exception as e:
            fails.append("%s: %s" % (f, e))
    if fails:
        print("실패:", *fails, sep="\n  ")


if __name__ == "__main__":
    main()

# 큰 Luau 파일을 그룹 소유 모델 에셋(StringValue 하나)으로 올림 → Studio 에서 받아 loadstring 으로 실행.
# execute_luau 에 수만 자를 대화로 붙여 넣지 않으려고 만듦 (Studio HttpService 는 localhost·github 가 막혀 있음).
#
#   python scripts/upload_luau.py <이름> <lua 파일>
#
# - 처음엔 새 에셋, 다음부터는 같은 이름이면 새 버전으로 갱신 (ID 는 exports/texture_ids.json 의 "_luau" 에 기록).
# - Studio 쪽:  local m = game:GetService("InsertService"):LoadAsset(<ID>) ; local s = m:FindFirstChildWhichIsA("StringValue", true).Value
#               return loadstring(s)()     (LoadAsset 은 최신 버전을 받음)
import sys, os, json, uuid
from xml.sax.saxutils import escape
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upload_images import _req, wait, GROUP, API, JSON_PATH

def rbxmx(name, src):
    return ('<roblox version="4"><Item class="StringValue" referent="RBX0"><Properties>'
            '<string name="Name">%s</string><string name="Value">%s</string>'
            '</Properties></Item></roblox>' % (escape(name), escape(src))).encode("utf-8")

def main():
    name, path = sys.argv[1], sys.argv[2]
    if "--file" in sys.argv:  # 키가 거절될 때: exports/<이름>.rbxmx 만 만들고 MCP open_cloud_invoke 로 올림 (files 의 contentType 은 꼭 "model/x-rbxm")
        out = os.path.join(os.path.dirname(os.path.abspath(JSON_PATH)), name + ".rbxmx")
        open(out, "wb").write(rbxmx(name, open(path, encoding="utf-8").read()))
        print(out); return
    key = os.environ["ROBLOX_API_KEY"]
    data = rbxmx(name, open(path, encoding="utf-8").read())
    db = json.load(open(JSON_PATH, encoding="utf-8")) if os.path.exists(JSON_PATH) else {}
    ids = db.setdefault("_luau", {})
    b = uuid.uuid4().hex
    old = ids.get(name)
    req = {"assetType": "Model", "displayName": name, "description": "luau"}
    if not old:
        req["creationContext"] = {"creator": {"groupId": GROUP}}
    else:
        req["assetId"] = old
    body = (("--%s\r\nContent-Disposition: form-data; name=\"request\"\r\nContent-Type: application/json\r\n\r\n%s\r\n" % (b, json.dumps(req))).encode()
            + ("--%s\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"%s.rbxmx\"\r\nContent-Type: model/x-rbxm\r\n\r\n" % (b, name)).encode()
            + data + ("\r\n--%s--\r\n" % b).encode())
    url = API + ("assets/%s" % old if old else "assets")
    if old:
        url += "?updateMask=displayName"
    op = _req("PATCH" if old else "POST", url, key, body, "multipart/form-data; boundary=" + b)
    op = op.get("operationId") or op.get("path", "").split("/")[-1]
    aid, state = wait(op, key)
    aid = aid or old
    if aid:
        ids[name] = aid
        json.dump(db, open(JSON_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{name}: {aid} ({state}), {len(data)} 바이트")

if __name__ == "__main__":
    main()

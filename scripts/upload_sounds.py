# 소리 여러 개를 그룹 소유로 한 번에 업로드 → 승인 확인 → exports/texture_ids.json 기록 (upload_images.py 의 소리판)
#   python scripts/upload_sounds.py <묶음키> <wav·ogg·mp3 파일...> [--prefix Rapier_]
#   json[묶음키][파일 이름] = 에셋 ID. 이미 올린 이름은 덮어씀. 한 달에 올릴 수 있는 수가 정해져 있으니 고른 것만 올릴 것
import sys, os, json, uuid
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upload_images import _req, wait, GROUP, API, JSON_PATH
TYPE = {".wav": "audio/wav", ".ogg": "audio/ogg", ".mp3": "audio/mpeg", ".flac": "audio/flac"}

def one(path, prefix, key):
    stem, ext = os.path.splitext(os.path.basename(path))
    req = {"assetType": "Audio", "displayName": prefix + stem, "description": "game sound effect", "creationContext": {"creator": {"groupId": GROUP}}}
    b = uuid.uuid4().hex
    body = (("--%s\r\nContent-Disposition: form-data; name=\"request\"\r\nContent-Type: application/json\r\n\r\n%s\r\n" % (b, json.dumps(req))).encode()
            + ("--%s\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"%s\"\r\nContent-Type: %s\r\n\r\n" % (b, stem + ext, TYPE[ext.lower()])).encode()
            + open(path, "rb").read() + ("\r\n--%s--\r\n" % b).encode())
    try:
        aid, state = wait(_req("POST", API + "assets", key, body, "multipart/form-data; boundary=" + b)["operationId"], key)
    except Exception as e:
        return stem, None, str(e)
    return stem, aid, state

def main():
    a = sys.argv[1:]; prefix = ""
    if "--prefix" in a: i = a.index("--prefix"); prefix = a[i + 1]; del a[i:i + 2]
    key = os.environ.get("ROBLOX_API_KEY")
    if len(a) < 2 or not key: print("쓰는 법은 파일 맨 위 / ROBLOX_API_KEY 필요"); sys.exit(2)
    with ThreadPoolExecutor(3) as ex: got = list(ex.map(lambda p: one(p, prefix, key), a[1:]))
    d = json.load(open(JSON_PATH, encoding="utf-8")); g = d.setdefault(a[0], {})
    for stem, aid, state in got:
        print(stem, aid, state)
        if aid: g[stem] = str(aid)
    json.dump(d, open(JSON_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__": main()

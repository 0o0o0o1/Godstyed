# 배포 묶음 시험: 가짜 Claude 폴더에 설치 → 다시 설치 → 훅 부르기 → 지우기.  python scripts/tests/test_progress_install.py <zip>
import sys, os, json, time, subprocess, tempfile, zipfile, shutil
T = os.path.realpath(tempfile.mkdtemp(prefix="progress_inst_")); Z = os.path.join(T, "받은 폴더"); C = os.path.join(T, "홍 길동", ".claude"); os.makedirs(C); SET = os.path.join(C, "settings.json")
with zipfile.ZipFile(sys.argv[1]) as z: z.extractall(Z); print(sorted(z.namelist()))
Z = os.path.join(Z, "진행막대"); D = os.path.join(C, "skills", "progress-bar")
env = {k: v for k, v in os.environ.items() if not k.startswith(("PROGRESS_", "CLAUDE"))}; env.update(CLAUDE_CONFIG_DIR=C, PROGRESS_HIDDEN="1", PYTHONIOENCODING="utf-8")
def go(*a, inp=b"\n", **k): r = subprocess.run(a, cwd=T, env=env, input=inp, capture_output=True, timeout=90, **k); return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")
def bat(n): return go("cmd", "/d", "/c", os.path.join(Z, n))
def load(): return json.load(open(SET, encoding="utf-8"))
def ck(name, ok, info=""): print("통과" if ok else "실패", name, "" if ok else info); BAD.append(name) if not ok else None
BAD = []
mine = {"model": "x", "한글": "그대로", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo 내 훅"}]}, {"hooks": [{"type": "command", "command": 'py -B "C:/x/skills/progress-bar/progress.py" hook'}]}], "PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "echo a"}]}]}}
clean = json.loads(json.dumps(mine)); del clean["hooks"]["Stop"][1]
json.dump(mine, open(SET, "w", encoding="utf-8-sig"), ensure_ascii=False)
r = bat("설치.bat"); ck("설치", r[0] == 0 and "설치가 끝났습니다" in r[1] and "고장" not in r[1], r); print(r[1])
s = load(); n = lambda s: sum("progress-bar" in json.dumps(g, ensure_ascii=False) for v in s["hooks"].values() for g in v); ck("훅 9개", n(s) == 9, n(s)); ck("내 설정 그대로", s["한글"] == "그대로" and s["hooks"]["Stop"][0] == mine["hooks"]["Stop"][0] and s["hooks"]["PreToolUse"][0] == mine["hooks"]["PreToolUse"][0])
a = open(SET, "rb").read(); r = bat("설치.bat"); ck("다시 설치해도 같음", r[0] == 0 and open(SET, "rb").read() == a, r)
md = open(os.path.join(D, "SKILL.md"), encoding="utf-8").read(); ck("설명서 채워짐", "{{" not in md and md.startswith("---\nname: progress-bar"))
h = s["hooks"]["PreToolUse"][1]["hooks"][0]; t = time.time()
for ev, k in (("UserPromptSubmit", {"prompt": "시험"}), ("PreToolUse", {"tool_name": "Bash", "tool_input": {}, "tool_use_id": "1"})): r = go(h["command"], *h["args"], inp=json.dumps(dict(k, hook_event_name=ev, session_id="s1")).encode()); ck("훅 " + ev, r == (0, "", ""), r)
print("훅 한 번 %.2f초" % ((time.time() - t) / 2)); r = go(h["command"], h["args"][1], "status"); ck("기록이 설치 폴더에 남음", "시험 | Claude 일하는 중" in r[1] and os.path.isdir(os.path.join(D, "_progress")), r)
r = bat("점검.bat"); ck("점검", r[0] == 0 and "[정상]" in r[1], r); print(r[1])
r = bat("지우기.bat"); ck("지우기", r[0] == 0 and not os.path.exists(D), r); ck("설정이 처음대로", load() == clean, load()); r = bat("지우기.bat"); ck("두 번 지워도 됨", r[0] == 0, r)
for bad in ("{깨짐", '{"hooks": []}', '{"hooks": {"Stop": 3}}', "[]"):
    open(SET, "w", encoding="utf-8").write(bad); r = bat("설치.bat"); ck("이상한 설정은 안 건드림 " + bad, r[0] == 1 and open(SET, encoding="utf-8").read() == bad, r)
bat("지우기.bat"); open(SET, "w").close(); r = bat("설치.bat"); ck("빈 설정", r[0] == 0 and n(load()) == 9, r); bat("지우기.bat"); os.remove(SET); r = bat("설치.bat"); ck("설정 파일 없음", r[0] == 0 and n(load()) == 9, r); bat("지우기.bat"); ck("남은 것 없음", not os.path.exists(D) and "hooks" not in load())
shutil.rmtree(T, ignore_errors=True); print("모두 통과" if not BAD else "실패: %s" % BAD); sys.exit(len(BAD))

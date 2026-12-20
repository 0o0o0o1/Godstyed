# 진행 막대 설치 / 지우기(--remove). Claude 설정 폴더에 스킬을 넣고 settings.json 에 훅을 덧붙인다.
import sys, os, json, shutil, time, subprocess
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
DEST = os.path.join(BASE, "skills", "progress-bar")
SET = os.path.join(BASE, "settings.json")
EVENTS = ("UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionRequest", "Stop", "StopFailure", "SessionEnd")


def works(cmd):
    try:
        return subprocess.run([cmd, "-c", "import tkinter"], capture_output=True, timeout=30).returncode == 0
    except Exception:
        return False


def main():
    remove = "--remove" in sys.argv
    if os.name != "nt":
        print("윈도우에서만 됩니다."); return 1
    py = next((c for c in ("python", "py") if works(c)), None)
    if not py and not remove:
        print("파이썬에 창을 띄우는 부분(tkinter)이 없습니다. python.org 에서 파이썬을 다시 설치해 주세요."); return 1
    conf = {}
    if os.path.exists(SET):
        try:
            conf = json.load(open(SET, encoding="utf-8-sig"))
            if not isinstance(conf, dict) or not isinstance(conf.get("hooks", {}), dict): raise ValueError
        except ValueError:
            print("설정 파일을 읽을 수 없어 아무것도 바꾸지 않았습니다: " + SET); return 1
        shutil.copy2(SET, SET + ".backup-" + time.strftime("%Y%m%d-%H%M%S"))
    hooks = conf.setdefault("hooks", {})
    for ev in list(hooks):                                   # 전에 넣은 것만 뺌 (다른 훅은 그대로)
        for g in hooks[ev]:
            g["hooks"] = [h for h in g.get("hooks", []) if "progress-bar/progress.py" not in h.get("command", "")]
        hooks[ev] = [g for g in hooks[ev] if g["hooks"]]
        if not hooks[ev]: del hooks[ev]
    script = os.path.join(DEST, "progress.py").replace("\\", "/")
    if remove:
        if not hooks: del conf["hooks"]
        shutil.rmtree(DEST, ignore_errors=True)
    else:
        os.makedirs(DEST, exist_ok=True)
        shutil.copy2(os.path.join(HERE, "progress.py"), DEST)
        s = open(os.path.join(HERE, "SKILL.md"), encoding="utf-8").read()
        s = s.replace("{{RUN}}", '%s "%s"' % (py, script)).replace("{{DIR}}", os.path.dirname(script))
        open(os.path.join(DEST, "SKILL.md"), "w", encoding="utf-8", newline="\n").write(s)
        for ev in EVENTS:
            g = {"hooks": [{"type": "command", "command": '%s -B "%s" hook' % (py, script), "async": True, "timeout": 15}]}
            if "Tool" in ev or ev == "PermissionRequest": g["matcher"] = "*"
            hooks.setdefault(ev, []).append(g)
    os.makedirs(BASE, exist_ok=True)
    tmp = SET + ".tmp"
    json.dump(conf, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.replace(tmp, SET)
    print("지웠습니다." if remove else "설치가 끝났습니다. Claude 앱에서 Code 탭의 새 대화를 열고 아무 말이나 보내면 오른쪽 아래에 창이 뜹니다.")
    return 0


sys.exit(main())

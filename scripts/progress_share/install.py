# 진행 막대 설치 / 지우기(--remove) / 점검(--check). Claude 설정 폴더에 스킬을 넣고 settings.json 에 훅을 덧붙인다.
import sys, os, json, shutil, time, subprocess, glob, re
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"))
DEST = os.path.join(BASE, "skills", "progress-bar")
FILES = ("progress.py", "progress_window.py", "progress_text.py")
EVENTS = ("UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionRequest", "PermissionDenied", "Stop", "StopFailure", "SessionEnd")
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import progress_text
KO = progress_text.lang() == "ko"


def say(ko, en): print(ko if KO else en)


def ours(h):
    """우리가 넣은 훅인지 (1.x 의 한 줄짜리 포함)."""
    if not isinstance(h, dict): return False
    a = h.get("args")
    return "progress-bar/progress.py" in " ".join([str(h.get("command", ""))] + [str(x) for x in (a if isinstance(a, list) else [])]).replace("\\", "/")


def python_ok(exe):
    try:
        return subprocess.run([exe, "-c", "import sys, tkinter; tkinter.Tcl(); sys.exit(sys.version_info < (3, 11))"], capture_output=True, stdin=subprocess.DEVNULL, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def find_python():
    """창을 띄울 수 있는 파이썬의 전체 경로 (나중에 PATH 가 바뀌어도 되게)."""
    c = [sys.executable] + [os.path.join(d.strip('"'), "python.exe") for d in os.environ.get("PATH", "").split(os.pathsep) if d]
    return next((p for p in dict.fromkeys(os.path.normpath(x) for x in c if x) if os.path.lexists(p) and python_ok(p)), None)


def write(path, text):
    """쓰다 멈춰도 파일이 깨지지 않게 옆에 다 쓴 뒤 바꿔치기."""
    path = os.path.realpath(path); tmp = "%s.%d.tmp" % (path, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="\n") as f: f.write(text)
    for i in range(30):
        try:
            os.replace(tmp, path); return
        except PermissionError:
            time.sleep(0.1)
    os.remove(tmp); raise PermissionError(path)


def installed(*a, quiet=True):
    p = os.path.join(DEST, "progress.py")
    if not os.path.exists(p): return None
    try:
        return subprocess.run([sys.executable, "-B", p, *a], capture_output=quiet, stdin=subprocess.DEVNULL, timeout=90).returncode
    except (OSError, subprocess.TimeoutExpired):
        return None


def settings(add):
    """settings.json 에서 우리 훅만 빼고, add 가 있으면 새로 넣는다. 다른 설정은 그대로."""
    path, conf, raw = os.path.join(BASE, "settings.json"), {}, None
    if os.path.exists(path):
        with open(path, encoding="utf-8-sig") as f: raw = f.read()
        conf = json.loads(raw) if raw.strip() else {}
    hooks = conf.get("hooks") if isinstance(conf, dict) else None
    if not isinstance(conf, dict) or not isinstance(hooks, (dict, type(None))) or any(not isinstance(v, list) for v in (hooks or {}).values()): raise ValueError
    hooks = dict(hooks or {})
    for ev in list(hooks):
        new = []
        for g in hooks[ev]:
            if isinstance(g, dict) and isinstance(g.get("hooks"), list) and any(ours(h) for h in g["hooks"]):
                g = dict(g, hooks=[h for h in g["hooks"] if not ours(h)])
                if not g["hooks"]: continue
            new.append(g)
        if new or not hooks[ev]: hooks[ev] = new
        else: del hooks[ev]
    if add:
        for ev in EVENTS:
            g = {"hooks": [{"type": "command", "command": add, "args": ["-B", os.path.join(DEST, "progress.py"), "hook"], "async": True, "timeout": 15}]}
            if "Tool" in ev or ev.startswith("Permission"): g["matcher"] = "*"
            hooks.setdefault(ev, []).append(g)
    if hooks or "hooks" in conf and not add and conf["hooks"] == {}: conf["hooks"] = hooks
    else: conf.pop("hooks", None)
    text = json.dumps(conf, ensure_ascii=False, indent=2) + "\n"
    if raw is None and not add: return
    if raw is not None and json.loads(raw or "{}") == conf: return                          # 바뀐 것 없음
    if raw is not None:
        shutil.copy2(path, path + ".backup-" + time.strftime("%Y%m%d-%H%M%S"))
        old = sorted(p for p in glob.glob(glob.escape(path) + ".backup-*") if re.search(r"\.backup-\d{8}-\d{6}$", p))
        for p in old[:-3]: os.remove(p)
    write(path, text)


def main():
    if os.name != "nt":
        say("윈도우에서만 됩니다.", "This only works on Windows."); return 1
    if "--check" in sys.argv:
        r = installed("doctor", quiet=False)
        if r is None: say("아직 설치되지 않았습니다. 설치.bat 을 먼저 눌러 주세요.", "Not installed yet. Run 설치.bat first."); return 1
        return r
    remove = "--remove" in sys.argv
    py = None if remove else find_python()
    if not remove and not py:
        say("파이썬 3.11 이상(tkinter 포함)이 없습니다. python.org 에서 새 파이썬을 설치한 뒤 다시 눌러 주세요.", "Python 3.11 or later with tkinter was not found. Install it from python.org and try again."); return 1
    if not remove and any(not os.path.exists(os.path.join(HERE, n)) for n in FILES):
        say("파일이 빠졌습니다. 압축을 다시 풀고 그 폴더 안에서 눌러 주세요.", "Files are missing. Extract the zip again and run it from there."); return 1
    os.makedirs(BASE, exist_ok=True)
    try:
        if remove: settings(None)
    except (ValueError, OSError):
        say("설정 파일을 읽거나 쓸 수 없어 아무것도 바꾸지 않았습니다: ", "Could not read or write the settings file; nothing was changed: "); print(os.path.join(BASE, "settings.json")); return 1
    if remove:
        installed("close")                                         # 떠 있는 창이 기록 폴더를 붙잡고 있음
        for i in range(20):
            shutil.rmtree(DEST, ignore_errors=True)
            if not os.path.exists(DEST): break
            time.sleep(0.25)
        if os.path.exists(DEST):
            say("설정은 지웠지만 파일이 남았습니다. 진행 창의 ✕ 를 눌러 닫고 다시 눌러 주세요: " + DEST, "The settings are gone but some files remain. Close the window with its x and run this again: " + DEST); return 1
        say("지웠습니다.", "Removed."); return 0
    os.makedirs(DEST, exist_ok=True)
    for n in FILES:
        with open(os.path.join(HERE, n), encoding="utf-8") as f: write(os.path.join(DEST, n), f.read())
    with open(os.path.join(HERE, "SKILL.%s.md" % ("ko" if KO else "en")), encoding="utf-8") as f: s = f.read()
    script = os.path.join(DEST, "progress.py").replace("\\", "/")
    write(os.path.join(DEST, "SKILL.md"), s.replace("{{RUN}}", '"%s" "%s"' % (py.replace("\\", "/"), script)).replace("{{DIR}}", os.path.dirname(script)).replace("{{BLENDER}}", "blender").replace("{{SET}}", "`~/.claude/settings.json`"))
    try:
        settings(py)
    except (ValueError, OSError):
        say("설정 파일(settings.json)을 읽거나 쓸 수 없어 Claude 연결은 넣지 못했습니다. 막대는 쓸 수 있습니다: ", "settings.json could not be read or written, so the Claude hooks were not added. Bars still work: "); print(os.path.join(BASE, "settings.json")); return 1
    say("설치가 끝났습니다. 점검 결과:", "Installed. Check:")
    r = installed("doctor", quiet=False)
    installed("open")
    say("\nClaude 에서 새 대화를 열고 아무 말이나 보내면 화면 오른쪽 아래에 창이 뜹니다.", "\nOpen a new Claude conversation and send anything. The window opens at the bottom right.")
    return r


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
        except (AttributeError, ValueError):
            pass
    sys.exit(main())

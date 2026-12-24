# 진행 막대 — 긴 작업의 "총 N개 중 M개 완료"를 항상 위에 뜨는 작은 창으로 보여 준다.
# 쓰는 법은 SKILL.md. 표준 라이브러리만 씀 (Blender 안의 파이썬에서도 import 됨).
#
# 파일 셋: progress.py        기록을 쓰는 쪽 + 명령줄 + Claude 훅 (가벼워야 함: 훅이 도구를 쓸 때마다 부름)
#          progress_window.py 기록을 읽는 쪽 + Studio 기록 + 창 + 점검
#          progress_text.py   화면에 나오는 말 (한국어·영어)
# 구조: 작업마다 기록 파일 하나에 한 줄씩 덧붙임(JSON) → 창이 새 줄만 읽어 그림.
#       Studio 는 파일을 못 쓰므로 print("PGT|이름|완료|총|지금") → 창이 Studio 기록 파일에서 읽음.
# 원칙: 막대 쪽에서 무슨 일이 나도 본 작업은 절대 멈추거나 바뀌지 않는다.
import sys, os, json, time, glob, re, subprocess, threading, atexit, weakref

HERE = os.path.dirname(os.path.abspath(__file__))
try:
    import progress_text
except ImportError:
    sys.path.append(HERE); import progress_text

VERSION = "2.0.0"
WIN = os.name == "nt"
STALL = 60          # 이만큼(초) 안 움직이면 살펴봄 (항목 하나가 원래 길면 자동으로 늘어남: 가장 길던 간격의 3배)


def _data_dir():
    """기록 폴더. 환경 변수 PROGRESS_DIR > 옆의 progress_dir.txt(이 파일 기준 경로) > 이 파일 옆 _progress.
    AppData·TEMP 는 스토어판 파이썬·앱마다 다른 폴더로 바뀔 수 있어 쓰지 않는다."""
    d = os.environ.get("PROGRESS_DIR")
    if not d:
        try:
            with open(os.path.join(HERE, "progress_dir.txt"), encoding="utf-8-sig") as f: d = f.read().strip()
        except (OSError, ValueError):
            pass
    return os.path.normpath(os.path.join(HERE, os.path.expandvars(d or "_progress")))


DIR = _data_dir()


# ───────────────────────── 설정 (창의 오른쪽 클릭 메뉴와 progress.py config 가 고침) ─────────────────────────
CONF = {"lang": "auto", "on": True, "claude": True, "hide": False, "sound": "off", "theme": "dark", "size": "normal", "small": False, "pos": None}


def conf():
    c = dict(CONF)
    try:
        with open(os.path.join(DIR, "config.json"), encoding="utf-8-sig") as f: got = json.load(f)
        c.update({k: v for k, v in got.items() if k in CONF})
    except (OSError, ValueError, AttributeError):
        pass
    return c


def save_conf(**kw):
    """바꾼 것만 덮어씀. 쓰다 꺼져도 파일이 깨지지 않게 옆에 쓰고 바꿔치기."""
    c = conf(); c.update(kw)
    os.makedirs(DIR, exist_ok=True)
    p = os.path.join(DIR, "config.json"); tmp = "%s.%d.tmp" % (p, os.getpid())
    with open(tmp, "w", encoding="utf-8") as f: json.dump(c, f, ensure_ascii=False, indent=1)
    for i in range(20):
        try:
            os.replace(tmp, p); return
        except PermissionError:                      # 다른 쪽이 마침 읽는 중
            time.sleep(0.05)
    os.remove(tmp)


_lang = [0.0, "auto"]


def T(key, *a):
    """화면에 나오는 말."""
    if time.time() - _lang[0] > 1: _lang[:] = [time.time(), progress_text.lang(conf()["lang"])]
    return progress_text.get(key, _lang[1], *a)


def log_error(where):
    """막대 쪽 오류는 본 작업에 알리지 않고 여기 남긴다 → progress.py doctor 가 보여 줌."""
    try:
        import traceback
        p = os.path.join(DIR, "error.log")
        if os.path.exists(p) and os.path.getsize(p) > 200000: os.replace(p, p + ".old")
        with open(p, "a", encoding="utf-8") as f:
            f.write("== %s %s %s\n%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), VERSION, where, traceback.format_exc()))
    except Exception:
        pass


# ───────────────────────── 값 다듬기 ─────────────────────────
def num(v):
    """개수로 쓸 수 있는 숫자로 (글자 "40"·numpy 숫자도). 못 쓰면 None."""
    try:
        f = float(v.replace(",", "") if isinstance(v, str) else v)
        if f != f or abs(f) > 1e15: return None
        return int(f) if f == int(f) else round(f, 3)
    except Exception:
        return None


_ANSI = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)?|[@-_])")


def txt(v, n=200):
    """한 줄 글로 (색 코드·줄바꿈·깨진 글자 빼고 n 자까지)."""
    try:
        s = _ANSI.sub("", str(v)[:n * 20])
    except Exception:
        return ""
    s = re.sub(r"[\x00-\x20\x7f\u200b-\u200f\u2028-\u202e\ufeff]+", " ", s).strip()
    return s[:n].encode("utf-8", "replace").decode("utf-8")


# ───────────────────────── 프로세스가 살아 있는지 ─────────────────────────
if WIN:
    import ctypes
    from ctypes import wintypes
    _k = ctypes.WinDLL("kernel32", use_last_error=True)
    _k.OpenProcess.restype = wintypes.HANDLE
    _k.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    _k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    _k.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    _k.CloseHandle.argtypes = [wintypes.HANDLE]
    _k.CreateFileW.restype = wintypes.HANDLE
    _k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]


def _born(pid, cpu=False):
    """살아 있으면 시작 시각(번호 재사용 구분용), 꺼졌으면 None. cpu=True 면 (시작 시각, 쓴 CPU 초)."""
    if not WIN:
        try:
            os.kill(pid, 0); return (1, 0.0) if cpu else 1
        except OSError:
            return None
    h = _k.OpenProcess(0x1000 | 0x100000, False, pid)
    if not h:
        if ctypes.get_last_error() != 5: return None          # 5 = 권한 없음 → 살아는 있음
        return (0, 0.0) if cpu else 0
    try:
        if _k.WaitForSingleObject(h, 0) == 0: return None
        t = [wintypes.FILETIME() for _ in range(4)]
        _k.GetProcessTimes(h, *[ctypes.byref(x) for x in t])
        t = [(x.dwHighDateTime << 32) | x.dwLowDateTime for x in t]
        return (t[0], (t[2] + t[3]) / 1e7) if cpu else t[0]
    finally:
        _k.CloseHandle(h)


# ───────────────────────── 쓰는 쪽 ─────────────────────────
def _append(path, create=True):
    """덧붙이기 전용으로 연다. 윈도우의 O_APPEND 는 여러 프로세스가 동시에 쓰면 서로 덮어써서 FILE_APPEND_DATA 로 연다."""
    if not WIN:
        return os.open(path, os.O_WRONLY | os.O_APPEND | (os.O_CREAT if create else 0))
    import msvcrt
    h = _k.CreateFileW(path, 0x0004 | 0x100000, 7, None, 4 if create else 3, 0x80, None)      # 같이 읽기·쓰기·지우기 허용
    if h in (None, ctypes.c_void_p(-1).value): raise OSError(ctypes.get_last_error(), "기록 파일을 못 엶")
    return msvcrt.open_osfhandle(h, os.O_WRONLY | os.O_BINARY | os.O_NOINHERIT)


def _line(ev):
    ev.setdefault("t", round(time.time(), 3))
    return (json.dumps(ev, ensure_ascii=False, default=str) + "\n").encode("utf-8", "replace")


def put(path, *evs):
    """있는 기록에 몇 줄 덧붙이고 바로 닫음."""
    try:
        fd = _append(path, create=False)
        try:
            os.write(fd, b"".join(_line(e) for e in evs))
        finally:
            os.close(fd)
        return True
    except Exception:
        return False


_open = weakref.WeakSet()       # 이 프로세스에서 아직 안 닫은 작업
_why = [0.0, ""]                # 잡히지 않은 마지막 오류 (때, 글)
_left = []                      # 반복문이 중간에 끊긴 track 의 (기록, 때)


def _err(et, ev):
    if et is KeyboardInterrupt: return T("stopped_by_user")
    s = txt(ev, 260)
    return "%s: %s" % (et.__name__, s) if s else et.__name__


def _watch_exit():
    """프로그램이 오류로 끝나면 닫지 못한 작업에 까닭을 적는다 (창에 '멈춤'으로 남지 않게)."""
    prev = sys.excepthook

    def hook_(et, ev, tb):
        try:
            _why[:] = [time.time(), _err(et, ev)]
            for path, t in _left:                         # 반복문 안에서 난 오류는 막대가 먼저 닫힌 뒤에야 알 수 있음 → 까닭을 고쳐 적음
                if _why[0] - t < 5: put(path, {"e": "fail", "note": _why[1]})
            _left.clear()
        except Exception:
            pass
        prev(et, ev, tb)
    sys.excepthook = hook_

    def bye():
        for p in list(_open): p._leave()
    atexit.register(bye)


class Progress:
    """with Progress("텍스처 굽기", total=24) as p:  p.now("벽돌"); ...; p.step()
    total 을 모르면 빼면 됨 (퍼센트 없이 개수만). 예외가 나면 '실패'로 표시하고 예외는 그대로 올라간다.
    여러 스레드에서 같이 써도 되고, 다른 프로세스에 넘겨도(pickle) 같은 막대가 오른다."""

    _armed = False

    def __init__(self, title, total=None, stall=STALL, window=True, _kind="pid", _start=None):
        self._init(None)
        try:
            os.makedirs(DIR, exist_ok=True)
            self.path = os.path.join(DIR, "%s-%d-%s.log" % (time.strftime("%Y%m%d-%H%M%S"), os.getpid(), os.urandom(3).hex()))
            total = num(total)
            ev = {"e": "start", "v": 2, "title": txt(title, 120) or "?", "total": total if total is None or total >= 0 else None,
                  "stall": num(stall) or STALL, "kind": _kind}
            if _kind == "pid":
                ev["pid"], ev["born"] = os.getpid(), _born(os.getpid())
            ev.update(_start or {})
            self.fd = _append(self.path)
            self._w(ev)
            if _kind == "pid":
                self.own = True
                _open.add(self)
                if not Progress._armed:
                    Progress._armed = True; _watch_exit()
            if window: open_window()
        except Exception:
            log_error("작업 시작")

    def _init(self, path):
        self.path, self.fd, self.closed, self.own = path, None, False, False
        self.lock, self.t0 = threading.RLock(), time.time()
        self.room, self.tr = 200.0, self.t0        # 한꺼번에 200줄까지는 바로 쓰고, 그 뒤로는 1초에 20줄로 모아 씀
        self.late, self.timer = None, False

    # 다른 프로세스로 넘길 때 (multiprocessing)
    def __getstate__(self):
        return {"path": self.path}

    def __setstate__(self, s):
        self._init(s["path"])
        try:
            self.fd = _append(self.path, create=False)
        except Exception:
            pass

    def _w(self, ev):
        """한 줄 씀. 너무 잦으면 모아 뒀다가 0.2초 안에 씀."""
        try:
            with self.lock:
                if self.fd is None: return
                if self.late is not None:
                    self._merge(ev)
                    if "e" in ev: self._flush()
                    return
                now = time.time()
                self.room = min(200.0, self.room + max(0.0, now - self.tr) * 20); self.tr = now
                if self.room >= 1 or "e" in ev:
                    self.room -= 1
                    os.write(self.fd, _line(ev)); return
                self.late = {}
                self._merge(ev)
                if not self.timer:
                    self.timer = True
                    threading.Thread(target=self._later, daemon=True).start()
        except Exception:
            pass

    def _merge(self, ev):
        L = self.late
        if "done" in ev: L.pop("n", None)                  # 앞서 센 것은 새 숫자에 들어 있음
        for k, v in ev.items():
            if k in ("n", "bad") and k in L: L[k] += v
            elif k == "n" and "done" in L: L["done"] += v
            else: L[k] = v

    def _flush(self):
        L, self.late = self.late, None
        if L and self.fd is not None: os.write(self.fd, _line(L))

    def _later(self):
        while True:
            time.sleep(0.2)
            try:
                with self.lock:
                    if not self.late:                            # 더 쌓인 것이 없으면 스레드도 끝냄
                        self.late, self.timer = None, False; return
                    L, self.late = self.late, {}
                    if self.fd is not None: os.write(self.fd, _line(L))
            except Exception:
                self.late, self.timer = None, False; return

    def step(self, n=1, ok=True, now=None):
        """n개 끝남. ok=False 면 '실패 N개'로 따로 센다 (처리한 개수에는 들어감)."""
        ev = {}
        if isinstance(n, str): now, n = n, 1                  # step("파일 이름") 으로 불러도 1개로 셈
        ev["n"] = 1 if num(n) is None else num(n)
        if not ok: ev["bad"] = ev["n"]
        if now is not None: ev["now"] = txt(now)
        self._w(ev)

    def now(self, text):
        """지금 하는 일 (한 줄). 개수는 안 올라가지만 '움직임'으로 친다."""
        self._w({"now": txt(text)})

    def set(self, done=None, total=None, now=None):
        """개수를 직접 맞춤. 하다가 총 개수가 늘어도 됨."""
        ev = {k: num(v) for k, v in (("done", done), ("total", total)) if num(v) is not None}
        if now is not None: ev["now"] = txt(now)
        if ev: self._w(ev)

    def _close(self, ev=None):
        with self.lock:
            if self.closed: return
            self.closed = True
            _open.discard(self)
            if ev: self._w(ev)
            try:
                if self.fd is not None: os.close(self.fd)
            except Exception:
                pass
            self.fd = None

    def done(self, note=""):
        self._close({"e": "end", "note": txt(note, 300)})

    def fail(self, note=""):
        self._close({"e": "fail", "note": txt(note, 300)})

    def _leave(self, note=""):
        """done() 없이 버려짐: 오류 때문이면 실패로, 아니면 끝난 것으로 (개수가 모자라면 창에 '덜 끝남')."""
        if self.closed: return
        if not self.own: self._close()
        elif _why[0] >= self.t0: self.fail(_why[1])
        else: self.done(note)

    def __del__(self):
        try:
            self._leave()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        try:
            if et is None: self.done()
            elif et is SystemExit:
                if ev.code in (None, 0): self.done()
                else: self.fail(T("exit_code", ev.code) if isinstance(ev.code, int) else ev.code)
            else: self.fail(_err(et, ev))
        except Exception:
            log_error("작업 끝")
        return False


def track(items, title, label=None, stall=STALL, total=None):
    """for f in track(files, "업로드"):  — 하나 돌 때마다 1 올라감. label(항목) = 지금 하는 일 글."""
    if total is None:
        try:
            total = len(items)
        except Exception:
            pass
    p = Progress(title, total, stall)
    try:
        for it in items:
            try:
                s = label(it) if label else it
            except Exception:                         # 보일 글을 만들다 난 오류로 본 작업을 멈추지 않음
                s = it
            p.now(s)
            yield it
            p.step()
        p.done()
    except GeneratorExit:                             # 반복문을 break 로 나감, 또는 반복문 안에서 오류
        p._leave(T("left_early"))
        _left[:] = _left[-20:] + [(p.path, time.time())]
        raise
    except BaseException as e:
        p.fail(_err(type(e), e))
        raise


# ───────────────────────── 창 띄우기 ─────────────────────────
def window_alive():
    """창이 떠 있는지 (창은 window.lock 을 잡고 있음)."""
    if not WIN: return False
    import msvcrt
    try:
        with open(os.path.join(DIR, "window.lock"), "a+") as f:
            f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
        return False
    except OSError:
        return True


def _pythons():
    """창을 띄울 파이썬 후보 (검은 창이 안 뜨는 pythonw)."""
    import shutil
    out = []
    for e in (sys.executable, getattr(sys, "_base_executable", None)):
        if e and re.match(r"(?i)python[\d.]*w?\.exe$", os.path.basename(e)):
            out.append(os.path.join(os.path.dirname(e), "pythonw.exe"))
    out += [shutil.which("pythonw"), shutil.which("pyw")]             # Blender 안에서는 PC 에 깔린 파이썬을 찾음
    for d in os.environ.get("PATH", "").split(os.pathsep):            # 첫째 파이썬에 tkinter 가 없을 때를 위해 나머지도
        out.append(os.path.join(d.strip('"'), "pythonw.exe"))
    seen, good = set(), []
    for e in out:
        if e and os.path.normcase(e) not in seen and os.path.lexists(e):
            seen.add(os.path.normcase(e)); good.append(e)
    return good


def open_window(force=False):
    """창을 띄운다 (이미 떠 있으면 아무 일 없음). PROGRESS_WINDOW=0 이거나 꺼 두었으면(progress.py off) 안 띄움."""
    try:
        if not WIN or os.environ.get("PROGRESS_WINDOW") == "0": return False
        if not force and not conf()["on"]: return False
        if window_alive(): return True
        env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
        kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, env=env,
                  cwd=os.environ.get("SystemRoot") or None)                 # 이 폴더를 붙잡고 있으면 지우거나 옮길 수 없게 됨
        skip = os.environ.get("PROGRESS_SKIP", "").split("|")                 # tkinter 가 없던 파이썬
        for exe in _pythons():
            if exe in skip: continue
            for flags in (0x01000208, 0x00000208):       # 부모(도구 호출)가 끝나도 남게 떼어 냄. 앞엣것이 막히면 뒤엣것
                try:
                    env["PROGRESS_EXE"] = exe
                    subprocess.Popen([exe, os.path.join(HERE, "progress.py"), "window"], creationflags=flags, **kw); return True
                except OSError:
                    pass
    except Exception:
        log_error("창 띄우기")
    return False


# ───────────────────────── Claude 가 일하는 중인지 (settings.json 의 훅이 부름) ─────────────────────────
def _tool_text(name, inp):
    """도구 이름 → 한 줄. None = 보일 것 없는 도구."""
    if name.startswith(("mcp__ccd_turn__", "mcp__ccd_session")): return None
    f = os.path.basename(str(inp.get("file_path") or inp.get("notebook_path") or inp.get("path") or "").replace("\\", "/"))
    if name in ("Bash", "PowerShell"):
        d = txt(inp.get("description") or "")
        if T("lang") == "ko" and not re.search("[가-힣]", d): d = ""             # 한국어 창에는 영어 설명을 안 보임
        return T("t_run") + (" — " + d if d else "")
    for ks, t, x in ((("Edit", "Write", "NotebookEdit", "MultiEdit"), "t_edit", f), (("Read", "Grep", "Glob"), "t_read", f), (("Skill",), "t_skill", txt(inp.get("skill") or "")),
                     (("Agent", "Task"), "t_agent", ""), (("WebSearch", "WebFetch"), "t_web", "")):
        if name in ks: return (T(t) + " " + x).strip()
    for k, t in (("Roblox_Studio", "t_studio"), ("blender", "t_blender"), ("computer-use", "t_screen"), ("Browser", "t_browser"), ("chrome", "t_browser")):
        if k in name: return T(t)
    return T("t_tool")


def _hook(d):
    ev, sid = d.get("hook_event_name"), re.sub(r"\W", "", str(d.get("session_id") or ""))[:16]
    if not ev or not sid: return
    c = conf()
    if not c["claude"]: return
    os.makedirs(DIR, exist_ok=True)
    mine = sorted(glob.glob(os.path.join(DIR, "claude-%s-*.log" % sid)))
    agent, tid = bool(d.get("agent_id")), d.get("tool_use_id")

    def begin(title):
        # 훅은 동시에 여러 개 돌 수 있음 → 도중에 만드는 줄은 이름을 고정하고 먼저 만든 쪽만 시작 줄을 씀
        path = os.path.join(DIR, "claude-%s-%013d.log" % (sid, time.time() * 1000 if ev == "UserPromptSubmit" else 0))
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            time.sleep(0.3); return path
        put(path, {"e": "start", "v": 2, "kind": "claude", "title": title, "log": d.get("transcript_path"),
                   "at": os.path.basename(str(os.environ.get("CLAUDE_PROJECT_DIR") or d.get("cwd") or "").rstrip("/\\"))}, {"now": T("thinking")})
        for p in mine:
            try:
                if p != path: os.remove(p)
            except OSError:
                pass
        open_window()
        return path

    if ev == "UserPromptSubmit":
        t = re.sub(r"<([\w-]+)[^>]*>.*?</\1>|<[^>]*>", " ", str(d.get("prompt") or ""), flags=re.S)
        t = txt(re.sub(r"^\s*Background \(from [^)]*\):", "", t), 80)
        if t and c["hide"]: t = T("asking")
        if not t and mine:                                       # 앱이 스스로 이어 하게 한 것 → 앞 질문의 이름을 그대로
            try:
                with open(mine[-1], encoding="utf-8") as f: t = json.loads(f.readline()).get("title")
            except (OSError, ValueError):
                pass
        begin(t or T("going_on")); return
    if ev == "SessionEnd":
        for p in mine:
            try:
                os.remove(p)
            except OSError:
                pass
        return
    if ev == "Interrupt":
        if mine: put(mine[-1], {"e": "cut"})
        return
    if ev in ("Stop", "StopFailure"):
        if mine and not agent:
            bg = [x for x in d.get("background_tasks") or [] if isinstance(x, dict) and x.get("type") != "monitor"]
            put(mine[-1], {"e": "end", "bg": len(bg)} if ev == "Stop" else {"e": "end", "note": T("api_error"), "err": 1})
        return
    if ev not in ("PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionRequest", "PermissionDenied"): return
    if mine:
        end = None                                               # 답이 끝난 뒤 늦게 온 알림은 버림
        try:
            with open(mine[-1], "rb") as f:
                f.seek(max(0, os.path.getsize(mine[-1]) - 2000)); tail = f.read().split(b"\n")
            for l in reversed(tail):
                if not l or b'"e": "hide"' in l: continue        # 창에서 치웠다는 줄은 건너뜀
                last = json.loads(l.decode("utf-8"))
                if last.get("e") in ("end", "cut"): end = num(last.get("t")) or 0
                break
        except (OSError, ValueError, AttributeError):
            pass
        if end is not None and (agent or ev != "PreToolUse" or time.time() - end < 3): return
        path = mine[-1]
    elif ev != "PreToolUse": return
    else: path = begin(T("going_on"))
    out = {}
    if ev == "PreToolUse":
        name, inp = str(d.get("tool_name") or ""), d.get("tool_input")
        t = _tool_text(name, inp if isinstance(inp, dict) else {})
        if name in ("AskUserQuestion", "ExitPlanMode"): out = {"now": T("please_answer"), "ask": 1, "id": tid}
        elif t: out = {"now": (T("helper") + " · " if agent else "") + t, "n": 1, "busy": 1, "id": tid, "of": name}
        if agent and out: out["sub"] = 1
    elif ev == "PermissionRequest": out = {"now": T("please_allow"), "ask": 1, "for": d.get("tool_name")}
    else: out = {"now": T("thinking"), "off": tid, "of": d.get("tool_name")}
    if out: put(path, out)


def hook():
    """표준 입력으로 훅 내용을 받는다. 아무것도 출력하지 않고 늘 0 으로 끝남 (대화에 끼어들지 않게)."""
    try:
        _hook(json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "replace")))
    except Exception:
        log_error("훅")


# ───────────────────────── 명령 감싸기 ─────────────────────────
class Counter:
    """출력에서 "12/40", "12 of 40", "45%" 를 스스로 알아본다. 날짜 같은 것에 속지 않게 같은 총 개수가 두 번 나오고 숫자가 올라야 믿음."""
    FR = re.compile(r"(?<![\w./:\\-])(\d{1,9})\s*(?:/|of|out of)\s*(\d{1,9})(?![\w./:\\-])", re.I)
    PC = re.compile(r"(?<![\w.])(\d{1,3}(?:\.\d+)?)\s*%")

    def __init__(self, total=None):
        self.want, self.seen, self.key = total, {}, None

    def feed(self, line):
        got = [(int(m), int(n)) for n, m in self.FR.findall(line) if 0 < int(m) and int(n) <= int(m) and (self.want in (None, int(m)))]
        if not got and self.want is None: got = [("%", int(float(x))) for x in self.PC.findall(line) if float(x) <= 100]
        for key, n in got:
            old, self.seen[key] = self.seen.get(key), n
            if key == self.key or (self.want and key == self.want) or (old is not None and n > old and not (key == "%" and self.key)):
                self.key = key
                return {"done": n, "total": 100, "unit": "%"} if key == "%" else {"done": n, "total": key, "unit": ""}
        return None


def _marker(rest):
    """'3|60|지금' / 'end|메모' / 'fail|까닭' → 기록 한 줄"""
    a = rest.split("|", 2)
    if a[0].strip() in ("end", "fail"): return {"e": a[0].strip(), "note": txt("|".join(a[1:]), 300)}
    ev = {}
    if num(a[0]) is not None: ev["done"] = num(a[0])
    if len(a) > 1 and num(a[1]) is not None: ev["total"] = num(a[1])
    if len(a) > 2 and a[2].strip(): ev["now"] = txt(a[2])
    return ev


def _decode(b):
    for enc in ("utf-8",) + (("mbcs", "oem") if WIN else ()) + (("cp949",) if T("lang") == "ko" else ()):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("utf-8", "replace")


def _lines(fd):
    """바로바로 (글, 줄바꿈) 을 내줌. \\r 로 같은 줄을 고쳐 쓰는 출력도 한 줄로 침."""
    buf = b""
    while True:
        try:
            data = os.read(fd, 65536)
        except OSError:
            data = b""
        if not data: break
        buf += data
        cut_ = 0
        for m in re.finditer(rb"\r\n|\n|\r(?!$)", buf):               # 맨 끝의 \r 은 \n 이 이어질 수 있어 기다림
            yield buf[cut_:m.start()], m.group(); cut_ = m.end()
        buf = buf[cut_:]
        if len(buf) > 1 << 20:
            yield buf, b""; buf = b""
    if buf: yield buf.rstrip(b"\r"), b"\n"


def _run(title, total, match, stall, cmd, auto=True):
    """명령을 감싸 돌리며(cmd=None 이면 파이프로 받은 글) 출력으로 개수를 센다. 출력과 종료 코드는 그대로 넘겨줌."""
    rx = None
    if match:
        try:
            rx = re.compile(match)
        except re.error as e:                         # 막대 때문에 명령을 못 돌리면 안 됨
            sys.stderr.write(T("bad_match", e) + "\n")
    count = Counter(num(total)) if auto and not match else None
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
    last, why, code, out = "", "", 0, sys.stdout.buffer
    pr, fd = None, None
    if cmd:
        import shutil
        try:
            pr = subprocess.Popen([shutil.which(cmd[0]) or cmd[0]] + cmd[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            fd = pr.stdout.fileno()
        except OSError as e:
            s = T("no_program", cmd[0]) if isinstance(e, FileNotFoundError) else "%s: %s" % (cmd[0], e)
            with Progress(title, total, stall) as p: p.fail(s)
            sys.stderr.write(s + "\n"); return 127
    else:
        fd = sys.stdin.fileno()
    with Progress(title, total, stall, _start=None if cmd else {"root": os.getppid()}) as p:
        try:
            for raw, nl in _lines(fd):
                line = _decode(raw)
                if line.startswith("PGT|"):                   # 명령 쪽에서 직접 알리는 줄 (대화에는 안 보냄)
                    ev = _marker(line[4:].partition("|")[2])
                    if ev.get("e") == "fail": why = ev["note"] or T("st_fail")
                    elif "e" not in ev: p._w(ev)
                    continue
                if out:
                    try:
                        out.write(line.encode("utf-8", "replace") + nl); out.flush()
                    except (OSError, ValueError):              # 받는 쪽이 먼저 닫힘(| head) → 명령은 끝까지 돌림
                        out = None
                s = txt(line)
                if not s: continue
                last = s
                if re.match(r"[\w.]*(Error|Exception|Interrupt)\b", s): why = s          # 마지막 줄보다 진짜 오류 줄을 까닭으로
                if rx:
                    m = rx.search(line)
                    if m: p.step(now=(m.group(1) if m.groups() and m.group(1) else last))
                elif count:
                    ev = count.feed(line)
                    if ev: ev["now"] = s; p._w(ev)
            if pr: code = pr.wait()
        except KeyboardInterrupt:
            if pr:
                try:
                    pr.wait(5)
                except subprocess.TimeoutExpired:
                    pr.kill()
            p.fail(T("stopped_by_user")); return 130
        if code or (why and not cmd): p.fail((why or last) + (" (%s)" % T("exit_code", code) if code else ""))
    if out is None:                                            # 닫힌 표준 출력을 파이썬이 끝날 때 또 건드려 나는 오류 막기
        try:
            os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
        except OSError:
            pass
    return code


# ───────────────────────── 명령줄 ─────────────────────────
def main():
    argv, cmd = sys.argv[1:], []
    if argv[:1] == ["hook"]: return hook()                     # 자주 불리는 것은 바로
    if "--" in argv:
        i = argv.index("--"); argv, cmd = argv[:i], argv[i + 1:]
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    if argv[:1] == ["window"]:
        import progress_window
        return progress_window.window()
    import argparse
    ap = argparse.ArgumentParser(prog="progress.py", description=T("h_all"))
    ap.add_argument("--version", action="version", version=VERSION)
    sp = ap.add_subparsers(dest="c", required=True, metavar="…")

    def add(c, **kw): return sp.add_parser(c, help=T("h_" + c), description=T("h_" + c), **kw)
    for c in ("run", "pipe", "start", "studio"):
        q = add(c); q.add_argument("title"); q.add_argument("--total", type=num); q.add_argument("--stall", type=num)
        if c in ("run", "pipe"): q.add_argument("--match"); q.add_argument("--no-auto", action="store_true")
    q = add("add"); q.add_argument("title"); q.add_argument("n", nargs="?", type=num, default=1); q.add_argument("--now"); q.add_argument("--bad", action="store_true")
    q.add_argument("--total", type=num); q.add_argument("--done", type=num)
    for c in ("done", "fail"):
        q = add(c); q.add_argument("title"); q.add_argument("note", nargs="?", default="")
    q = add("history"); q.add_argument("title", nargs="?"); q.add_argument("-n", type=int, default=15)
    q = add("config"); q.add_argument("key", nargs="?", choices=[k for k in CONF if k != "pos"]); q.add_argument("value", nargs="?")
    for c in ("status", "doctor", "demo", "open", "close", "on", "off"): add(c)
    a = ap.parse_args(argv)

    if a.c == "run":
        if not cmd: ap.error(T("need_cmd"))
        sys.exit(_run(a.title, a.total, a.match, a.stall, cmd, not a.no_auto))
    if a.c == "pipe": sys.exit(_run(a.title, a.total, a.match, a.stall, None, not a.no_auto))
    if a.c == "start": Progress(a.title, a.total, a.stall or 300, _kind="cli")._close(); return
    if a.c == "studio": Progress(txt(a.title, 120).replace("|", "/"), a.total, a.stall, _kind="studio")._close(); return
    if a.c == "config":
        c = conf()
        if a.key and a.value is not None:
            v = a.value.lower()
            if isinstance(CONF[a.key], bool): v = v in ("1", "true", "on", "yes", "y", "켬")
            ok = {"lang": ("auto", "ko", "en"), "sound": ("off", "fail", "all"), "theme": ("dark", "light", "auto"), "size": ("small", "normal", "large")}
            if a.key in ok and v not in ok[a.key]: ap.error("%s: %s" % (a.key, " / ".join(ok[a.key])))
            save_conf(**{a.key: v}); c = conf()
        for k in ([a.key] if a.key else [k for k in CONF if k != "pos"]): print("%s = %s" % (k, c[k]))
        return
    if a.c in ("on", "open"):
        if a.c == "on": save_conf(on=True)
        os.environ["PROGRESS_SHOW"] = "1"                       # 도는 작업이 없어도 잠깐 보여 줌
        print(T("w_open") if open_window(force=True) else T("w_cant")); return
    if a.c in ("off", "close"):
        if a.c == "off": save_conf(on=False)
        import progress_window
        print(T("w_closed") if progress_window.close_window() else T("w_busy")); return
    import progress_window as W
    if a.c in ("status", "doctor", "demo"): sys.exit(getattr(W, a.c)() or 0)
    if a.c == "history": sys.exit(W.history(a.title, a.n) or 0)

    # add / done / fail — 이름으로 찾아 덧붙임. 못 찾아도 뒤따르는 명령(&&)이 끊기지 않게 종료 코드는 0
    title = txt(a.title, 120)
    j = W.find(title)
    if not j and a.c == "add":                                  # start 를 빼먹었으면 여기서 시작
        p = Progress(title, a.total, 300, _kind="cli"); path = p.path; p._close()
    elif not j:
        sys.stderr.write(T("no_job", title) + "\n"); return
    else: path = j.path
    if a.c == "add":
        ev = {"done": a.done} if a.done is not None else {"n": a.n if a.n is not None else 1}
        if a.bad: ev["bad"] = ev.get("n", 1)
        if a.now: ev["now"] = txt(a.now)
        if a.total is not None: ev["total"] = a.total
        put(path, ev)
    else: put(path, {"e": "end" if a.c == "done" else "fail", "note": txt(a.note, 300)})


if __name__ == "__main__":
    main()

# 진행 막대 — 긴 작업의 "총 N개 중 M개 완료"를 항상 위에 뜨는 작은 창으로 보여 준다.
# 쓰는 법은 .claude/skills/progress-bar/SKILL.md. 표준 라이브러리만 씀 (Blender 파이썬에서도 import 됨).
#
# 구조: 작업마다 exports/_progress/<작업>.log 에 한 줄씩 덧붙임(JSON) → 창이 새 줄만 읽어 그림.
#       Studio 는 파일을 못 쓰므로 print("PGT|이름|완료|총|지금") → 창이 Studio 기록 파일에서 읽음.
# 기록이 실패해도 본 작업은 절대 멈추지 않는다 (쓰기 오류는 무시).
import sys, os, json, time, glob, re, shutil, subprocess, calendar

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# AppData·TEMP 는 스토어판 파이썬·앱마다 다른 폴더로 바뀔 수 있어 저장소 안(.gitignore 된 exports)에 둔다
DIR = os.path.join(ROOT, "exports", "_progress")
WIN = os.name == "nt"
STALL = 60          # 이만큼(초) 안 움직이면 "멈춘 것 같음" (항목 하나가 원래 길면 자동으로 늘어남: 가장 길던 간격의 3배)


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


def _born(pid):
    """살아 있으면 시작 시각(번호 재사용 구분용), 꺼졌으면 None."""
    if not WIN:
        try:
            os.kill(pid, 0); return 1
        except OSError:
            return None
    h = _k.OpenProcess(0x1000 | 0x100000, False, pid)
    if not h:
        return 0 if ctypes.get_last_error() == 5 else None      # 5 = 권한 없음 → 살아는 있음
    try:
        if _k.WaitForSingleObject(h, 0) == 0:
            return None
        t = [wintypes.FILETIME() for _ in range(4)]
        _k.GetProcessTimes(h, *[ctypes.byref(x) for x in t])
        return (t[0].dwHighDateTime << 32) | t[0].dwLowDateTime
    finally:
        _k.CloseHandle(h)


# ───────────────────────── 쓰는 쪽 ─────────────────────────
def _append(path):
    """덧붙이기 전용으로 연다. 윈도우의 O_APPEND 는 여러 프로세스가 동시에 쓰면 서로 덮어써서 FILE_APPEND_DATA 로 연다."""
    if not WIN:
        return os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT)
    import msvcrt
    _k.CreateFileW.restype = wintypes.HANDLE
    _k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    h = _k.CreateFileW(path, 0x0004 | 0x100000, 7, None, 4, 0x80, None)      # 같이 읽기·쓰기·지우기 허용, 없으면 만듦
    if h in (None, ctypes.c_void_p(-1).value): raise OSError(ctypes.get_last_error())
    return msvcrt.open_osfhandle(h, os.O_WRONLY | os.O_BINARY | os.O_NOINHERIT)


class Progress:
    """with Progress("텍스처 굽기", total=24) as p:  p.now("벽돌"); ...; p.step()
    total 을 모르면 빼면 됨 (퍼센트 없이 개수만). 예외가 나면 '실패'로 표시하고 예외는 그대로 올라간다."""

    def __init__(self, title, total=None, stall=STALL, window=True, _kind="pid", _path=None):
        self.path, self.fd, self.closed = _path, None, False
        try:
            os.makedirs(DIR, exist_ok=True)
            new = not self.path
            if new:
                self.path = os.path.join(DIR, "%s-%d-%s.log" % (time.strftime("%Y%m%d-%H%M%S"), os.getpid(), os.urandom(2).hex()))
            self.fd = _append(self.path)
            if new:
                ev = {"e": "start", "title": str(title), "total": total, "stall": stall, "kind": _kind}
                if _kind == "pid":
                    ev["pid"], ev["born"] = os.getpid(), _born(os.getpid())
                self._w(ev)
                if window:
                    open_window()
        except Exception:
            pass

    def _w(self, ev):
        if self.fd is None:
            return
        try:
            ev.setdefault("t", round(time.time(), 3))
            os.write(self.fd, (json.dumps(ev, ensure_ascii=False) + "\n").encode("utf-8", "replace"))
        except Exception:
            pass

    def step(self, n=1, ok=True):
        """n개 끝남. ok=False 면 '실패 N개'로 따로 센다 (처리한 개수에는 들어감)."""
        ev = {}
        if isinstance(n, str): ev["now"], n = n[:200], 1      # step("파일 이름") 으로 불러도 1개로 셈
        ev["n"] = n
        if not ok: ev["bad"] = n
        self._w(ev)

    def now(self, text):
        """지금 하는 일 (한 줄). 개수는 안 올라가지만 '움직임'으로 친다."""
        self._w({"now": str(text)[:200]})

    def set(self, done=None, total=None):
        ev = {}
        if done is not None: ev["done"] = done
        if total is not None: ev["total"] = total
        self._w(ev)

    def _close(self, ev):
        if self.closed:
            return
        self.closed = True
        self._w(ev)
        try:
            os.close(self.fd)
        except Exception:
            pass
        self.fd = None

    def done(self, note=""):
        self._close({"e": "end", "note": note})

    def fail(self, note=""):
        self._close({"e": "fail", "note": str(note)[:300]})

    def __enter__(self):
        return self

    def __exit__(self, et, ev, tb):
        if et is None or (et is SystemExit and ev.code in (None, 0)):
            self.done()
        else:
            self.fail("종료 코드 %s" % ev.code if et is SystemExit else "%s: %s" % (et.__name__, ev))
        return False


def track(items, title, label=None, stall=STALL):
    """for f in track(files, "업로드"):  — 하나 돌 때마다 1 올라감. label(항목) = 지금 하는 일 글."""
    total = len(items) if hasattr(items, "__len__") else None
    p = Progress(title, total, stall)
    try:
        for it in items:
            p.now(label(it) if label else it)
            yield it
            p.step()
        p.done()
    finally:
        p.fail("중간에 그만둠")                     # 다 돌았으면 이미 닫혀 있어 아무 일 없음


# ───────────────────────── 읽는 쪽 ─────────────────────────
class Job:
    def __init__(self, path):
        self.path, self.pos, self.buf = path, 0, b""
        self.title, self.total, self.stall, self.kind, self.pid, self.born = "", None, STALL, "", None, None
        self.done_n = self.bad = 0
        self.note = self.cur = ""
        self.t0 = self.tb = self.t = self.tcount = 0.0  # 시작, 시간 재기 시작, 마지막 움직임, 마지막으로 개수가 오른 때
        self.gap = 0.0
        self.ask, self.busy, self.log, self.logpos = False, False, None, None     # Claude 줄 전용
        self.end = None                                  # None / "end" / "fail"
        self.tend = None

    def read(self):
        try:
            with open(self.path, "rb") as f:
                f.seek(self.pos); data = f.read()
        except OSError:
            return
        self.pos += len(data)
        lines = (self.buf + data).split(b"\n")
        self.buf = lines.pop()
        for l in lines:
            try:
                self.feed(json.loads(l.decode("utf-8")))
            except (ValueError, TypeError, KeyError, AttributeError):    # 잘못 적힌 줄 하나 때문에 창이 꺼지지 않게 건너뜀
                pass

    def feed(self, ev):
        t = ev.get("t", self.t)
        if ev.get("e") == "start":
            self.title, self.total, self.kind = ev["title"], ev.get("total"), ev.get("kind", "")
            self.stall, self.pid, self.born = ev.get("stall") or STALL, ev.get("pid"), ev.get("born")
            self.t0 = self.tb = self.t = self.tcount = t
            self.log = ev.get("log")
            return
        if self.kind == "claude":
            if self.end == "cut" and t < self.tend + 5: return               # 중단 직후 늦게 온 알림
            self.ask, self.busy = bool(ev.get("ask")), bool(ev.get("busy"))
            if "e" not in ev: self.end = self.tend = None                    # 끝난 뒤 다시 움직이면 이어서 일하는 것
        if self.kind == "studio" and self.t == self.t0: self.tb = self.t = t       # 기다린 시간은 빼고 첫 숫자부터 잼
        self.gap = max(self.gap, t - self.t)
        self.t = max(self.t, t)
        if "n" in ev: self.done_n += 1 if isinstance(ev["n"], str) else ev["n"]; self.tcount = t
        if "done" in ev:
            if ev["done"] != self.done_n: self.tcount = t
            self.done_n = ev["done"]
        if ev.get("total") is not None: self.total = ev["total"]
        self.bad += ev.get("bad", 0)
        if "now" in ev: self.cur = ev["now"]
        if ev.get("e") in ("end", "fail"):
            self.end, self.note, self.tend = ev["e"], ev.get("note", ""), t

    def watch_claude(self):
        """대화 기록 파일이 자라면 '움직임'으로 치고, 사용자가 중단했는지도 거기서 안다 (중단 때는 훅이 안 불림)."""
        if self.kind != "claude" or self.end or not self.log: return
        try:
            size = os.path.getsize(self.log)
            if self.logpos is None: self.logpos = max(0, size - 65536)
            if size <= self.logpos: return
            with open(self.log, "rb") as f:
                f.seek(self.logpos); data = f.read()
            self.logpos += data.rfind(b"\n") + 1
            self.t = max(self.t, os.path.getmtime(self.log))
        except OSError:
            return
        for l in data.split(b"\n"):
            if b'"text":"[Request interrupted by user' in l:
                m = re.search(rb'"timestamp":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)', l)
                t = calendar.timegm(time.strptime(m.group(1).decode(), "%Y-%m-%dT%H:%M:%S")) if m else 0
                if t >= int(self.t0): self.end, self.tend = "cut", t

    def state(self, now=None):
        """(종류, 표시 글). 종류: run wait stall done part fail dead"""
        now = now or time.time()
        if self.kind == "claude":
            if self.end: return ("cut", "중단함") if self.end == "cut" else ("done", "대답 끝")
            if self.ask: return "ask", "답을 기다리는 중"
            if now - self.t > (900 if self.busy else 300): return "stall", "멈춘 것 같음"      # 명령 하나는 10분까지 돌 수 있음
            return "run", "Claude 일하는 중"
        short = self.total is not None and self.done_n < self.total
        if self.end == "fail": return "fail", "실패"
        if self.end == "end":
            if short: return "part", "덜 끝남"
            return ("part", "끝남 (실패 있음)") if self.bad else ("done", "완료")
        if self.kind == "pid" and self.pid:
            b = _born(self.pid)
            if b is None or (b and self.born and b != self.born):
                if self.tend is None: self.tend = now
                if self.total is not None and not short:
                    return ("part", "끝남 (실패 있음)") if self.bad else ("done", "완료")
                return "dead", "중간에 꺼짐"
        if now - self.t > max(self.stall, self.gap * 3): return "stall", "멈춘 것 같음"
        if self.kind == "studio" and self.t == self.t0: return "wait", "시작 기다리는 중"
        return "run", "작업 중"

    def percent(self):
        if not self.total: return None
        f = min(self.done_n / self.total, 1.0)
        d = 2 if self.total >= 1000 else 1 if self.total > 100 else 0
        k = 10 ** d
        return "%.*f%%" % (d, int(f * 100 * k + 1e-9) / k)        # 내림: 다 끝나기 전에는 100% 가 안 나옴

    def count(self):
        if self.kind == "claude": return "도구 {:,}번".format(self.done_n)
        if self.total is None: return "{:,}개 완료".format(self.done_n)
        return "총 {:,}개 중 {:,}개 완료".format(self.total, self.done_n)

    def left(self, now):
        if not self.total or not self.done_n or self.done_n >= self.total: return None
        return max(0, (self.tcount - self.tb) / self.done_n * (self.total - self.done_n) - (now - self.tcount))


def _ago(s):
    s = int(max(0, s))
    if s < 60: return "%d초" % s
    if s < 3600: return "%d분 %d초" % (s // 60, s % 60) if s < 600 else "%d분" % (s // 60)
    return "%d시간 %d분" % (s // 3600, s % 3600 // 60)


def _detail(j, st, now):
    """막대 아래 두 줄."""
    a = j.note if st == "fail" and j.note else j.cur
    a = ("까닭: " if st == "fail" and j.note else "마지막: " if st in ("dead", "stall", "fail") else "" if st in ("done", "part") else "지금: ") + a if a else ""
    if st in ("done", "part"): a = j.note
    if j.kind == "claude" and st == "run":
        b = "%s 전에 움직임  ·  %s째  ·  %s" % (_ago(now - j.t), _ago(now - j.tb), j.count())
    elif st == "ask":
        b = "%s째 기다림" % _ago(now - j.t)
    elif st in ("done", "part", "fail", "dead", "cut"):
        b = "%s 걸림" % _ago((j.t if st == "dead" else j.tend or j.t) - j.tb)
    elif st == "stall":
        b = "%s째 그대로" % _ago(now - j.t)
    elif st == "wait":
        b = "%s째 기다림" % _ago(now - j.t0)
    else:
        b = "%s 전에 움직임  ·  %s째" % (_ago(now - j.t), _ago(now - j.tb))
        l = j.left(now)
        if l is not None and j.done_n >= 3 and st == "run": b += "  ·  약 %s 남음" % _ago(l)
    if j.bad: b = "실패 {:,}개  ·  ".format(j.bad) + b
    return a, b


def _expired(j, st, jobs, now):
    """끝난 줄을 창에서 치울 때인지. 잘 끝난 것 10분, 문제 있는 것 30분, 같은 작업을 다시 돌렸으면 앞의 문제 줄은 바로."""
    if st in ("done", "cut"): return now - (j.tend or now) > 600
    if st not in ("part", "fail", "dead"): return False
    return now - (j.tend or now) > 1800 or any(o.title == j.title and o.kind == j.kind and o.t0 > j.t0 for o in jobs)


def _jobs():
    out = []
    for p in sorted(glob.glob(os.path.join(DIR, "*.log"))):
        j = Job(p); j.read(); j.watch_claude()
        if j.title: out.append(j)
    return out


# ───────────────────────── Studio 기록 파일 따라 읽기 ─────────────────────────
class StudioTail:
    RX = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?Z.*?\] PGT\|(.*?)\r?$")

    def __init__(self):
        self.files, self.next = {}, 0

    def poll(self, jobs):
        """jobs = 아직 안 끝난 studio 작업. 이름이 맞고 그 작업 시작 뒤에 찍힌 줄만 반영."""
        if time.time() > self.next:
            self.next = time.time() + 2
            for p in glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\logs\*_Studio_*.log")):
                try:
                    if p not in self.files and time.time() - os.path.getmtime(p) < 600:
                        self.files[p] = [max(0, os.path.getsize(p) - 262144), b""]
                except OSError:
                    pass
        for p, st in self.files.items():
            try:
                with open(p, "rb") as f:
                    f.seek(st[0]); data = f.read()
            except OSError:
                continue
            if not data: continue
            st[0] += len(data)
            lines = (st[1] + data).split(b"\n")
            st[1] = lines.pop()
            for l in lines:
                if b"PGT|" not in l: continue
                m = self.RX.match(l.decode("utf-8", "replace"))
                if not m: continue
                t = calendar.timegm(time.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S")) + float(m.group(2) or 0)
                name, _, rest = m.group(3).partition("|")
                for j in reversed(jobs):
                    if j.title == name and t >= j.t0 - 0.5 and j.end is None:
                        ev = _marker(rest); ev["t"] = t
                        Progress("", _path=j.path)._w(ev)
                        j.read()
                        break


def _marker(rest):
    """'3|60|지금' / 'end|메모' / 'fail|까닭' → 기록 한 줄"""
    a = rest.split("|", 2)
    if a[0] in ("end", "fail"): return {"e": a[0], "note": "|".join(a[1:])[:300]}
    ev = {}
    if a[0].isdigit(): ev["done"] = int(a[0])
    if len(a) > 1 and a[1].isdigit(): ev["total"] = int(a[1])
    if len(a) > 2 and a[2]: ev["now"] = a[2][:200]
    return ev


# ───────────────────────── 창 ─────────────────────────
def open_window():
    """창을 띄운다 (이미 떠 있으면 새로 뜬 쪽이 바로 꺼짐). PROGRESS_WINDOW=0 이면 안 띄움."""
    if os.environ.get("PROGRESS_WINDOW") == "0" or not WIN: return
    exe = None
    if os.path.basename(sys.executable or "").lower().startswith("python") and "blender" not in sys.executable.lower():
        c = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        if os.path.lexists(c): exe = c
    exe = exe or shutil.which("pythonw") or shutil.which("pyw")       # Blender 안에서는 PC 에 깔린 파이썬을 찾음
    if not exe: return
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("PYTHON")}
    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True, env=env, cwd=ROOT)
    for flags in (0x01000208, 0x00000208):            # 부모(도구 호출)가 끝나도 남게 떼어 냄. 앞엣것이 막히면 뒤엣것
        try:
            subprocess.Popen([exe, os.path.abspath(__file__), "window"], creationflags=flags, **kw); return
        except OSError:
            pass


COL = {"run": "#4aa3ff", "wait": "#9aa4b2", "stall": "#ffb020", "done": "#3ecf6e", "part": "#ffb020", "fail": "#ff5a52", "dead": "#ff5a52", "cut": "#9aa4b2", "ask": "#c58bff"}


def window():
    import msvcrt, tkinter as tk
    from tkinter import font as tkfont
    os.makedirs(DIR, exist_ok=True)
    lock = open(os.path.join(DIR, "window.lock"), "a+")
    try:
        lock.seek(0); msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)      # 창은 하나만
    except OSError:
        return
    for p in glob.glob(os.path.join(DIR, "*.log")):                          # 이틀 지난 기록 정리
        try:
            if time.time() - os.path.getmtime(p) > 172800: os.remove(p)
        except OSError:
            pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    root.withdraw()
    root.title("작업 진행")
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    SW, SH = root.winfo_screenwidth(), root.winfo_screenheight()
    W = int(max(SW * 0.23, SH * 0.36))                 # 화면 비율 기준 (어떤 화면이든 같은 느낌)
    u = W / 100.0
    fam = "맑은 고딕"
    def F(k, b=False): return tkfont.Font(family=fam, size=-max(10, int(u * k)), weight="bold" if b else "normal")
    f_title, f_big, f_small = F(4.2, True), F(5.2, True), F(3.6)
    cv = tk.Canvas(root, width=W, height=10, bg="#1b1f27", highlightthickness=1, highlightbackground="#3a4250")
    cv.pack()

    wa = wintypes.RECT()
    ctypes.windll.user32.SystemParametersInfoW(48, 0, ctypes.byref(wa), 0)
    cfg_path = os.path.join(DIR, "window.json")
    try:
        cfg = json.load(open(cfg_path, encoding="utf-8"))
    except Exception:
        cfg = {}
    S = {"right": cfg.get("right", wa.right - int(u * 2)), "bottom": cfg.get("bottom", wa.bottom - int(u * 2)),
         "small": cfg.get("small", False), "h": 0, "shown": False, "empty": time.time(), "drag": None}
    S["right"], S["bottom"] = min(max(S["right"], W), SW), min(max(S["bottom"], 60), SH)
    jobs, seen, tail = {}, set(), StudioTail()
    t_open = time.time()

    def save():
        try:
            json.dump({k: S[k] for k in ("right", "bottom", "small")}, open(cfg_path, "w", encoding="utf-8"))
        except OSError:
            pass

    def cut(text, font, width):
        text = text.replace("\n", " ")
        if font.measure(text) <= width: return text
        while text and font.measure(text + "…") > width: text = text[:-1]
        return text + "…"

    def draw(rows, now):
        cv.delete("all")
        pad, y, n = u * 4, u * 3, 0
        x1 = W - pad
        cv.create_text(pad, y, text="작업 진행", anchor="nw", fill="#8b95a5", font=f_small)
        cv.create_text(x1, y - u, text="✕", anchor="ne", fill="#8b95a5", font=f_big, tags="x")
        cv.create_text(x1 - u * 9, y - u, text="▢" if S["small"] else "—", anchor="ne", fill="#8b95a5", font=f_big, tags="m")
        y += u * 7
        for j, (st, label) in rows[:5]:
            c = COL[st]
            lw = f_title.measure(label)
            cv.create_text(x1, y, text=label, anchor="ne", fill=c, font=f_title)
            r = u * 1.1
            on = st != "run" or int(now * 2) % 2 == 0                      # 작업 중이면 점이 깜빡임
            cv.create_oval(x1 - lw - u * 4, y + u * 2, x1 - lw - u * 4 + 2 * r, y + u * 2 + 2 * r, fill=c if on else "#1b1f27", outline=c)
            cv.create_text(pad, y, text=cut(j.title, f_title, W - 2 * pad - lw - u * 6), anchor="nw", fill="#ffffff", font=f_title)
            y += u * 7
            if st in ("done", "cut"):                                       # 잘 끝난 것은 한 줄로 줄여 자리를 아낌
                cv.create_text(pad, y - u, text="%s  ·  %s 걸림" % (j.count(), _ago((j.tend or j.t) - j.tb)), anchor="nw", fill="#8b95a5", font=f_small)
                y += u * 7
                continue
            pc = j.percent()
            if pc:
                cv.create_text(x1, y, text=pc, anchor="ne", fill=c, font=f_big)
            if j.kind != "claude":
                cv.create_text(pad, y, text=j.count(), anchor="nw", fill="#ffffff", font=f_big)
                y += u * 8.5
            if pc:                                                          # 총 개수를 모르면 막대도 안 그림
                h = u * 3
                cv.create_rectangle(pad, y, x1, y + h, fill="#313846", width=0)
                w = (x1 - pad) * min(j.done_n / j.total, 1)
                if j.done_n: cv.create_rectangle(pad, y, pad + max(w, 2), y + h, fill=c, width=0)
                y += h + u * 1.5
            if not S["small"]:
                a, b = _detail(j, st, now)
                if a:
                    cv.create_text(pad, y, text=cut(a, f_small, W - 2 * pad), anchor="nw", fill="#c5ccd8", font=f_small); y += u * 5.4
                cv.create_text(pad, y, text=cut(b, f_small, W - 2 * pad), anchor="nw", fill=c if st == "stall" else "#8b95a5", font=f_small); y += u * 5.4
            y += u * 3
        if len(rows) > 5:
            cv.create_text(pad, y, text="그 밖에 %d개 작업" % (len(rows) - 5), anchor="nw", fill="#8b95a5", font=f_small); y += u * 6
        h = int(y)
        if h != S["h"]:
            S["h"] = h
            cv.config(height=h); place()

    def place():
        root.geometry("%dx%d+%d+%d" % (W + 2, S["h"] + 2, S["right"] - W, S["bottom"] - S["h"]))

    def show():
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id()) or root.winfo_id()
        ex = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
        ctypes.windll.user32.SetWindowLongW(hwnd, -20, ex | 0x08000000 | 0x80)     # 떠도 입력 초점을 안 뺏음, 작업 표시줄에 안 나옴
        root.deiconify(); root.attributes("-topmost", True)
        S["shown"] = True

    def tick():
        now = time.time()
        for p in glob.glob(os.path.join(DIR, "*.log")):
            if p in seen: continue
            j = Job(p); j.read()
            if not j.title: continue
            seen.add(p)
            st = j.state(now)[0]
            old = now - j.t
            if st in ("done", "part", "fail", "dead", "cut") and old > 60 and j.t < t_open: continue    # 예전에 끝난 것
            if st in ("stall", "wait") and j.kind != "pid" and old > 3600: continue              # 버려진 것
            if j.kind == "claude" and old > 3600: continue                  # 앱이 꺼져 끝 표시를 못 남긴 대화
            jobs[p] = j
        for p in [p for p in jobs if not os.path.exists(p)]: del jobs[p]      # 새 질문을 받으면 그 대화의 앞 줄은 지워짐
        for j in jobs.values(): j.read(); j.watch_claude()
        tail.poll([j for j in jobs.values() if j.kind == "studio" and j.end is None])
        rows = []
        for p, j in list(jobs.items()):
            s = j.state(now)
            if _expired(j, s[0], jobs.values(), now):
                del jobs[p]; continue
            rows.append((j, s))
        rank = {"done": 2, "cut": 2, "part": 1, "fail": 1, "dead": 1}                  # 도는 것 → 문제 있는 것 → 잘 끝난 것
        rows.sort(key=lambda r: (rank.get(r[1][0], 0), -r[0].t0))
        if rows:
            S["empty"] = now
            draw(rows, now)
            if not S["shown"]: show()
        elif S["shown"] or now - S["empty"] > 5:
            root.destroy(); return
        root.after(250, tick)

    def press(e): S["drag"] = (e.x_root, e.y_root, S["right"], S["bottom"])

    def move(e):
        if S["drag"]:
            a = S["drag"]; S["right"], S["bottom"] = a[2] + e.x_root - a[0], a[3] + e.y_root - a[1]; place()

    def release(e):
        a, S["drag"] = S["drag"], None
        if a and abs(e.x_root - a[0]) + abs(e.y_root - a[1]) < 4 and e.y < u * 9:
            if e.x > W - u * 11: root.destroy(); return
            if e.x > W - u * 21: S["small"] = not S["small"]
        save()

    cv.bind("<Button-1>", press); cv.bind("<B1-Motion>", move); cv.bind("<ButtonRelease-1>", release)
    tick()
    root.mainloop()


# ───────────────────────── Claude 가 일하는 중인지 (.claude/settings.json 훅이 부름) ─────────────────────────
def _tool_text(name, inp):
    """도구 이름 → 한국어 한 줄. None = 보일 것 없는 도구."""
    if name.startswith(("mcp__ccd_turn__", "mcp__ccd_session")): return None
    f = os.path.basename(str(inp.get("file_path") or inp.get("path") or "").replace("\\", "/"))
    if name in ("Bash", "PowerShell"):
        d = str(inp.get("description") or "")
        return "명령 실행 중" + (" — " + d if re.search("[가-힣]", d) else "")       # 영어 설명은 안 보임
    if name in ("Edit", "Write", "NotebookEdit"): return "파일 고치는 중 " + f
    if name in ("Read", "Grep", "Glob"): return "파일 읽는 중 " + f
    if name == "Skill": return "스킬 읽는 중 " + str(inp.get("skill") or "")
    if name in ("Agent", "Task"): return "도우미에게 맡기는 중"
    if name in ("WebSearch", "WebFetch"): return "웹에서 찾는 중"
    for k, v in (("Roblox_Studio", "Studio 에서 작업 중"), ("blender", "Blender 에서 작업 중"), ("computer-use", "화면 보는 중"),
                 ("Browser", "브라우저 보는 중"), ("chrome", "브라우저 보는 중")):
        if k in name: return v
    return "도구 쓰는 중"


def hook():
    """표준 입력으로 훅 내용을 받는다. 아무것도 출력하지 않고 늘 0 으로 끝남 (대화에 끼어들지 않게)."""
    try:
        d = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", "replace"))
        ev, sid = d.get("hook_event_name"), re.sub(r"\W", "", str(d.get("session_id")))[:16]
        os.makedirs(DIR, exist_ok=True)
        mine = sorted(glob.glob(os.path.join(DIR, "claude-%s-*.log" % sid)))

        def begin(text):
            for p in mine:
                try:
                    os.remove(p)
                except OSError:
                    pass
            # 훅은 동시에 여러 개 돌 수 있음 → 도중에 만드는 줄은 이름을 고정하고 먼저 만든 쪽만 시작 줄을 씀
            path = os.path.join(DIR, "claude-%s-%013d.log" % (sid, time.time() * 1000 if ev == "UserPromptSubmit" else 0))
            try:
                os.close(os.open(path, os.O_CREAT | os.O_EXCL))
            except FileExistsError:
                time.sleep(0.3); return Progress("", _path=path)
            p = Progress("", _path=path)
            p._w({"e": "start", "kind": "claude", "title": text, "log": d.get("transcript_path")})
            p.now("생각하는 중")
            open_window()
            return p

        if ev == "UserPromptSubmit":
            t = re.sub(r"<(\S+)[^>]*>.*?</\1>|<[^>]*>", " ", str(d.get("prompt") or ""), flags=re.S)
            begin(re.sub(r"\s+", " ", t).strip()[:80] or "이어서 일하는 중")
            return
        if ev == "SessionEnd":
            for p in mine: os.remove(p)
            return
        j = None
        if mine:
            j = Job(mine[-1]); j.read()
        if ev in ("Stop", "StopFailure"):
            if j: Progress("", _path=j.path)._w({"e": "end"} if ev == "Stop" else {"e": "end", "note": "오류로 멈춤"})
            return
        if j and j.end and (d.get("agent_id") or time.time() - j.tend < 3): return      # 답이 끝난 뒤 늦게 온 알림
        p = Progress("", _path=j.path) if j else begin("이어서 일하는 중")
        if ev == "PreToolUse":
            t = _tool_text(d.get("tool_name") or "", d.get("tool_input") or {})
            if d.get("tool_name") in ("AskUserQuestion", "ExitPlanMode"): p._w({"now": "질문에 답해 주세요", "ask": 1})
            elif t: p._w({"now": t[:200], "n": 1, "busy": 1})
        elif ev in ("PostToolUse", "PostToolUseFailure"): p.now("생각하는 중")
        elif ev == "PermissionRequest": p._w({"now": "허락할지 골라 주세요", "ask": 1})
    except Exception:
        pass


# ───────────────────────── 명령줄 ─────────────────────────
def _find(title):
    for j in reversed(_jobs()):
        if j.kind != "claude" and j.title == title and j.end is None: return j
    print("진행 중인 작업이 없음: " + title); sys.exit(1)


def _decode(b):
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp949", "replace")


def _run(title, total, match, stall, cmd):
    """명령을 감싸 돌리며(cmd=None 이면 파이프로 받은 글) 출력 줄로 개수를 센다. 종료 코드는 그대로 돌려줌."""
    rx = re.compile(match) if match else None
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
    last, why, code = "", "", 0
    with Progress(title, total, stall) as p:
        src = sys.stdin.buffer
        if cmd:
            try:
                pr = subprocess.Popen([shutil.which(cmd[0]) or cmd[0]] + cmd[1:], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            except OSError:
                p.fail("프로그램을 찾을 수 없음: " + cmd[0]); print("프로그램을 찾을 수 없음: " + cmd[0]); return 127
            src = pr.stdout
        for raw in src:
            line = _decode(raw).rstrip()
            if line.startswith("PGT|"):                   # 명령 쪽에서 직접 알리는 줄 (대화에는 안 보냄)
                ev = _marker(line[4:].partition("|")[2])
                if ev.get("e") == "fail": why = ev["note"]
                elif "e" not in ev: p._w(ev)
                continue
            sys.stdout.write(line + "\n"); sys.stdout.flush()
            if not line.strip(): continue
            last = line.strip()
            if re.match(r"\w+(Error|Exception)\b", last): why = last          # 마지막 줄보다 진짜 오류 줄을 까닭으로
            m = rx.search(line) if rx else None
            if m:
                p._w({"n": 1, "now": (m.group(1) if m.groups() and m.group(1) else last)[:200]})
        if cmd: code = pr.wait()
        if code or (why and not cmd): p.fail("%s%s" % (why or last, " (종료 코드 %d)" % code if code else ""))
    return code


def main():
    import argparse
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    argv, cmd = sys.argv[1:], []
    if "--" in argv:
        i = argv.index("--"); argv, cmd = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description="진행 막대 (설명: .claude/skills/progress-bar/SKILL.md)")
    sp = ap.add_subparsers(dest="c", required=True)
    for c, h in (("run", "명령을 감싸 돌리며 세기: run 이름 --total N --match 정규식 -- 명령..."),
                 ("pipe", "파이프로 받은 줄을 세기: ... | pipe 이름 --total N --match 정규식"),
                 ("start", "작업 시작"), ("studio", "Studio execute_luau 작업 시작 (숫자는 print 로)")):
        q = sp.add_parser(c, help=h); q.add_argument("title"); q.add_argument("--total", type=int); q.add_argument("--stall", type=float, default=STALL)
        if c in ("run", "pipe"): q.add_argument("--match")
    q = sp.add_parser("add", help="N개 끝남"); q.add_argument("title"); q.add_argument("n", nargs="?", type=int, default=1); q.add_argument("--now"); q.add_argument("--bad", action="store_true")
    for c in ("done", "fail"):
        q = sp.add_parser(c); q.add_argument("title"); q.add_argument("note", nargs="?", default="")
    sp.add_parser("status", help="작업마다 한 줄"); sp.add_parser("window"); sp.add_parser("hook")
    a = ap.parse_args(argv)
    if a.c == "window": return window()
    if a.c == "hook": return hook()
    if a.c == "run":
        if not cmd: ap.error("-- 뒤에 돌릴 명령이 필요함")
        sys.exit(_run(a.title, a.total, a.match, a.stall, cmd))
    if a.c == "pipe": sys.exit(_run(a.title, a.total, a.match, a.stall, None))
    if a.c in ("start", "studio"):
        Progress(a.title, a.total, a.stall, _kind="studio" if a.c == "studio" else "cli"); return
    if a.c == "status":
        for j in _jobs()[-10:]:
            print("%s | %s | %s %s | %s" % (j.title, j.state()[1], j.count(), j.percent() or "", " / ".join(x for x in _detail(j, j.state()[0], time.time()) if x)))
        return
    p = Progress("", _path=_find(a.title).path)
    if a.c == "add":
        ev = {"n": a.n}
        if a.bad: ev["bad"] = a.n
        if a.now: ev["now"] = a.now
        p._w(ev)
    elif a.c == "done": p.done(a.note)
    else: p.fail(a.note)


if __name__ == "__main__":
    main()

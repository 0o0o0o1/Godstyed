# 진행 막대 — 기록을 읽는 쪽, Roblox Studio 기록, 창, 점검. 구조는 progress.py 머리글.
import sys, os, json, time, glob, re, calendar
import progress as P
from progress import T, WIN, STALL, num, txt, put, conf, save_conf, log_error

if WIN:
    import ctypes
    from ctypes import wintypes


# ───────────────────────── 바깥 상태: 프로세스 (시험할 때는 가짜로 바꿔 끼움) ─────────────────────────
class Env:
    """프로세스가 살아 있는지, 일하고 있는지."""

    def __init__(self):
        self.at, self.kids, self.names, self.used, self.every = 0.0, {}, set(), {}, 3.0

    def alive(self, pid, born):
        b = P._born(pid)
        return b is not None and (not b or not born or b == born)

    def _look(self, now):
        if now - self.at < self.every or not WIN: return
        self.at, self.kids, self.names = now, {}, set()

        class PE(ctypes.Structure):
            _fields_ = [("size", wintypes.DWORD), ("a", wintypes.DWORD), ("pid", wintypes.DWORD), ("b", ctypes.c_size_t), ("c", wintypes.DWORD), ("d", wintypes.DWORD),
                        ("ppid", wintypes.DWORD), ("e", wintypes.LONG), ("f", wintypes.DWORD), ("name", wintypes.WCHAR * 260)]
        k = P._k
        k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        k.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        k.Process32FirstW.argtypes = k.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(PE)]
        h = k.CreateToolhelp32Snapshot(2, 0)
        if h in (None, ctypes.c_void_p(-1).value): return
        try:
            e = PE(); e.size = ctypes.sizeof(PE); ok = k.Process32FirstW(h, ctypes.byref(e))
            while ok:
                self.kids.setdefault(e.ppid, []).append(e.pid); self.names.add(e.name.lower())
                ok = k.Process32NextW(h, ctypes.byref(e))
        finally:
            k.CloseHandle(h)

    def busy(self, root, now):
        """root 와 그 아래 프로세스들이 CPU 를 쓰고 있나. 두 번 재야 알 수 있어 처음에는 None."""
        old = self.used.get(root)
        if old and now - old[0] < self.every: return old[2]
        self._look(now)
        total, todo, seen = 0.0, [(root, 0)], set()
        while todo:
            pid, since = todo.pop()
            if pid in seen or not pid: continue
            seen.add(pid)
            b = P._born(pid, cpu=True)
            if b is None or (b[0] and b[0] < since): continue              # 번호만 같은 남의 프로세스
            total += b[1]
            todo += [(c, b[0]) for c in self.kids.get(pid, ())]
        r = None if not old else total < old[1] or (total - old[1]) / (now - old[0]) > 0.05
        self.used[root] = (now, total, r)
        return r

    def studio(self, now):
        self._look(now)
        return not WIN or not self.names or "robloxstudiobeta.exe" in self.names


# ───────────────────────── 기록 하나 ─────────────────────────
class Job:
    def __init__(self, path=None):
        self.path, self.pos, self.buf = path, 0, b""
        self.title, self.total, self.stall, self.kind, self.pid, self.born, self.root = "", None, STALL, "", None, None, None
        self.done_n = self.bad = 0
        self.unit = self.note = self.cur = self.at = ""
        self.t0 = self.tb = self.t = self.tcount = 0.0       # 시작, 시간 재기 시작, 마지막 움직임, 마지막으로 개수가 오른 때
        self.gap = self.work = self.live = 0.0               # 가장 길던 간격, CPU 를 쓰던 마지막 때, 살아 있던 마지막 때
        self.steps = []                                      # (때, 개수) — 남은 시간 셈
        self.sig = False                                     # studio: 숫자가 한 번이라도 왔는지
        self.end = self.tend = None                          # None / "end" / "fail" / "cut"
        self.hid = None                                      # 창에서 치웠을 때의 상태: "open" / "closed"
        self.ask, self.busy, self.log, self.logpos, self.bg, self.err = False, False, None, None, 0, False      # Claude 줄 전용
        self.tools, self.off, self.of, self.ask_id, self.ask_t = {}, set(), {}, None, 0.0
        self.past = None                                     # 같은 작업이 지난번에 걸린 시간
        self.over = False                                    # 끝난 지 오래됨 → 창이 더 안 살핌
        self.was, self.flash, self.ease = None, 0.0, None    # 창 전용: 앞 박자의 상태, 밝게 보일 때까지, 그려진 막대 길이

    def read(self):
        if not self.path: return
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
                self.feed(json.loads(l.decode("utf-8", "replace")))
            except Exception:                                # 잘못 적힌 줄 하나 때문에 나머지를 못 읽으면 안 됨
                pass

    def feed(self, ev):
        if not isinstance(ev, dict): return
        t = num(ev.get("t"))
        t = self.t if t is None else min(t, time.time() + 5)
        e = ev.get("e")
        if e == "start":
            self.title, self.kind, self.at = txt(ev.get("title"), 120), str(ev.get("kind") or ""), txt(ev.get("at") or "", 40)
            n = num(ev.get("total")); self.total = n if n is not None and n >= 0 else None
            self.stall, self.pid, self.born, self.root = num(ev.get("stall")) or STALL, num(ev.get("pid")), num(ev.get("born")), num(ev.get("root"))
            self.t0 = self.tb = self.t = self.tcount = self.live = t
            self.log = ev.get("log") if isinstance(ev.get("log"), str) else None
            return
        if e == "hide":
            self.hid = "closed" if self.end or ev.get("st") == "closed" else "open"; return
        if self.kind == "claude": return self._feed_claude(ev, e, t)
        if self.kind == "studio" and not self.sig: self.sig, self.tb = True, t       # 기다린 시간은 빼고 첫 숫자부터 잼
        else: self.gap = max(self.gap, t - self.t)
        self.t = max(self.t, t)
        old = self.done_n
        n = ev.get("n")
        if n is not None: self.done_n += 1 if num(n) is None else num(n)
        if num(ev.get("done")) is not None: self.done_n = num(ev["done"])
        self.done_n = max(0, self.done_n)
        if num(ev.get("total")) is not None and num(ev["total"]) >= 0: self.total = num(ev["total"])
        if "unit" in ev: self.unit = txt(ev["unit"], 8)
        if self.done_n < old: self.tb, self.steps, self.bad = t, [], 0               # 처음부터 다시 셈
        if self.done_n != old:
            self.tcount = t; self.steps.append((t, self.done_n))
            if len(self.steps) > 600: self.steps = self.steps[::2]
        self.bad += num(ev.get("bad")) or 0
        if "now" in ev: self.cur = txt(ev["now"])
        if e in ("end", "fail"):
            self.end, self.note, self.tend = e, txt(ev.get("note") or "", 300), t

    def _feed_claude(self, ev, e, t):
        if e in ("end", "cut"):
            if self.end == "cut": return
            self.end, self.tend, self.t = e, t, max(self.t, t)
            self.bg, self.err, self.note = num(ev.get("bg")) or 0, bool(ev.get("err")), txt(ev.get("note") or "", 300)
            self.tools, self.ask, self.busy = {}, False, False
            return
        if self.end == "cut" and t < self.tend + 5: return                 # 중단 직후 늦게 온 알림
        cur, i = txt(ev.get("now") or ""), ev.get("id")
        self.done_n += num(ev.get("n")) or 0
        if "off" in ev:                                                    # 도구 하나가 끝남 (id 로 짝을 맞춤: 동시에 여러 개 돌 수 있음)
            if self.end: return
            if ev["off"]: self.off.add(ev["off"]); self.tools.pop(ev["off"], None)
            else: self.tools.clear()
            if self.ask and self.ask != "id" and ev.get("of") not in (None, self.ask): cur = self.cur       # 허락을 기다리는 도구는 따로 있음
            else:
                self.ask = False
                if self.tools: cur = list(self.tools.values())[-1]
        else:
            if i and i in self.off: self.t = max(self.t, t); return        # 끝 알림이 시작 알림보다 먼저 온 짧은 도구
            self.end = self.tend = None                                    # 끝난 뒤 다시 움직이면 이어서 일하는 것
            if self.ask_id and t - self.ask_t > 1.5 and not ev.get("sub") and not ev.get("ask"):
                self.tools.pop(self.ask_id, None); self.ask_id = None      # 사용자가 거절하면 끝 알림이 안 옴 → Claude 가 다음 도구를 쓰면 끝난 것
            self.ask = (ev.get("for") or "id") if ev.get("ask") else False
            if ev.get("for"):
                self.ask_t = t
                self.ask_id = next((k for k in reversed(list(self.tools)) if self.of.get(k) == ev["for"]), None)
            if i: self.tools[i], self.of[i] = cur, ev.get("of")
        self.busy = bool(self.tools or ev.get("busy"))
        self.cur, self.t = cur or self.cur, max(self.t, t)

    def watch_claude(self):
        """대화 기록 파일이 자라면 '움직임'으로 치고, 사용자가 중단했는지도 거기서 안다 (중단 때 훅이 안 불리는 버전이 있음)."""
        if self.kind != "claude" or self.end or not self.log: return
        try:
            size = os.path.getsize(self.log)
            if self.logpos is None: self.logpos = max(0, size - 65536)
            if size <= self.logpos: return
            with open(self.log, "rb") as f:
                f.seek(self.logpos); data = f.read(8 << 20)
            self.logpos += data.rfind(b"\n") + 1 or (len(data) if len(data) == 8 << 20 else 0)
            self.t = max(self.t, min(os.path.getmtime(self.log), time.time()))
        except OSError:
            return
        for l in data.split(b"\n"):
            if b'"text":"[Request interrupted by user' in l:
                m = re.search(rb'"timestamp":"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)', l)
                t = calendar.timegm(time.strptime(m.group(1).decode(), "%Y-%m-%dT%H:%M:%S")) if m else 0
                if t >= int(self.t0): self._feed_claude({}, "cut", t)

    # ── 상태 ──
    def state(self, now, env):
        """run slow wait quiet stall done part bad fail dead / Claude: run think stall ask done err cut"""
        if self.kind == "claude":
            if self.end: return "cut" if self.end == "cut" else "err" if self.err else "done"
            if self.ask: return "ask"
            idle = now - self.t
            return "stall" if idle > 900 else "think" if idle > 300 and not self.busy else "run"        # 명령 하나는 10분까지 돌 수 있음
        short = self.total is not None and self.done_n < self.total
        if self.end == "fail": return "fail"
        if self.end == "end": return "part" if short else "bad" if self.bad else "done"
        if self.pid:
            if env.alive(self.pid, self.born): self.live = now
            else:
                if self.tend is None: self.tend = max(self.t, self.live)
                return "dead" if short or self.total is None else "bad" if self.bad else "done"
        idle, limit = now - self.t, max(self.stall, self.gap * 3)
        if self.kind == "studio" and not self.sig: return "wait" if idle < 300 else "quiet"
        root = self.root or self.pid
        if root and idle > min(20, limit / 2) and env.busy(root, now): self.work = now
        if idle <= limit: return "run"
        if now - self.work < 30: return "slow"
        if self.kind == "studio" and not env.studio(now):
            if self.tend is None: self.tend = now
            self.note = T("d_studio_gone"); return "dead"
        return "stall"

    def label(self, st):
        if self.kind == "claude" and st in ("run", "done"): return T("st_claude" if st == "run" else "st_answered")
        return T({"slow": "st_run", "bad": "st_part_bad"}.get(st, "st_" + st))

    def percent(self):
        if not self.total: return None
        f = min(self.done_n / self.total, 1.0)
        d = 0 if self.unit == "%" or not self.done_n else 2 if self.total >= 1000 else 1 if self.total > 100 else 0
        k = 10 ** d
        return "%.*f%%" % (d, int(f * 100 * k + 1e-9) / k)        # 내림: 다 끝나기 전에는 100% 가 안 나옴

    def count(self):
        c = lambda x: "{:,}".format(x)
        if self.kind == "claude": return T("c_tools", c(self.done_n))
        if self.total == 0 and not self.done_n: return T("c_none")
        if self.unit == "%": return T("c_pct", c(self.done_n))
        if self.total is None: return T("c_open", c(self.done_n))
        return T("c_over" if self.done_n > self.total else "c_total", *((c(self.done_n), c(self.total)) if self.done_n > self.total else (c(self.total), c(self.done_n))))

    def left(self, now):
        """남은 시간(초). 최근 속도를 더 믿음. 모르면 None."""
        if not self.total or self.done_n >= self.total or len(self.steps) < 2 or self.done_n < 3: return None
        per = (self.tcount - self.tb) / self.done_n
        want = self.done_n - max(5, self.done_n * 0.3)
        for t, n in reversed(self.steps):
            if n <= want:
                per = per * 0.35 + (self.tcount - t) / (self.done_n - n) * 0.65; break
        idle = now - self.tcount
        if idle > per * 5 + 10: return None                       # 예상과 너무 달라짐 → 엉터리 숫자를 보이지 않음
        return max(0.0, per * (self.total - self.done_n) - idle)


def ago(s):
    s = int(max(0, s))
    if s < 60: return T("s", s)
    if s < 600: return T("ms", s // 60, s % 60)
    if s < 3600: return T("m", s // 60)
    if s < 86400: return T("hm", s // 3600, s % 3600 // 60)
    return T("dh", s // 86400, s % 86400 // 3600)


def detail(j, st, now, where=False):
    """막대 아래 두 줄 (지금 하는 일, 시간)."""
    dot = "  ·  "
    if st in ("done", "part", "bad", "err", "cut"): a = j.note
    elif st == "quiet": a = T("d_quiet")
    elif st in ("fail", "dead") and j.note: a = T("d_why") + j.note
    else: a = (T("d_last" if st in ("dead", "stall", "fail") else "d_now") + j.cur) if j.cur else ""
    b = []
    if st == "ask": b = [T("d_waited", ago(now - j.t))]
    elif st in ("wait", "quiet"): b = [T("d_waited", ago(now - j.t0))]
    elif st == "stall": b = [T("d_same", ago(now - j.t))]
    elif st in ("done", "part", "bad", "fail", "dead", "cut", "err"):
        b = [T("d_took", ago((j.tend or j.t) - j.tb))]
        if j.bg: b.append(T("d_bg", j.bg))
    else:
        b = [T("d_slow") if st == "slow" else T("d_moved", ago(now - j.t)), T("d_for", ago(now - j.tb))]
        if j.kind == "claude": b.append(j.count())
        else:
            left = j.left(now)
            if left is not None: b.append(T("d_left", ago(left)) if left >= 1 else T("d_soon"))
            elif j.past and j.total and j.done_n < j.total: b.append(T("d_past", ago(j.past)))
    if j.bad: b.insert(0, T("c_bad", "{:,}".format(j.bad)))
    if where and j.at: b.append(j.at)
    return a, dot.join(b)


OPEN = ("run", "slow", "wait", "quiet", "stall", "ask", "think")


def newest(jobs):
    """같은 이름·종류 가운데 가장 늦게 시작한 때."""
    d = {}
    for j in jobs: d[j.kind, j.title] = max(d.get((j.kind, j.title), 0), j.t0)
    return d


def visible(j, st, now, new):
    """창에 보일 줄인지. 끝난 것·버려진 것은 때가 되면 치움. new = newest(모든 작업)"""
    if j.hid == "closed" or (j.hid == "open" and st in OPEN + ("done", "cut")): return False
    if st in ("done", "cut"): return now - (j.tend or j.t) <= 600                                    # 잘 끝남 10분
    if j.kind == "claude": return now - j.t <= {"ask": 14400}.get(st, 3600)                          # 앱이 꺼져 끝 표시를 못 남긴 대화
    newer = new.get((j.kind, j.title), 0) > j.t0                                                     # 같은 작업을 다시 돌림
    if st in ("part", "bad", "fail", "dead"): return not newer and now - (j.tend or j.t) <= 1800     # 문제 있게 끝남 30분
    if not j.pid and newer: return False                                                             # 닫지 않고 새로 시작한 것
    if st == "quiet": return now - j.t0 <= 1800
    if st == "stall": return now - j.t <= (7200 if j.pid else 1800)
    return True


# ───────────────────────── 기록 폴더 ─────────────────────────
class Store:
    def __init__(self, folder=None):
        self.dir, self.jobs = folder or P.DIR, {}

    def load(self):
        try:
            names = [e.path for e in os.scandir(self.dir) if e.name.endswith(".log") and e.name != "error.log"]
        except OSError:
            names = []
        here = set(names)
        for p in [p for p in self.jobs if p not in here and not p.startswith("mem:")]: del self.jobs[p]       # 새 질문을 받으면 그 대화의 앞 줄은 지워짐
        for p in names:
            j = self.jobs.get(p)
            if j is None:
                j = Job(p); j.read()
                if not j.title: continue                                   # 아직 시작 줄이 안 적힘 → 다음에 다시
                self.jobs[p] = j
            elif not j.over and (j.end is None or j.kind == "claude" or time.time() - j.tend < 10): j.read()       # 끝난 뒤 까닭이 덧붙을 수 있음
            j.watch_claude()
        return self.all()

    def all(self):
        return sorted(self.jobs.values(), key=lambda j: j.t0)

    def fill_past(self, j):
        """같은 이름·같은 개수로 잘 끝난 지난 작업이 걸린 시간."""
        old = [o for o in self.jobs.values() if o.end == "end" and o.title == j.title and o.kind == j.kind and o.total == j.total and o.t0 < j.t0 and o.done_n >= (o.total or 0)]
        j.past = max(old, key=lambda o: o.t0).tend - max(old, key=lambda o: o.t0).tb if old else 0

    def clean(self, now, env):
        """7일 지난 기록 정리 (Claude 줄은 2일)."""
        for p, j in list(self.jobs.items()):
            if now - j.t > (172800 if j.kind == "claude" else 604800) and not (j.pid and not j.end and env.alive(j.pid, j.born)):
                try:
                    os.remove(p); del self.jobs[p]
                except OSError:
                    pass


# ───────────────────────── Roblox Studio 기록 따라 읽기 ─────────────────────────
class Studio:
    RX = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?Z.*?\] PGT\|(.*?)\r?$")
    CHUNK = 8 << 20

    def __init__(self, folder=None):
        self.dir = folder or os.environ.get("PROGRESS_STUDIO_LOGS") or os.path.expandvars(r"%LOCALAPPDATA%\Roblox\logs")
        self.files, self.next, self.more = {}, 0, False

    def poll(self, store, now, save=True):
        """Studio 의 print("PGT|…") 를 그 이름의 작업에 반영. 창이 늦게 떠도 작업이 시작된 때부터 다시 읽는다.
        save=False 면 파일에 안 적고 기억만 함 (status 용)."""
        wait = [j for j in store.jobs.values() if j.kind == "studio" and j.end is None]
        if now >= self.next:
            self.next = now + 2
            since = min([j.t0 for j in wait] + [now - 600]) - 5
            for p in glob.glob(os.path.join(glob.escape(self.dir), "*_Studio_*.log")):
                try:
                    if p not in self.files and os.path.getmtime(p) >= since:
                        self.files[p] = [0 if wait else max(0, os.path.getsize(p) - self.CHUNK // 4), b""]
                except OSError:
                    pass
        got, self.more = [], False
        for p, st in self.files.items():
            try:
                with open(p, "rb") as f:
                    f.seek(st[0]); data = f.read(self.CHUNK)
            except OSError:
                continue
            if not data: continue
            self.more = self.more or len(data) == self.CHUNK
            st[0] += len(data)
            data = st[1] + data
            cut = data.rfind(b"\n") + 1
            st[1] = data[cut:][-65536:]
            if b"PGT|" not in data: continue
            for l in data[:cut].split(b"\n"):
                if b"PGT|" not in l: continue
                m = self.RX.match(l.decode("utf-8", "replace"))
                if not m: continue
                t = calendar.timegm(time.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S")) + float(m.group(2) or 0)
                name, _, rest = m.group(3).partition("|")
                got.append((t, txt(name, 120), P._marker(rest)))
        got.sort(key=lambda x: x[0])                                       # 두 명 시험은 기록 파일이 여러 개 → 때 순서로 합침
        dirty = {}
        for t, name, ev in got:
            if not name or not ev: continue
            j = self._whose(store, name, t, ev, now, save)
            if j is None or (j.sig and t < j.t - 1e-4): continue             # 이미 반영한 줄
            ev["t"] = t
            j.feed(ev)
            d = dirty.setdefault(id(j), (j, {}))[1]; d.update(ev)
        if save:
            for j, ev in dirty.values(): put(j.path, ev)

    def _whose(self, store, name, t, ev, now, save):
        """그 이름으로 가장 최근에 시작한 작업. 이미 끝난 뒤의 줄이면 등록 없이 다시 돌린 것 → 새 줄을 만듦."""
        c = [j for j in store.jobs.values() if j.kind == "studio" and j.title == name and j.t0 - 0.5 <= t]
        if c:
            j = max(c, key=lambda j: j.t0)
            if j.end is None: return j
            if t <= j.tend + 1e-4: return None
        if "e" in ev or t < now - 600: return None
        start = {"e": "start", "v": 2, "title": name, "total": ev.get("total"), "stall": STALL, "kind": "studio", "auto": 1, "t": t}
        path = os.path.join(store.dir, "%s-studio-%s.log" % (time.strftime("%Y%m%d-%H%M%S", time.localtime(t)), os.urandom(3).hex()))
        if save:
            try:
                os.makedirs(store.dir, exist_ok=True)
                with open(path, "xb") as f: f.write(P._line(dict(start)))
            except OSError:
                return None
            j = Job(path); j.read()
        else:
            path = "mem:" + path; j = Job(); j.feed(start)
        store.jobs[path] = j
        return j


def find(title):
    """이름이 같은, 아직 안 끝난 가장 최근 작업 (손으로 세는 작업 먼저)."""
    c = [j for j in Store().load() if j.kind != "claude" and j.title == title and j.end is None]
    return max(c, key=lambda j: (j.kind in ("cli", "studio"), j.t0)) if c else None


# ───────────────────────── 창 ─────────────────────────
DARK = {"bg": "#1b1f27", "line": "#2b313c", "edge": "#3a4250", "text": "#ffffff", "sub": "#c5ccd8", "dim": "#8b95a5", "track": "#313846", "hot": "#242a34",
        "run": "#4aa3ff", "wait": "#9aa4b2", "stall": "#ffb020", "done": "#3ecf6e", "part": "#ffb020", "fail": "#ff5a52", "ask": "#c58bff"}
LIGHT = {"bg": "#ffffff", "line": "#e8ebf0", "edge": "#c9d0da", "text": "#171b22", "sub": "#3d4654", "dim": "#667080", "track": "#e3e7ed", "hot": "#f3f5f8",
         "run": "#1769d2", "wait": "#667080", "stall": "#a86400", "done": "#17803d", "part": "#a86400", "fail": "#cc2b24", "ask": "#8238d6"}
TONE = {"run": "run", "slow": "run", "think": "run", "wait": "wait", "quiet": "stall", "stall": "stall", "done": "done", "part": "part", "bad": "part", "fail": "fail", "dead": "fail",
        "err": "fail", "cut": "wait", "ask": "ask"}
RANK = {"done": 2, "cut": 2, "part": 1, "bad": 1, "fail": 1, "dead": 1, "err": 1}                  # 도는 것 → 문제 있는 것 → 잘 끝난 것
SIZE = {"small": 0.8, "normal": 1.0, "large": 1.3}


class PM:
    """모니터 (화면이 여러 개이고 배율이 달라도 실제 픽셀로 다룸)."""

    @staticmethod
    def aware():
        u = ctypes.windll.user32
        for f in (lambda: u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)), lambda: ctypes.windll.shcore.SetProcessDpiAwareness(2) == 0, lambda: u.SetProcessDPIAware()):
            try:
                if f(): return
            except (AttributeError, OSError):
                pass

    @staticmethod
    def all():
        class MI(ctypes.Structure):
            _fields_ = [("size", wintypes.DWORD), ("mon", wintypes.RECT), ("work", wintypes.RECT), ("flags", wintypes.DWORD), ("dev", wintypes.WCHAR * 32)]
        out, u = [], ctypes.windll.user32
        CB = ctypes.WINFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
        u.GetMonitorInfoW.argtypes = [ctypes.c_void_p, ctypes.c_void_p]

        def cb(h, dc, r, x):
            i = MI(); i.size = ctypes.sizeof(MI)
            if u.GetMonitorInfoW(h, ctypes.byref(i)):
                w = i.work; m = i.mon
                out.append({"dev": i.dev, "first": bool(i.flags & 1), "work": (w.left, w.top, w.right, w.bottom), "side": min(m.right - m.left, m.bottom - m.top)})
            return 1
        u.EnumDisplayMonitors.argtypes = [ctypes.c_void_p, ctypes.c_void_p, CB, wintypes.LPARAM]
        u.EnumDisplayMonitors(None, None, CB(cb), 0)
        return sorted(out, key=lambda m: not m["first"]) or [{"dev": "", "first": True, "work": (0, 0, 1280, 720), "side": 720}]

    @staticmethod
    def near(mons, x, y):
        def far(m):
            l, t, r, b = m["work"]
            return max(l - x, 0, x - r) + max(t - y, 0, y - b)
        return min(mons, key=far)


def _mix(a, b, f):
    a, b = [[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)]
    return bytes(int(round(y + (x - y) * f)) for x, y in zip(a, b))


class Window:
    def __init__(self):
        import tkinter as tk
        self.tk, self.now = tk, time.time()
        PM.aware()
        r = self.root = tk.Tk()
        r.withdraw(); r.title(T("title")); r.overrideredirect(True); r.attributes("-topmost", True)
        r.report_callback_exception = lambda *a: self.oops("창")
        self.cv = tk.Canvas(r, width=10, height=10, highlightthickness=1)
        self.cv.pack()
        self.store, self.studio, self.env = Store(), Studio(), Env()
        self.t_open = self.empty = time.time()
        self.show_empty = os.environ.pop("PROGRESS_SHOW", "") == "1"
        self.shown, self.h, self.off, self.hot, self.drag, self.hits = False, 0, 0, None, None, []
        self.img, self.sig, self.said, self.frames, self.ops, self.done_ops, self.ids, self.sizes = {}, None, {}, False, [], [], [], {}
        self.t_conf = self.t_mon = self.t_code = self.t_clean = 0.0
        self.code, self.conf_m, self.rows, self.gone = self.stamp(), None, [], False
        self.mons = PM.all()
        self.setup()
        self.old_place()
        for e, f in (("<Button-1>", self.press), ("<B1-Motion>", self.move), ("<ButtonRelease-1>", self.release), ("<Button-3>", self.menu), ("<Motion>", self.hover),
                     ("<Leave>", lambda e: self.set_hot(None)), ("<MouseWheel>", self.wheel)): self.cv.bind(e, f)

    # ── 오류는 한 줄씩만 남기고 창은 계속 돎 ──
    def oops(self, where):
        k = repr(sys.exc_info()[1])
        if time.time() - self.said.get(k, 0) > 600:
            self.said[k] = time.time(); log_error(where)

    def stamp(self):
        out = []
        for n in ("progress.py", "progress_window.py", "progress_text.py"):
            try:
                out.append(os.path.getmtime(os.path.join(P.HERE, n)))
            except OSError:
                out.append(0)
        return out

    # ── 모양 ──
    def setup(self):
        from tkinter import font
        self.c = conf()
        try:
            self.conf_m = os.path.getmtime(os.path.join(P.DIR, "config.json"))
        except OSError:
            self.conf_m = None
        th = self.c["theme"]
        if th == "auto":
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
                    th = "light" if winreg.QueryValueEx(k, "AppsUseLightTheme")[0] else "dark"
            except OSError:
                th = "dark"
        self.C = LIGHT if th == "light" else DARK
        self.m = self.monitor()
        l, t, r, b = self.m["work"]
        self.W = int(min(self.m["side"] * 0.41 * SIZE.get(self.c["size"], 1.0), (r - l) * 0.95))        # 화면 비율 기준 (어떤 화면이든 같은 느낌)
        u = self.u = self.W / 100.0
        F = lambda k, w="normal": font.Font(root=self.root, family="맑은 고딕", size=-max(10, int(u * k)), weight=w)
        self.f_title, self.f_big, self.f_small = F(4.2, "bold"), F(5.2, "bold"), F(3.6)
        self.cv.config(bg=self.C["bg"], highlightbackground=self.C["edge"], width=self.W)
        self.root.config(bg=self.C["bg"])
        self.img, self.sig, self.sizes, self.done_ops = {}, None, {}, []
        self.cv.delete("all")

    def dot(self, d, fg, bg, half=None):
        """매끈한 동그라미 그림 (캔버스의 원은 가장자리가 거칠어서). half="l"/"r" 면 반쪽 = 막대의 둥근 끝."""
        k = (d, fg, bg, half)
        if k not in self.img:
            r = d / 2.0
            xs = range(0, (d + 1) // 2) if half == "l" else range(d // 2, d) if half == "r" else range(d)
            px = b"".join(_mix(fg, bg, min(1.0, max(0.0, r + 0.5 - ((x + 0.5 - r) ** 2 + (y + 0.5 - r) ** 2) ** 0.5))) for y in range(d) for x in xs)
            self.img[k] = self.tk.PhotoImage(master=self.root, data=b"P6 %d %d 255\n" % (len(xs), d) + px, format="ppm")
        return self.img[k]

    # 그릴 것을 목록으로 모은 뒤 앞 그림과 달라진 것만 고친다 (글 하나를 새로 만드는 값이 비싸서)
    def text(self, x, y, s, f, c, a="nw"): self.ops.append(("text", (x, y), {"text": s, "anchor": a, "fill": c, "font": f}))

    def box(self, x0, y0, x1, y1, c): self.ops.append(("rectangle", (x0, y0, x1, y1), {"fill": c, "width": 0}))

    def stroke(self, c, w, *xy): self.ops.append(("line", xy, {"fill": c, "width": w, "capstyle": "round"}))

    def pic(self, x, y, i, a="nw"): self.ops.append(("image", (x, y), {"image": i, "anchor": a}))

    def paint(self):
        cv, new, old = self.cv, self.ops, self.done_ops
        if [o[0] for o in new] == [o[0] for o in old]:
            for i, a, b in zip(self.ids, new, old):
                if a[1] != b[1]: cv.coords(i, *a[1])
                if a[2] != b[2]: cv.itemconfigure(i, **{k: v for k, v in a[2].items() if b[2].get(k) != v})
        else:
            cv.delete("all")
            self.ids = [getattr(cv, "create_" + k)(*xy, **o) for k, xy, o in new]
        self.done_ops = new

    def bar(self, x0, y, x1, h, f, fg, bg):
        h = max(3, int(h))
        x0, y, x1 = int(x0), int(y), int(x1)

        def pill(a, b, col, back_l, back_r):
            q = (h + 1) // 2
            self.box(a + q, y, max(a + q, b - q), y + h, col)
            self.pic(a, y, self.dot(h, col, back_l, "l"))
            self.pic(b, y, self.dot(h, col, back_r, "r"), "ne")
        tr = self.C["track"]
        pill(x0, x1, tr, bg, bg)
        if f > 0:
            e = max(x0 + h, int(x0 + (x1 - x0) * min(f, 1)))
            pill(x0, e, fg, bg, bg if e >= x1 else tr)

    def wide(self, s, f):
        k = (s, f.name)
        if k not in self.sizes:
            if len(self.sizes) > 2000: self.sizes.clear()
            self.sizes[k] = f.measure(s)
        return self.sizes[k]

    def cut(self, s, f, w):
        k = (s, f.name, int(w))
        if k not in self.sizes: self.sizes[k] = self._cut(s, f, w)
        return self.sizes[k]

    def _cut(self, s, f, w):
        if f.measure(s) <= w: return s
        lo, hi = 0, len(s)
        while lo < hi:
            m = (lo + hi + 1) // 2
            if f.measure(s[:m] + "…") <= w: lo = m
            else: hi = m - 1
        return s[:lo].rstrip() + "…"

    # ── 자리 ──
    def monitor(self):
        p = self.c.get("pos")
        if isinstance(p, dict):
            for m in self.mons:
                if m["dev"] == p.get("dev"): return m
        return self.mons[0]

    def old_place(self):
        """1.x 에서 옮겨 둔 자리를 이어받음."""
        if self.c.get("pos"): return
        try:
            with open(os.path.join(P.DIR, "window.json"), encoding="utf-8") as f: d = json.load(f)
            self.keep(num(d["right"]), num(d["bottom"]), small=bool(d.get("small")))
            os.remove(os.path.join(P.DIR, "window.json"))
        except (OSError, ValueError, KeyError, TypeError):
            pass

    def keep(self, right, bottom, **kw):
        """창의 오른쪽 끝과, 가까운 쪽(위·아래) 가장자리를 화면 비율로 기억."""
        h = max(self.h + 2, 60)
        m = PM.near(self.mons, right - self.W / 2, bottom - h / 2)
        l, t, r, b = m["work"]
        top = (bottom - h / 2) < (t + b) / 2
        lim = lambda v: round(min(max(v, 0.0), 1.0), 5)
        pos = {"dev": m["dev"], "x": lim((r - right) / (r - l)), "edge": "top" if top else "bottom", "y": lim((bottom - h - t if top else b - bottom) / (b - t))}
        save_conf(pos=pos, **kw)
        self.setup()

    def rect(self):
        l, t, r, b = self.m["work"]
        p, gap = self.c.get("pos") or {}, int(self.u * 2)
        n = lambda k: num(p.get(k)) or 0
        right = r - round(n("x") * (r - l)) if p else r - gap
        right = min(max(right, l + self.W + 2), r)
        if p.get("edge") == "top": top = t + round(n("y") * (b - t))
        else: top = (b - round(n("y") * (b - t)) if p else b - gap) - self.h - 2
        top = min(max(top, t), max(t, b - self.h - 2))
        return right - self.W - 2, top

    def place(self):
        x, y = self.rect()
        self.root.geometry("%dx%d+%d+%d" % (self.W + 2, self.h + 2, x, y))

    def hwnd(self):
        return ctypes.windll.user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()

    def show(self):
        self.root.update_idletasks()
        h, u = self.hwnd(), ctypes.windll.user32
        u.SetWindowLongW(h, -20, u.GetWindowLongW(h, -20) | 0x08000000 | 0x80)     # 떠도 입력 초점을 안 뺏음, 작업 표시줄에 안 나옴
        try:
            ctypes.windll.dwmapi.DwmSetWindowAttribute(h, 33, ctypes.byref(ctypes.c_int(2)), 4)          # 윈도우 11 둥근 모서리
        except (OSError, AttributeError):
            pass
        self.shown = True
        if os.environ.get("PROGRESS_HIDDEN"): return                  # 자동 시험: 화면에 안 띄움
        self.root.deiconify(); self.root.attributes("-topmost", True)

    # ── 그리기 ──
    def draw(self):
        rows, now, C, u, text = self.rows, self.now, self.C, self.u, self.text
        small, W = self.c["small"], self.W
        blink = int(now * 2) % 2 == 0
        moving = False
        for j, st in rows:                                              # 막대가 부드럽게 따라감
            want = min(j.done_n / j.total, 1.0) if j.total else 0.0
            have = j.ease if j.ease is not None else want if j.end else 0.0
            have = want if abs(want - have) < 0.004 else have + (want - have) * 0.35
            j.ease = have; moving = moving or have != want
        where = len({j.at for j, _ in rows if j.at}) > 1
        view = [(id(j), st, j.label(st), j.title, j.count(), j.percent(), detail(j, st, now, where), j.ease, j.flash > now) for j, st in rows]
        sig = (view, blink and any(st in ("run", "slow", "think") for _, st in rows), self.hot, self.off, small)
        if sig == self.sig: return moving
        self.sig = sig
        self.ops, self.hits = [], []
        pad, y = u * 4, u * 2.6
        x1 = W - pad
        live = sum(st in ("run", "slow", "think") for _, st in rows)
        text(pad, y, T("title") + ("  ·  " + T("n_run", live) if live else ""), self.f_small, C["dim"])
        for i, act in enumerate(("close", "small", "menu")):
            c, k, w = C["text"] if self.hot == act else C["dim"], u * 1.5, max(1, round(u * 0.42))
            x, m = x1 - k - u * 8.5 * i, y + u * 2.6
            if act == "close": self.stroke(c, w, x - k, m - k, x + k, m + k); self.stroke(c, w, x - k, m + k, x + k, m - k)
            elif act == "menu":
                for d in (-1, 0, 1): self.pic(x + d * k * 1.15, m, self.dot(max(3, int(u * 0.9)), c, C["bg"]), "center")
            elif small: self.stroke(c, w, x - k, m - k, x + k, m - k, x + k, m + k, x - k, m + k, x - k, m - k)
            else: self.stroke(c, w, x - k, m, x + k, m)
            self.hits.append((x - u * 4, 0, x + u * 4, u * 9, act, None))
        y += u * 7
        top = y
        l, t, r, b = self.m["work"]
        limit = (b - t) * 0.6
        self.off = max(0, min(self.off, len(rows) - 1))
        drawn = 0
        if not rows: text(pad, y, T("empty"), self.f_small, C["sub"]); y += u * 7
        for (j, st), v in list(zip(rows, view))[self.off:]:
            if drawn and y - top > limit: break
            y0, c = y, C[TONE[st]]
            if drawn: self.box(pad, y, x1, y + 1, C["line"]); y += u * 2.2
            first = len(self.ops)
            drawn += 1
            hot = self.hot == id(j)
            back = C["hot"] if hot or v[8] else C["bg"]
            lab = v[5] if small and v[5] and st in ("run", "slow") else v[2]
            lw = self.wide(lab, self.f_title)
            text(x1, y, lab, self.f_title, c, "ne")
            d = max(5, int(u * 2.3))
            dim = st in ("run", "slow", "think") and not blink              # 작업 중이면 점이 깜빡임
            self.pic(x1 - lw - u * 4, y + u * 1.9, self.dot(d, C["track"] if dim else c, back))
            text(pad, y, self.cut(j.title, self.f_title, x1 - pad - lw - u * 6), self.f_title, C["text"])
            y += u * 7
            if small:
                if j.total and st not in ("done", "cut"): self.bar(pad, y - u * 0.3, x1, u * 1.4, v[7], c, back); y += u * 2.4
            elif st in ("done", "cut"):                                      # 잘 끝난 것은 한 줄로 줄여 자리를 아낌
                text(pad, y - u, self.cut(v[4] + "  ·  " + v[6][1], self.f_small, x1 - pad - u * 5), self.f_small, C["dim"]); y += u * 5.4
            else:
                if j.kind != "claude":
                    text(pad, y, v[4], self.f_big, C["text"])
                    if v[5]: text(x1, y, v[5], self.f_big, c, "ne")
                    y += u * 8.5
                if j.total: self.bar(pad, y, x1, u * 2.8, v[7], c, back); y += u * 4.6
                for i, s in enumerate(v[6]):
                    if s: text(pad, y, self.cut(s, self.f_small, x1 - pad - (u * 5 if i else 0)), self.f_small, C["dim"] if i and st not in ("stall", "quiet") else c if i else C["sub"]); y += u * 5.4
            y += u * 1.6
            if hot or v[8]:                                                  # 가리킨 줄·방금 끝난 줄은 바탕을 밝게
                self.ops.insert(first, ("rectangle", (0, y0 + 1, W + 2, y), {"fill": back, "width": 0}))
            if hot:
                on = self.hot_x == id(j)
                text(x1, y - u * 1.2, "✕", self.f_title, C["text"] if on else C["dim"], "se")
                self.hits.append((x1 - u * 6, y - u * 8, x1 + u * 3, y, "hide", j))
            self.hits.append((0, y0, W + 2, y, "row", j))
        rest = len(rows) - drawn
        if rest > 0: text(pad, y, T("more", rest), self.f_small, C["dim"]); y += u * 6
        h = int(y + u)
        self.paint()
        if h != self.h:
            self.h = h; self.cv.config(height=h)
            if not self.drag: self.place()
        return moving

    hot_x = None

    # ── 한 박자 ──
    def tick(self):
        try:
            self.now = now = time.time()
            if self.gone: return
            self.chores(now)
            if self.gone: return
            self.store.load()
            self.studio.poll(self.store, now)
            jobs, rows = self.store.all(), []
            new = newest(jobs)
            for j in jobs:
                try:
                    if j.over or (j.kind == "claude" and not self.c["claude"]): continue
                    if j.past is None: self.store.fill_past(j)
                    st = j.state(now, self.env)
                    self.news(j, st, now)
                    if visible(j, st, now, new): rows.append((j, st))
                    elif j.kind != "claude" and st not in OPEN and now - (j.tend or j.t) > 1800: j.over = True
                except Exception:                              # 작업 하나가 이상해도 나머지는 보임
                    self.oops("작업 " + str(j.path))
            rows.sort(key=lambda r: (RANK.get(r[1], 0), -r[0].t0))
            self.rows = rows
            if rows or (self.show_empty and now - self.t_open < 8):
                self.empty = now
                if self.draw() and not self.frames: self.frames = True; self.root.after(40, self.frame)
                if not self.shown: self.show()
            elif self.shown or now - self.empty > 5:
                return self.quit()
        except Exception:
            self.oops("한 박자")
        finally:
            if not self.gone: self.root.after(20 if self.studio.more else 250, self.tick)

    def frame(self):
        """막대가 움직이는 동안만 더 자주 그림."""
        self.frames = False
        if not self.gone and self.draw(): self.frames = True; self.root.after(40, self.frame)

    def news(self, j, st, now):
        """방금 끝난 것은 잠깐 밝게, 켜 두었으면 소리도."""
        old, j.was = j.was, st
        if old is None or old == st: return
        ended, asks = old in OPEN and st not in OPEN, st == "ask"
        if not ended and not asks: return
        if j.hid == "open" and st in ("done", "cut"): return
        if ended: j.flash = now + 4
        bad = st in ("fail", "dead", "part", "bad", "err")
        if self.c["sound"] == "all" or (self.c["sound"] == "fail" and bad):
            try:
                import winsound
                winsound.MessageBeep(winsound.MB_ICONHAND if bad else winsound.MB_ICONASTERISK)
            except (ImportError, RuntimeError):
                pass

    def chores(self, now):
        """가끔 하는 일: 닫으라는 신호, 바뀐 설정, 모니터 바뀜, 새 버전."""
        q = os.path.join(P.DIR, "window.quit")
        if os.path.exists(q):
            try:
                os.remove(q)
            except OSError:
                pass
            return self.quit(again=False)
        if now - self.t_conf > 1:
            self.t_conf = now
            try:
                m = os.path.getmtime(os.path.join(P.DIR, "config.json"))
            except OSError:
                m = None
            if m != self.conf_m: self.setup(); self.place()
        if now - self.t_clean > 3600: self.t_clean = now; self.store.load(); self.store.clean(now, self.env)
        if now - self.t_mon > 3 and not self.drag:
            self.t_mon = now
            mons = PM.all()
            if mons != self.mons: self.mons = mons; self.setup(); self.place()
            if self.shown:
                u, h = ctypes.windll.user32, self.hwnd()
                if not u.GetWindowLongW(h, -20) & 8: u.SetWindowPos(h, -1, 0, 0, 0, 0, 0x13)          # 다른 프로그램이 '항상 위'를 풀었으면 되돌림
        if now - self.t_code > 5:
            self.t_code = now
            s = self.stamp()
            if s != self.code and all(s) and now - max(s) > 2:
                self.code = s
                try:
                    for n in ("progress.py", "progress_window.py", "progress_text.py"):
                        with open(os.path.join(P.HERE, n), encoding="utf-8") as f: compile(f.read(), n, "exec")
                except (OSError, SyntaxError, ValueError):
                    return
                self.quit(renew=True)                         # 새 버전이 깔림 → 새 창에 넘기고 끝냄

    def quit(self, again=True, renew=False):
        if self.gone: return
        self.gone = True
        try:
            if not again and not renew:
                with open(os.path.join(P.DIR, "window.closed"), "w"): pass
            self.root.destroy()
        except Exception:
            pass
        unlock()
        if renew: return P.open_window()
        if again:                                             # 닫는 사이에 새로 시작한 작업이 있으면 다시 띄움
            known = set(self.store.jobs)
            if any(j.path not in known and not j.end for j in Store().load()): P.open_window()

    # ── 손으로 다루기 ──
    def at(self, e):
        for x0, y0, x1, y1, act, j in self.hits:
            if x0 <= e.x <= x1 and y0 <= e.y <= y1: return act, j
        return None, None

    def set_hot(self, h, x=None):
        if (h, x) != (self.hot, self.hot_x):
            self.hot, self.hot_x = h, x; self.sig = None
            self.draw()

    def hover(self, e):
        act, j = self.at(e)
        self.set_hot(id(j) if j else act, id(j) if act == "hide" else None)

    def wheel(self, e):
        n = max(0, min(len(self.rows) - 1, self.off + (1 if e.delta < 0 else -1)))
        if n != self.off: self.off = n; self.draw()

    def press(self, e):
        self.drag = (e.x_root, e.y_root, self.root.winfo_x(), self.root.winfo_y(), self.at(e))

    def move(self, e):
        if self.drag:
            a = self.drag
            if abs(e.x_root - a[0]) + abs(e.y_root - a[1]) >= 4 or a[4][0] == "moved":
                self.drag = a[:4] + (("moved", None),)
                self.root.geometry("+%d+%d" % (a[2] + e.x_root - a[0], a[3] + e.y_root - a[1]))

    def release(self, e):
        a, self.drag = self.drag, None
        if not a: return
        act, j = a[4]
        if act == "moved":
            self.keep(self.root.winfo_x() + self.W + 2, self.root.winfo_y() + self.h + 2); self.draw(); self.place()
        elif act == "close": self.quit(again=False)
        elif act == "small": self.set(small=not self.c["small"])
        elif act == "hide": self.hide([j])
        elif act == "menu": self.menu(e)

    def set(self, **kw):
        save_conf(**kw); self.setup(); self.draw(); self.place()

    def hide(self, jobs):
        for j in jobs:
            j.hid = "closed" if j.end or j.tend else "open"
            put(j.path, {"e": "hide", "st": j.hid})
        self.rows = [r for r in self.rows if r[0] not in jobs]
        self.hot = None
        self.draw()

    def menu(self, e):
        tk, (act, j) = self.tk, self.at(e)
        m = tk.Menu(self.root, tearoff=0)
        if j:
            m.add_command(label=T("m_hide"), command=lambda: self.hide([j]))
            if j.note: m.add_command(label=T("m_copy"), command=lambda: (self.root.clipboard_clear(), self.root.clipboard_append(j.note), self.root.update()))
        ended = [x for x, st in self.rows if st not in OPEN]
        if ended: m.add_command(label=T("m_clear"), command=lambda: self.hide(ended))
        if m.index("end") is not None: m.add_separator()
        keep = m.vars = []                                     # 메뉴가 떠 있는 동안 변수가 사라지지 않게

        def check(key, text):
            v = tk.BooleanVar(self.root, self.c[key]); keep.append(v)
            m.add_checkbutton(label=T(text), variable=v, command=lambda: self.set(**{key: v.get()}))

        def pick(key, text, opts):
            s = tk.Menu(m, tearoff=0); v = tk.StringVar(self.root, self.c[key]); keep.append(v)
            for o in opts: s.add_radiobutton(label=T("%s_%s" % (text, o)), variable=v, value=o, command=lambda: self.set(**{key: v.get()}))
            m.add_cascade(label=T(text), menu=s); keep.append(s)
        check("small", "m_small")
        pick("size", "m_size", ("small", "normal", "large")); pick("theme", "m_theme", ("dark", "light", "auto")); pick("sound", "m_sound", ("off", "fail", "all"))
        check("claude", "m_claude"); check("hide", "m_private")
        pick("lang", "m_lang", ("auto", "ko", "en"))
        m.add_separator()
        m.add_command(label=T("m_home"), command=lambda: self.set(pos=None))
        m.add_command(label=T("m_folder"), command=lambda: os.startfile(P.DIR))
        m.add_separator()
        m.add_command(label=T("m_off"), command=lambda: (save_conf(on=False), self.quit(again=False)))
        m.add_command(label=T("m_close"), command=lambda: self.quit(again=False))
        ctypes.windll.user32.SetForegroundWindow(self.hwnd())            # 안 하면 바깥을 눌러도 메뉴가 안 닫힘
        try:
            m.tk_popup(e.x_root, e.y_root)
        finally:
            m.grab_release()


_lock = None


def lock(wait=6.0):
    """창은 하나만. 먼저 뜬 창이 닫히는 중일 수 있어 조금 기다려 봄.
    기다리는 사이에 사용자가 창을 닫았으면(window.closed) 뒤이어 뜨지 않는다."""
    global _lock
    import msvcrt
    os.makedirs(P.DIR, exist_ok=True)
    f, t0, closed = open(os.path.join(P.DIR, "window.lock"), "a+"), time.time(), os.path.join(P.DIR, "window.closed")
    while True:
        try:
            f.seek(0); msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            _lock = f
        except OSError:
            if time.time() > t0 + wait:
                f.close(); return False
            time.sleep(0.2); continue
        if os.path.exists(closed) and os.path.getmtime(closed) > t0 - 0.2: unlock(); return False
        return True


def unlock():
    global _lock
    if _lock:
        try:
            _lock.close()                                      # 닫으면 잠금도 풀림
        except OSError:
            pass
        _lock = None


def window():
    if not WIN: return
    try:
        if not lock(): return
        try:
            os.remove(os.path.join(P.DIR, "window.quit"))
        except OSError:
            pass
        try:
            w = Window()
        except Exception:                                      # 이 파이썬에 tkinter 가 없거나 망가짐 → 다른 파이썬으로
            log_error("창 만들기 " + sys.executable); unlock()
            os.environ["PROGRESS_SKIP"] = "|".join(filter(None, (os.environ.get("PROGRESS_SKIP"), os.environ.get("PROGRESS_EXE") or sys.executable)))
            P.open_window(); return
        with open(os.path.join(P.DIR, "window.info"), "w", encoding="utf-8") as f: json.dump({"pid": os.getpid(), "version": P.VERSION}, f)
        w.tick()
        if not w.gone: w.root.mainloop()
    except Exception:
        log_error("창")
    finally:
        unlock()


def close_window(wait=5.0):
    """떠 있는 창에 닫으라고 알리고 닫힐 때까지 기다림."""
    q, end = os.path.join(P.DIR, "window.quit"), time.time() + wait
    while time.time() < end:
        if not P.window_alive():
            time.sleep(0.4)                                    # 뜨는 중이던 창이 뒤이어 자리를 잡았을 수 있어 한 번 더 봄
            if not P.window_alive(): return True
        try:
            if not os.path.exists(q):
                with open(q, "w") as f: f.write("1")
        except OSError:
            pass
        time.sleep(0.15)
    try:
        os.remove(q)
    except OSError:
        pass
    return False


# ───────────────────────── 명령줄 쪽 ─────────────────────────
def status():
    """작업마다 한 줄. 창이 꺼져 있어도 Studio 기록까지 직접 읽는다."""
    s, env, st, now = Store(), Env(), Studio(), time.time()
    s.load(); st.poll(s, now, save=False)
    while st.more: st.poll(s, now, save=False)
    jobs = s.all()
    env.every = 0.3
    if [j for j in jobs if j.state(now, env) == "stall" and (j.root or j.pid)]: time.sleep(0.5)       # CPU 는 두 번 재야 앎
    now = time.time()
    rows, new = [(j, j.state(now, env)) for j in jobs], newest(jobs)
    live = [r for r in rows if r[1] in OPEN and visible(r[0], r[1], now, new)]
    for j, k in [r for r in rows if r not in live][-max(0, 10 - len(live)):] + live:
        print(" | ".join(x for x in (j.title, j.label(k), " ".join(filter(None, (j.count(), j.percent()))), " / ".join(filter(None, detail(j, k, now)))) if x))


def history(title=None, n=15):
    jobs, env, now = Store().load(), Env(), time.time()
    rows = [(j, j.state(now, env)) for j in jobs if j.kind != "claude" and (not title or title in j.title)]
    rows = [r for r in rows if r[1] not in OPEN][-max(1, n):]
    if not rows: print(T("no_history"))
    for j, st in rows:
        print("%s | %s | %s | %s | %s" % (time.strftime("%m-%d %H:%M", time.localtime(j.t0)), j.title, j.label(st), j.count(), T("d_took", ago((j.tend or j.t) - j.tb))) + (" | " + j.note if j.note else ""))


def demo():
    """창이 어떻게 보이는지 20초쯤 보여 줌."""
    import random
    ko = T("lang") == "ko"
    names = ("사진 크기 줄이기", "글 옮기기", "영상 합치기") if ko else ("Resize photos", "Translate pages", "Join videos")
    a, b, c = P.Progress(names[0], 24), P.Progress(names[1], 1250), P.Progress(names[2])
    for i in range(1, 25):
        a.step(now="IMG_%04d.jpg" % (2040 + i)); b.step(random.randint(20, 40), now=("%d쪽" if ko else "page %d") % (i * 4))
        if i <= 9: c.step(now="clip_%d.mp4" % i)
        if i == 9: c.fail("clip_10.mp4 을 열 수 없음" if ko else "could not open clip_10.mp4")
        time.sleep(0.8)
    a.done(); b.done()


def doctor():
    """잘 안 될 때 하나씩 점검해서 고칠 방법까지 알려 줌."""
    import subprocess
    bad = 0

    def say(kind, key, *a):
        nonlocal bad
        bad += kind == "bad"
        print("[%s] %s" % (T(kind), T(key, *a)))
    say("ok", "x_ver", P.VERSION)
    for n in ("progress.py", "progress_window.py", "progress_text.py"):
        if not os.path.exists(os.path.join(P.HERE, n)): say("bad", "x_miss", n)
    if not WIN: say("bad", "x_win"); return 1
    py = None
    for e in P._pythons():
        try:
            if subprocess.run([e, "-c", "import tkinter; tkinter.Tcl()"], timeout=30, creationflags=0x08000000, stdin=subprocess.DEVNULL, capture_output=True).returncode == 0: py = e; break
        except (OSError, subprocess.TimeoutExpired):
            pass
    say(*(("ok", "x_py", py) if py else ("bad", "x_nopy")))
    try:
        os.makedirs(P.DIR, exist_ok=True)
        t = os.path.join(P.DIR, "test.%d" % os.getpid())
        with open(t, "w") as f: f.write("1")
        os.remove(t); say("ok", "x_dir", P.DIR)
    except OSError:
        say("bad", "x_nodir", P.DIR)
    if not conf()["on"]: say("warn", "x_off")
    elif os.environ.get("PROGRESS_WINDOW") == "0": say("warn", "x_env")
    elif P.window_alive():
        try:
            with open(os.path.join(P.DIR, "window.info"), encoding="utf-8") as f: i = json.load(f)
        except (OSError, ValueError):
            i = {}
        if i.get("pid") and P._born(i["pid"]): say("ok" if i.get("version") == P.VERSION else "warn", "x_win_on" if i.get("version") == P.VERSION else "x_win_old", *([i["version"]] if i.get("version") == P.VERSION else []))
        else: say("warn", "x_win_old")
    elif py:
        P.open_window(force=True); ok = False
        for _ in range(40):
            time.sleep(0.25)
            if P.window_alive(): ok = True; break
        say("ok" if ok else "bad", "x_win_ok" if ok else "x_win_bad")
    hooks = []
    base = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude")
    for d in {os.path.normcase(os.path.abspath(p)): p for p in (base, os.path.join(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd(), ".claude"))}.values():
        for n in ("settings.json", "settings.local.json"):
            try:
                with open(os.path.join(d, n), encoding="utf-8-sig") as f: s = f.read()
                if re.search(r"progress\.py", json.dumps(json.loads(s).get("hooks"))): hooks.append(os.path.join(d, n))
            except (OSError, ValueError, AttributeError):
                pass
    if not hooks: say("warn", "x_nohook")
    elif len(hooks) > 1: say("warn", "x_hook2", " , ".join(hooks))
    else: say("ok", "x_hook", hooks[0])
    c = [j.t for j in Store().load() if j.kind == "claude"]
    if c: say("ok", "x_hook_t", ago(time.time() - max(c)))
    n, last = 0, ""
    try:
        with open(os.path.join(P.DIR, "error.log"), encoding="utf-8", errors="replace") as f:
            for part in f.read().split("== ")[1:]:
                try:
                    if time.time() - time.mktime(time.strptime(part[:19], "%Y-%m-%d %H:%M:%S")) < 86400: n += 1; last = part.strip().splitlines()[-1]
                except ValueError:
                    pass
    except OSError:
        pass
    say(*(("warn", "x_err", n, last) if n else ("ok", "x_noerr")))
    return 1 if bad else 0

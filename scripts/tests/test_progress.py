# 진행 막대 시험.  python scripts/tests/test_progress.py [묶음 이름…]   (묶음을 나눠 동시에 돌림, 1분 안)
# 진짜 기록 폴더·Studio·창은 건드리지 않는다: 임시 폴더(PROGRESS_DIR)에서만 돎.
import sys, os, json, time, tempfile, unittest, subprocess, shutil, threading
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.environ.get("PROGRESS_SRC") or os.path.dirname(HERE)
DATA = os.path.join(HERE, "progress_data"); PY = sys.executable
POOL = os.environ.get("PROGRESS_POOL")                       # 여러 프로세스 시험의 자식은 부모의 폴더를 씀
TMP = os.environ["PROGRESS_DIR"] = POOL or tempfile.mkdtemp(prefix="progress_test_")
os.environ["PROGRESS_WINDOW"] = "0"
os.environ["PROGRESS_STUDIO_LOGS"] = os.path.join(TMP, "studio")
for k in ("CLAUDE_PROJECT_DIR", "PROGRESS_SKIP", "PROGRESS_SHOW"): os.environ.pop(k, None)
sys.path.insert(0, SRC); sys.dont_write_bytecode = True; os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
import progress as P, progress_window as W

NOW = 1798100000.0


def read(p):
    with open(p, encoding="utf-8") as f: return f.read()


def append(p, s):
    with open(p, "a", encoding="utf-8") as f: f.write(s)


class Fake:
    """가짜 바깥 상태."""
    def __init__(s, alive=True, busy=False, studio=True): s.a, s.b, s.s = alive, busy, studio
    def alive(s, pid, born): return s.a
    def busy(s, root, now): return s.b
    def studio(s, now): return s.s


class Base(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(TMP, ignore_errors=True); os.makedirs(os.path.join(TMP, "studio")); P.save_conf(lang="ko"); P._lang[0] = 0
        P._why[:] = [0.0, ""]

    def job(self, *evs, **st):
        j = W.Job(); j.feed(dict({"e": "start", "title": "가", "kind": "cli", "t": NOW - 5}, **st))
        for e in evs: j.feed(e)
        return j

    def logs(self): return [j for j in W.Store().load()]

    def one(self, title): return [j for j in self.logs() if j.title == title][-1]

    def cli(self, *a, inp=None, env=None):
        return subprocess.run([PY, os.path.join(SRC, "progress.py"), *a], input=inp, capture_output=True, timeout=60, env=dict(os.environ, **(env or {})))

    def py(self, code):
        return subprocess.run([PY, "-c", "import sys;sys.path.insert(0,%r)\nfrom progress import *\n" % SRC + code], capture_output=True, timeout=60)


class Write(Base):
    """쓰는 쪽"""
    def test_basic(self):
        with P.Progress("굽기", 3) as p:
            for i in range(3): p.now("벽 %d" % i); p.step()
        j = self.one("굽기"); self.assertEqual((j.end, j.done_n, j.total, j.state(time.time(), Fake())), ("end", 3, 3, "done"))

    def test_odd_numbers(self):
        class I:
            def __index__(s): return 5
        for v, want in ((I(), 5), ("40", 40), ("1,200", 1200), (float("nan"), None), (float("inf"), None), (-3, None), ("많이", None), (None, None), (True, 1), (2.5, 2.5), (0, 0)):
            p = P.Progress("숫자", v); p.step("파일.png"); p.step(None); p.step(I()); p.set(done=I()); p.done()
            j = self.one("숫자"); self.assertEqual((j.total, j.done_n), (want, 5), repr(v))
            for st in (j.state(time.time(), Fake()),): j.percent(), j.count(), j.left(time.time()), W.detail(j, st, time.time())
            shutil.rmtree(TMP); os.makedirs(TMP)

    def test_odd_text(self):
        class Bad:
            def __str__(s): raise RuntimeError
        p = P.Progress(7, 2)
        for t in (5, None, Bad(), "줄\n바꿈\t탭", "\x1b[31m빨강\x1b[0m", "반쪽 \ud800 글자", "x" * 5000, b"\xff"): p.now(t); p.step(now=t)
        p.fail(Bad()); j = self.one("7"); self.assertEqual((j.end, j.done_n), ("fail", 8))
        self.assertEqual(P.txt("줄\n바꿈\x1b[31m 빨강\x1b[0m"), "줄 바꿈 빨강")

    def test_exception(self):
        with self.assertRaises(ValueError):
            with P.Progress("오류", 3): raise ValueError("파일이 없음")
        j = self.one("오류"); self.assertEqual((j.end, j.note), ("fail", "ValueError: 파일이 없음"))

    def test_track_reason(self):
        self.py("for i in track([1,2,3],'라'):\n  if i==2: raise ValueError('파일이 없음')")
        j = self.one("라"); self.assertEqual((j.end, j.note, j.done_n), ("fail", "ValueError: 파일이 없음", 1))

    def test_track_break_and_label(self):
        for i in P.track(iter([1, 2, 3]), "마", label=lambda x: 1 / 0):
            if i == 2: break
        j = self.one("마"); self.assertEqual((j.end, j.note, j.total, j.done_n), ("end", "중간에 그만둠", None, 1))
        with self.assertRaises(KeyError): list(P.track((dict()["x"] for _ in [1]), "바"))
        self.assertEqual(self.one("바").end, "fail")

    def test_forgotten_done(self):
        self.py("p=Progress('깜빡',2)\np.step(2)")
        self.assertEqual(self.one("깜빡").state(time.time(), Fake()), "done")
        self.py("def f():\n  p=Progress('버림',5); p.step()\nf()\nimport time; time.sleep(.1)")
        self.assertEqual(self.one("버림").state(time.time(), Fake()), "part")
        self.py("p=Progress('터짐',5)\nraise OSError('디스크 꽉 참')")
        self.assertEqual((self.one("터짐").end, self.one("터짐").note), ("fail", "OSError: 디스크 꽉 참"))
        self.py("p=Progress('그냥 나감',5)\nsys.exit(3)")
        self.assertEqual(self.one("그냥 나감").state(time.time(), Fake()), "part")

    def test_killed(self):
        self.py("import os\np=Progress('죽음',5)\np.step()\nos._exit(9)")
        self.assertEqual(self.one("죽음").state(time.time(), W.Env()), "dead")

    def test_flood(self):
        t = time.time()
        with P.Progress("백만", 200000) as p:
            for i in range(200000): p.step(now=i)
            took = time.time() - t
        j = self.one("백만"); self.assertEqual((j.done_n, j.end), (200000, "end")); self.assertLess(took, 6)
        self.assertLess(os.path.getsize(j.path), 60000)

    def test_flood_then_quiet(self):
        p = P.Progress("몰아서", 1000)
        for i in range(500): p.step(now="%d번" % i)
        time.sleep(0.7); j = self.one("몰아서"); self.assertEqual((j.done_n, j.cur), (500, "499번")); p.set(done=7); p.step(); p.done(); self.assertEqual(self.one("몰아서").done_n, 8)

    def test_threads(self):
        with P.Progress("스레드", 4000) as p:
            T = [threading.Thread(target=lambda: [p.step(ok=k % 100 != 0) for k in range(500)]) for _ in range(8)]
            [x.start() for x in T]; [x.join() for x in T]
        j = self.one("스레드"); self.assertEqual((j.done_n, j.bad), (4000, 40))

    def test_processes(self):
        r = subprocess.run([PY, os.path.join(HERE, "test_progress.py"), "--pool"], capture_output=True, timeout=60, env=dict(os.environ, PROGRESS_POOL=TMP))
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace")); self.assertEqual(self.one("여러 프로세스").done_n, 1200)

    def test_many_writers(self):
        self.cli("start", "같이", "--total", "160"); path = self.one("같이").path
        ps = [subprocess.Popen([PY, "-c", "import sys;sys.path.insert(0,%r)\nimport progress\nfor i in range(20): assert progress.put(%r,{'n':1,'now':'가'*150})" % (SRC, path)]) for _ in range(8)]
        self.assertEqual([p.wait() for p in ps], [0] * 8); self.assertEqual(self.one("같이").done_n, 160)

    def test_no_folder(self):
        f = os.path.join(TMP, "막힌곳"); open(f, "w").close()              # 폴더를 만들 수 없는 자리
        r = subprocess.run([PY, "-c", "import sys;sys.path.insert(0,%r)\nfrom progress import *\nn=0\nfor i in track([1,2,3],'가'): n+=i\nprint(n)" % SRC], capture_output=True, env=dict(os.environ, PROGRESS_DIR=os.path.join(f, "x")))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, b"6"), r.stderr)


class Read(Base):
    """읽는 쪽: 상태·숫자·시간"""
    def test_garbage(self):
        j = self.job({"n": "Skill.png", "t": NOW}, {"n": 1, "total": "40", "t": NOW}, {"total": float("nan"), "t": NOW}, {"now": 5, "t": NOW}, {"t": "x"}, {"done": [], "bad": "?"}, {"e": 3}, title=7)
        self.assertEqual((j.title, j.total, j.done_n), ("7", 40, 2)); W.detail(j, j.state(NOW, Fake()), NOW); j.percent()
        p = os.path.join(TMP, "a.log")
        with open(p, "wb") as f: f.write(b'{"e":"start","title":"\xea\xb0\x80","t":1}\nnot json\n[1]\n5\nnull\n\xff\xfe\n{"n":2}\n{"n":1')
        j = W.Job(p); j.read(); self.assertEqual((j.title, j.done_n), ("가", 2))
        with open(p, "ab") as f: f.write(b',"t":3}\n')
        j.read(); self.assertEqual(j.done_n, 3)

    def test_old_records(self):
        """창을 꺼뜨리던 진짜 기록 둘"""
        for f in ("20261223-061319-23500-a7f9.log", "20261223-061448-20896-fde1.log"):
            j = W.Job(os.path.join(DATA, f)); j.read(); self.assertEqual((j.title, j.total, j.done_n, j.state(NOW, Fake())), ("아이콘 만들기", 39, 39, "done"))

    def test_states(self):
        s = lambda j, d, **k: j.state(NOW + d, Fake(**k)); step = {"n": 1, "t": NOW}
        j = self.job(step, total=9, kind="pid", pid=1); self.assertEqual([s(j, 5), s(j, 200)], ["run", "stall"])
        j = self.job(step, total=9, kind="pid", pid=1); self.assertEqual([s(j, 70, busy=True), s(j, 80)], ["slow", "slow"]); self.assertEqual(s(j, 170), "stall")
        self.assertEqual(s(self.job(step, total=9, kind="pid", pid=1), 5, alive=False), "dead"); self.assertEqual(s(self.job(step, total=1, kind="pid", pid=1), 5, alive=False), "done")
        self.assertEqual(s(self.job({"n": 1, "t": NOW + 100}, {"n": 1, "t": NOW + 200}, total=9), 480), "run")                # 하나가 원래 100초 걸리는 일
        q = self.job(kind="studio", total=9); self.assertEqual([s(q, 60), s(q, 400)], ["wait", "quiet"])
        q = self.job({"done": 3, "t": NOW}, kind="studio", total=9); self.assertEqual([s(q, 30), s(q, 90), s(q, 90, studio=False)], ["run", "stall", "dead"])
        e = lambda **k: self.job({"n": 3, "bad": k.pop("bad", 0), "t": NOW}, dict({"e": "end", "t": NOW}, **k), total=k.get("tt", 3))
        self.assertEqual([s(e(), 1), s(e(bad=1), 1), s(e(e="fail"), 1)], ["done", "bad", "fail"])

    def test_visible(self):
        v = lambda j, st, d, new=None: W.visible(j, st, NOW + d, new or {})
        j = self.job(kind="studio", total=9, t=NOW); self.assertEqual([v(j, "quiet", 600), v(j, "quiet", 2000)], [True, False])
        j = self.job({"done": 1, "t": NOW}, kind="studio", total=9, t=NOW); self.assertEqual([v(j, "stall", 600), v(j, "stall", 2000), v(j, "stall", 600, {("studio", "가"): NOW + 9})], [True, False, False])
        j = self.job({"e": "end", "t": NOW}); self.assertEqual([v(j, "done", 500), v(j, "done", 700)], [True, False])
        j = self.job({"e": "fail", "t": NOW}); self.assertEqual([v(j, "fail", 1700), v(j, "fail", 1900)], [True, False])
        j = self.job({"e": "hide", "t": NOW}); self.assertEqual([v(j, "run", 1), v(j, "done", 1), v(j, "fail", 1)], [False, False, True])
        j = self.job({"e": "fail", "t": NOW}, {"e": "hide", "t": NOW}); self.assertFalse(v(j, "fail", 1))

    def test_numbers(self):
        j = self.job({"done": 999, "t": NOW}, total=1000); self.assertEqual((j.percent(), j.count()), ("99.90%", "총 1,000개 중 999개 완료"))
        self.assertEqual(self.job({"done": 299999, "t": NOW}, total=300000).percent(), "99.99%")
        self.assertEqual(self.job({"done": 12, "t": NOW}, total=10).count(), "12개 완료 (처음 센 10개보다 많음)")
        self.assertEqual((self.job(total=0).percent(), self.job(total=0).count()), (None, "할 것이 없음"))
        self.assertEqual(self.job({"done": 45, "total": 100, "unit": "%", "t": NOW}).count(), "45% 완료")
        self.assertEqual([W.ago(x) for x in (-5, 59, 61, 700, 3700, 90000)], ["0초", "59초", "1분 1초", "11분", "1시간 1분", "1일 1시간"])

    def test_left(self):
        j = self.job(*[{"n": 1, "t": NOW + i * 10} for i in range(1, 11)], total=20, t=NOW); self.assertAlmostEqual(j.left(NOW + 100), 100, delta=1); self.assertAlmostEqual(j.left(NOW + 105), 95, delta=1)
        j = self.job(*([{"n": 1, "t": NOW + 1}] * 10 + [{"n": 1, "t": NOW + 1 + i * 10} for i in range(1, 11)]), total=30, t=NOW)
        self.assertGreater(j.left(NOW + 101), 75)                       # 앞 10개는 이미 돼 있던 것 → 뒤쪽 속도로 셈
        self.assertIsNone(j.left(NOW + 900)); self.assertIsNone(self.job({"n": 1, "t": NOW}, total=9).left(NOW))

    def test_past(self):
        s = W.Store()
        for k, (a, b) in enumerate(((0, 60), (100, 190), (300, None))):
            with open(os.path.join(TMP, "%d.log" % k), "wb") as f:
                f.write(P._line({"e": "start", "title": "굽기", "kind": "pid", "total": 2, "t": NOW + a}) + P._line({"n": 2 if b else 0, "t": NOW + (b or a)}))
                if b: f.write(P._line({"e": "end", "t": NOW + b}))
        j = s.load()[-1]; s.fill_past(j); self.assertEqual(j.past, 90)

    def test_clean(self):
        s, e = W.Store(), Fake(alive=False)
        for n, k, d in (("a", "pid", 8), ("b", "pid", 6), ("claude-x-1", "claude", 3), ("claude-y-1", "claude", 1)):
            with open(os.path.join(TMP, n + ".log"), "wb") as f: f.write(P._line({"e": "start", "title": n, "kind": k, "pid": 1, "t": NOW - d * 86400}))
        s.load(); s.clean(NOW, e); self.assertEqual(sorted(f for f in os.listdir(TMP) if f.endswith(".log")), ["b.log", "claude-y-1.log"])

    def test_text_table(self):
        import re, progress_text as X
        for k, v in X.W.items(): self.assertEqual(len(v), 2, k); self.assertEqual(*[sorted(set(re.findall(r"\{\d\}", s))) for s in v], k)
        src = "".join(open(os.path.join(SRC, n), encoding="utf-8").read() for n in ("progress.py", "progress_window.py"))
        for k in re.findall(r"""[^\w]T\("(\w+)"[,)]""", src): self.assertIn(k, X.W)
        for k in list(W.TONE): self.job().label(k)


class Studio(Base):
    """Roblox Studio 기록"""
    def put_logs(self, *keys, now=None):
        for f in os.listdir(DATA):
            if "_Studio_" in f and any(k in f for k in keys):
                p = os.path.join(TMP, "studio", f); shutil.copy(os.path.join(DATA, f), p); os.utime(p, (now or time.time(),) * 2)

    def load(self, *files):
        s = W.Store()
        for f in files: shutil.copy(os.path.join(DATA, f + ".log"), TMP)
        s.load(); return s

    def test_gold(self):
        """창이 꺼진 사이에 끝난 시험 — 골드 시험이 '멈춤'으로 떴던 것 그대로"""
        end = 1798095884.516                                                 # 16:04:44
        self.put_logs("FEDC2", now=end); s = self.load("20261224-160135-25144-e36e")
        self.assertEqual(s.all()[0].state(end + 3300, Fake()), "quiet")
        W.Studio().poll(s, end + 3300); j = s.all()[0]
        self.assertEqual((j.done_n, j.total, j.state(end + 3300, Fake()), len(s.jobs)), (43, 43, "done", 1)); self.assertAlmostEqual(j.tend, end, delta=0.01)
        self.assertEqual(self.one("골드 시험").end, "end")                      # 파일에도 남음
        n = os.path.getsize(j.path); s2 = W.Store(); s2.load(); W.Studio().poll(s2, end + 3400); self.assertEqual((os.path.getsize(j.path), len(s2.jobs)), (n, 1))     # 다시 켜도 그대로

    def test_revive_all(self):
        """부활 시험 여섯 번 — 같은 이름을 여러 번 등록해도 제 짝에 붙음"""
        names = ("20261224-110038-5816-3df7", "20261224-111808-8648-a6bb", "20261224-112158-20664-9c95", "20261224-112401-28916-be75", "20261224-113337-27800-dae6", "20261224-155641-16388-50e5")
        self.put_logs("59DE7", "F7D11", "2183C", "2F3B5", "AE552", "43736", "C8E26"); s = self.load(*names)
        W.Studio().poll(s, 1798099000); got = [(j.done_n, j.end) for j in s.all()]
        self.assertEqual(len(got), 6); self.assertTrue(all(e == "end" and n for n, e in got), got)

    def test_unregistered(self):
        """등록 없이 다시 돌린 것도 새 줄로 (골드 시험의 20개·10개짜리)"""
        end = 1798096059.2
        self.put_logs("FEDC2", "3D0A5", "F6DE5", now=end); s = self.load("20261224-160135-25144-e36e"); W.Studio().poll(s, end)
        self.assertEqual([(j.done_n, j.total, j.end) for j in s.all()], [(43, 43, "end"), (20, 20, "end"), (10, 10, "end")])
        s2 = W.Store(); s2.load(); W.Studio().poll(s2, end + 5); self.assertEqual(len(s2.jobs), 3)
        s3 = self.load(); W.Studio().poll(s3, end + 5, save=False); self.assertEqual(len(s3.jobs), 3)

    def line(self, t, s, f="0.1_X_Studio_AAAAA_last.log"):
        with open(os.path.join(TMP, "studio", f), "ab") as h: h.write((time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(t)) + ".%03dZ,1.5,ab,6,Info [FLog::CreatorOutput] PGT|%s\r\n" % (int(t * 1000) % 1000, s)).encode("utf-8"))

    def test_live(self):
        t = float(int(time.time())); self.cli("studio", "나무|심기", "--total", "9"); s, st = W.Store(), W.Studio(); s.load(); t = s.all()[0].t0 + 0.1
        with open(os.path.join(TMP, "studio", "0.1_X_Studio_AAAAA_last.log"), "wb") as h: h.write(b"2026 noise\r\n" * 1000)
        self.line(t, "나무/심기|1|9|참나무"); st.poll(s, t + 1); j = s.all()[0]; self.assertEqual((j.done_n, j.cur), (1, "참나무"))
        self.line(t + 1, "나무/심기|5|9"); self.line(t + 1, "다른 일|1|3"); st.poll(s, t + 2); self.assertEqual((j.done_n, len(s.jobs)), (5, 2))
        self.line(t + 2, "나무/심기|1|9"); st.poll(s, t + 3); self.assertEqual((j.done_n, j.tb), (1, j.t))                        # 다시 돌림
        self.line(t + 3, "나무/심기|fail|부품이 | 없음"); self.line(t + 4, "나무/심기|end"); st.poll(s, t + 5); self.assertEqual((j.end, j.note, len(s.jobs)), ("fail", "부품이 | 없음", 2))

    def test_two_files(self):
        self.cli("studio", "둘", "--total", "9"); s = W.Store(); s.load(); t = s.all()[0].t0 + 1
        for k in range(1, 9): self.line(t + k * 0.1, "둘|%d|9" % k, "0.1_X_Studio_%s_last.log" % ("AAAAA" if k % 2 else "BBBBB"))
        W.Studio().poll(s, t + 2); self.assertEqual(s.all()[0].done_n, 8)

    def test_big(self):
        """며칠 켜 둔 Studio 의 큰 기록도 창을 멈추지 않고 나눠 읽음"""
        self.cli("studio", "큰", "--total", "2"); s = W.Store(); s.load(); t = s.all()[0].t0 + 1
        with open(os.path.join(TMP, "studio", "0.1_X_Studio_AAAAA_last.log"), "wb") as h: h.write((b"x" * 199 + b"\n") * 150000)
        self.line(t, "큰|2|2"); self.line(t, "큰|end"); st, worst, k = W.Studio(), 0, 0
        while k < 9:
            a = time.time(); st.poll(s, t); worst = max(worst, time.time() - a); k += 1
            if not st.more: break
        self.assertEqual(s.all()[0].end, "end"); self.assertGreater(k, 2); self.assertLess(worst, 0.5)

    def test_status_reads(self):
        end = time.time(); self.cli("studio", "창 없이", "--total", "2"); t = W.find("창 없이").t0 + 0.2; self.line(t, "창 없이|2|2"); self.line(t, "창 없이|end")
        self.assertIn("창 없이 | 완료 | 총 2개 중 2개 완료 100%", self.cli("status").stdout.decode("utf-8"))


class Hook(Base):
    """Claude 가 일하는 중인지"""
    def h(self, ev, sid="abcd-1234", **k): P._hook(dict({"hook_event_name": ev, "session_id": sid}, **k))

    def c(self): return [j for j in self.logs() if j.kind == "claude"]

    def test_flow(self):
        self.h("UserPromptSubmit", prompt="<system-reminder>숨김</system-reminder>나무를 심어 줘\n두 번째 줄", cwd="C:\\일\\정원"); j = self.c()[0]; self.assertEqual((j.title, j.at, j.state(time.time(), Fake())), ("나무를 심어 줘 두 번째 줄", "정원", "run"))
        a = dict(tool_name="Bash", tool_input={"description": "긴 굽기"}, tool_use_id="1"); b = dict(tool_name="Read", tool_input={"file_path": "C:\\a\\b.txt"}, tool_use_id="2")
        self.h("PreToolUse", **a); self.h("PreToolUse", **b); self.h("PostToolUse", **b); j = self.c()[0]; self.assertEqual((j.busy, j.cur, j.done_n), (True, "명령 실행 중 — 긴 굽기", 2))
        self.assertEqual(j.state(time.time() + 600, Fake()), "run")
        self.h("PostToolUse", **a); j = self.c()[0]; self.assertEqual((j.busy, j.cur, j.state(time.time() + 400, Fake()), j.state(time.time() + 1000, Fake())), (False, "생각하는 중", "think", "stall"))
        self.h("PermissionRequest", tool_name="Bash"); self.assertEqual(self.c()[0].state(time.time(), Fake()), "ask")
        self.h("PostToolUse", **b); self.assertEqual(self.c()[0].state(time.time(), Fake()), "ask"); self.h("PostToolUse", **a); self.assertEqual(self.c()[0].state(time.time(), Fake()), "run")
        self.h("Stop", background_tasks=[{"type": "shell"}, {"type": "monitor"}]); j = self.c()[0]; self.assertEqual((j.state(time.time(), Fake()), j.bg), ("done", 1))
        self.h("PostToolUse", **a); self.h("PreToolUse", agent_id="x", **b); self.assertEqual(self.c()[0].end, "end")                                             # 늦게 온 알림
        self.h("UserPromptSubmit", prompt="<task-notification>끝</task-notification>"); self.assertEqual([x.title for x in self.c()], ["나무를 심어 줘 두 번째 줄"])          # 앱이 이어 하게 한 것
        self.h("SessionEnd"); self.assertEqual(self.c(), [])

    def test_denied(self):
        """거절한 도구가 '명령 실행 중'으로 남지 않음"""
        a = dict(tool_name="Bash", tool_input={"description": "지우기"}, tool_use_id="1"); b = dict(tool_name="Read", tool_input={}, tool_use_id="2"); now = time.time()
        self.h("UserPromptSubmit", prompt="가"); self.h("PreToolUse", **a); self.h("PermissionDenied", **a); j = self.c()[0]; self.assertEqual((j.busy, j.cur, j.ask), (False, "생각하는 중", False))      # 자동 모드가 거절
        a["tool_use_id"] = "3"; self.h("PreToolUse", **a); self.h("PermissionRequest", tool_name="Bash"); self.assertEqual(self.c()[0].state(now, Fake()), "ask")
        time.sleep(1.7); self.h("PreToolUse", **b); self.assertEqual(list(self.c()[0].tools), ["2"]); self.h("PostToolUse", **b); j = self.c()[0]; self.assertEqual((j.busy, j.cur, j.state(now, Fake())), (False, "생각하는 중", "run"))      # 사용자가 거절: 끝 알림이 안 옴
        a["tool_use_id"] = "4"; self.h("PreToolUse", **a); self.h("PermissionRequest", tool_name="Bash"); time.sleep(1.7); self.h("PreToolUse", agent_id="x", **dict(b, tool_use_id="5")); self.assertIn("4", self.c()[0].tools)      # 도우미의 도구는 상관없음

    def test_late_start(self):
        self.h("UserPromptSubmit", prompt="가"); self.h("PostToolUse", tool_name="Read", tool_use_id="9"); self.h("PreToolUse", tool_name="Read", tool_input={}, tool_use_id="9"); self.assertFalse(self.c()[0].busy)

    def test_junk(self):
        for d in ({}, {"hook_event_name": "Stop"}, {"session_id": "x"}, {"hook_event_name": "PreToolUse", "session_id": "x", "tool_input": "글"}, {"hook_event_name": "뭐지", "session_id": "y"}): P._hook(d)
        self.assertEqual(len(self.c()), 1)
        for b in (b"", b"[]", b"{bad", b"\xff\xfe"): r = self.cli("hook", inp=b); self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""))

    def test_options(self):
        P.save_conf(hide=True); self.h("UserPromptSubmit", prompt="비밀"); self.assertEqual(self.c()[0].title, "질문 (내용 가림)")
        P.save_conf(claude=False); self.h("UserPromptSubmit", sid="zz", prompt="안 보임"); self.assertEqual(len(self.c()), 1)

    def test_interrupt(self):
        t = os.path.join(TMP, "talk.jsonl"); open(t, "w").close(); self.h("UserPromptSubmit", prompt="가", transcript_path=t)
        with open(t, "a", encoding="utf-8") as f: f.write('{"timestamp":"%s.000Z","message":{"content":[{"type":"text","text":"[Request interrupted by user]"}]}}\n' % time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(time.time() + 1)))
        self.assertEqual(self.c()[0].state(time.time(), Fake()), "cut"); self.h("Interrupt"); self.assertEqual(self.c()[0].state(time.time(), Fake()), "cut")

    def test_old_format(self):
        """1.x 훅이 쓴 줄 (바꾸는 동안 섞여도 됨)"""
        j = self.job({"now": "명령 실행 중", "n": 1, "busy": 1, "t": NOW}, kind="claude"); self.assertTrue(j.busy); j.feed({"now": "생각하는 중", "t": NOW}); self.assertFalse(j.busy)
        j.feed({"now": "답", "ask": 1, "t": NOW}); self.assertEqual(j.state(NOW, Fake()), "ask"); j.feed({"e": "end", "t": NOW}); self.assertEqual(j.state(NOW, Fake()), "done")


class Run(Base):
    """명령 감싸기와 명령줄"""
    def run_(self, code, *opt, title="감", **k): return self.cli("run", title, *opt, "--", PY, "-c", code, **k)

    def test_match(self):
        r = self.run_("print('BUILT a');print('x');print('BUILT b');import sys;sys.exit(4)", "--total", "2", "--match", r"^BUILT (\S+)"); j = self.one("감")
        self.assertEqual((r.returncode, r.stdout.replace(b"\r", b""), j.done_n, j.cur, j.end, j.note), (4, b"BUILT a\nx\nBUILT b\n", 2, "b", "fail", "BUILT b (종료 코드 4)"))

    def test_bad_match(self):
        r = self.run_("print('실행됨')", "--match", "("); self.assertEqual((r.returncode, r.stdout.strip()), (0, "실행됨".encode())); self.assertIn("정규식", r.stderr.decode("utf-8"))

    def test_auto(self):
        for code, want in (("[print('[%d/40] 굽기'%i) for i in range(1,41)]", (40, 40, "")), ("import sys\nfor i in range(0,101,5): sys.stdout.write('\\r%3d%%|###'%i)", (100, 100, "%")),
                           ("for i in range(1,8): print(' %d%%|##  | %d/7 [00:01<00:02]'%(i*14,i))", (7, 7, "")), ("print('2026/12/24 날짜');print('2026/12/25');print('src/1/2.py');print('v1.2/5.6')", (0, None, "")),
                           ("print('Epoch 1/3');print('Epoch 2/3');print('Epoch 3/3')", (3, 3, ""))):
            r = self.run_(code); j = self.one("감"); self.assertEqual((r.returncode, j.done_n, j.total, j.unit, j.end), (0, *want, "end"), code); shutil.rmtree(TMP); os.makedirs(TMP)

    def test_live_progress(self):
        """\\r 로 고쳐 쓰는 출력이 끝나기 전에 보임"""
        p = subprocess.Popen([PY, os.path.join(SRC, "progress.py"), "run", "바로", "--", PY, "-c", "import sys,time\nfor i in range(1,6): sys.stdout.write('%d/5\\r'%i); sys.stdout.flush(); time.sleep(.5)"], stdout=subprocess.PIPE)
        end = time.time() + 20
        while time.time() < end and not any(j.title == "바로" and 0 < j.done_n < 5 for j in self.logs()): time.sleep(0.05)
        self.assertIsNone(p.poll()); p.communicate(); self.assertEqual(self.one("바로").done_n, 5)

    def test_error_line(self):
        self.run_("raise ValueError('벽돌이 없음')"); self.assertEqual(self.one("감").note, "ValueError: 벽돌이 없음 (종료 코드 1)")

    def test_missing(self):
        r = self.cli("run", "없음", "--", "그런거없음.exe"); self.assertEqual(r.returncode, 127); self.assertEqual(self.one("없음").end, "fail")

    def test_markers(self):
        r = self.run_("print('PGT|x|3|9|벽');print('보임')"); j = self.one("감"); self.assertEqual((r.stdout.strip(), j.done_n, j.total, j.cur), ("보임".encode(), 3, 9, "벽"))

    def test_encoding(self):
        r = self.run_("import sys;sys.stdout.buffer.write('한글 1/2\\n한글 2/2\\n'.encode('cp949'))"); self.assertIn("한글 2/2", r.stdout.decode("utf-8"))

    def test_closed_pipe(self):
        """받는 쪽(| head)이 먼저 닫혀도 명령은 끝까지 돎"""
        f = os.path.join(TMP, "끝.txt"); p = subprocess.Popen([PY, os.path.join(SRC, "progress.py"), "run", "머리", "--", PY, "-c", "import time\nfor i in range(300): print('줄',i)\nopen(%r,'w').write('1')" % f], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        p.stdout.readline(); p.stdout.close(); p.wait(30); self.assertEqual((p.returncode, os.path.exists(f), p.stderr.read()), (0, True, b"")); p.stderr.close()

    def test_pipe(self):
        r = self.cli("pipe", "변환", "--total", "3", "--match", "^끝 (.*)", inp="끝 a\n끝 b\n".encode()); j = self.one("변환"); self.assertEqual((r.returncode, j.done_n, j.cur, j.state(time.time(), Fake())), (0, 2, "b", "part"))

    def test_by_name(self):
        ok = lambda *a: self.assertEqual(self.cli(*a).returncode, 0, a)
        ok("start", "손", "--total", "5"); ok("add", "손", "--now", "담장"); ok("add", "손", "2", "--bad"); ok("add", "손", "--done", "4"); j = self.one("손"); self.assertEqual((j.done_n, j.bad, j.cur, j.state(time.time(), Fake())), (4, 2, "담장", "run"))
        ok("done", "손", "끝!"); self.assertEqual((self.one("손").end, self.one("손").note), ("end", "끝!")); ok("done", "손"); ok("fail", "없는 일")
        ok("add", "바로 셈", "--total", "3"); self.assertEqual(self.one("바로 셈").done_n, 1); ok("history"); ok("status")

    def test_config(self):
        self.assertEqual(self.cli("config", "lang", "en").stdout.strip(), b"lang = en"); self.assertIn(b"No past jobs", self.cli("history").stdout); self.assertNotEqual(self.cli("config", "size", "huge").returncode, 0)
        with open(os.path.join(TMP, "config.json"), "w") as f: f.write("{깨짐")
        self.assertEqual(P.conf()["on"], True)

    def test_slow_item(self):
        """하나가 오래 걸려도 CPU 를 쓰고 있으면 '멈춤'이 아님"""
        ps = [subprocess.Popen([PY, "-c", c]) for c in ("while 1: pass", "import time; time.sleep(60)")]
        try:
            time.sleep(1.2)                                        # 파이썬이 켜지느라 쓰는 CPU 는 빼고
            e = W.Env(); e.every = 0.3; [e.busy(p.pid, time.time()) for p in ps]; time.sleep(0.8); self.assertEqual([e.busy(p.pid, time.time()) for p in ps], [True, False])
        finally: [p.kill() for p in ps]; [p.wait() for p in ps]


class Win(Base):
    """창 (화면에는 안 띄움)"""
    def setUp(self):
        super().setUp(); os.environ["PROGRESS_HIDDEN"] = "1"; self.errs = []; self.w = None

    def tearDown(self):
        if self.w and not self.w.gone: self.w.quit(again=False)
        self.assertEqual(self.errs, [])

    def rec(self, name, st, *evs):
        with open(os.path.join(TMP, name + ".log"), "wb") as f:
            for e in (dict({"e": "start", "kind": "cli", "total": 9, "title": name, "t": time.time() - 30}, **st),) + evs: f.write(P._line(dict(e)))

    def win(self):
        import traceback
        self.w = w = W.Window(); w.oops = lambda where: self.errs.append(traceback.format_exc()); w.tick(); w.root.update(); return w

    def beat(self, w): w.tick(); w.root.update()

    def seed(self):
        t = time.time(); end = {"e": "end", "t": t - 5}
        self.rec("도는 것", {}, {"n": 3, "now": "가", "t": t}); self.rec("멈춘 것", {"t": t - 900}, {"n": 3, "now": "나", "t": t - 800}); self.rec("기다림", {"kind": "studio"}); self.rec("소식 없음", {"kind": "studio", "t": t - 500})
        self.rec("완료", {}, {"n": 9, "t": t - 6}, end); self.rec("덜 끝남", {}, {"n": 2, "t": t - 6}, end); self.rec("실패 섞임", {}, {"n": 9, "bad": 2, "t": t - 6}, end); self.rec("실패", {}, {"e": "fail", "note": "까닭" * 90, "t": t - 5})
        self.rec("꺼짐", {"kind": "pid", "pid": 999999}, {"n": 1, "t": t - 6}); self.rec("모름", {"total": None}, {"n": 4, "t": t}); self.rec("영", {"total": 0}); self.rec("넘침", {}, {"n": 12, "t": t}); self.rec("퍼센트", {}, {"done": 45, "total": 100, "unit": "%", "t": t})
        for i, e in enumerate(({"now": "명령", "busy": 1, "n": 1, "t": t}, {"now": "답", "ask": 1, "t": t}, {"e": "cut", "t": t}, {"e": "end", "err": 1, "note": "서버", "t": t}, {"e": "end", "bg": 2, "t": t})): self.rec("claude-%d" % i, {"kind": "claude", "at": "일%d" % i}, e)

    def test_all_states(self):
        self.seed(); w = self.win(); self.assertEqual(len(w.rows), 18)
        look = lambda: [(w.cv.type(i), w.cv.coords(i), {k: w.cv.itemcget(i, k) for k in (("text", "fill", "font") if w.cv.type(i) == "text" else ("image",) if w.cv.type(i) == "image" else ("fill",))}) for i in w.cv.find_all()]
        for kw in ({}, {"small": True}, {"small": False, "theme": "light"}, {"size": "large", "lang": "en"}, {"size": "small", "theme": "auto", "lang": "ko"}):
            w.set(**kw); P._lang[0] = 0
            for off in range(len(w.rows)):
                w.off = off
                while w.draw(): pass
                a = look(); w.sig = None; w.done_ops = []; w.draw(); self.assertEqual(a, look(), (kw, off))         # 고쳐 그린 것 = 새로 그린 것
                self.assertLess(w.h, w.m["work"][3] - w.m["work"][1])

    def test_mouse(self):
        self.seed(); w = self.win(); E = lambda x, y, d=0: type("E", (), dict(x=int(x), y=int(y), x_root=int(x) + w.root.winfo_x(), y_root=int(y) + w.root.winfo_y(), delta=d))
        w.wheel(E(9, 9, -120)); self.assertEqual(w.off, 1); w.wheel(E(9, 9, 120)); w.wheel(E(9, 9, 120)); self.assertEqual(w.off, 0)
        x0, y0, x1, y1, act, j = [h for h in w.hits if h[4] == "row"][0]; w.hover(E(x0 + 9, y1 - 3)); h = [h for h in w.hits if h[4] == "hide"][0]
        w.hover(E(h[0] + 3, h[3] - 3)); w.press(E(h[0] + 3, h[3] - 3)); w.release(E(h[0] + 3, h[3] - 3)); self.assertNotIn(j, [r[0] for r in w.rows]); self.beat(w); self.assertNotIn(j.title, [r[0].title for r in w.rows])
        self.assertNotIn(j.title, [x.title for x in self.logs() if not x.hid])                                                              # 창을 다시 켜도 치워진 채
        w.hide([x for x, st in w.rows if st not in W.OPEN]); self.beat(w); self.assertTrue(all(st in W.OPEN for _, st in w.rows))
        h = [h for h in w.hits if h[4] == "small"][0]; e = E((h[0] + h[2]) / 2, 9); w.press(e); w.release(e); self.assertTrue(P.conf()["small"])

    def test_menu(self):
        """오른쪽 클릭 메뉴의 모든 항목이 눌림"""
        import tkinter; self.seed(); w = self.win(); real, got = tkinter.Menu.tk_popup, []; tkinter.Menu.tk_popup = lambda m, x, y: got.append(m)
        E = lambda x, y: type("E", (), dict(x=int(x), y=int(y), x_root=0, y_root=0, delta=0))
        try:
            w.off = [i for i, r in enumerate(w.rows) if r[0].note][0]; w.draw(); h = [h for h in w.hits if h[4] == "row" and h[5].note][0]; w.menu(E(h[0] + 9, h[1] + 9)); m = got[-1]
            names = [m.entrycget(i, "label") if m.type(i) != "separator" else "" for i in range(m.index("end") + 1)]; self.assertEqual(len([n for n in names if n]), 14, names)
            for key, opts in (("m_size", ("large", "normal")), ("m_theme", ("light", "dark")), ("m_sound", ("all", "off"))):
                sub = m.nametowidget(m.entrycget(names.index(P.T(key)), "menu"))
                for o in opts:
                    k = [i for i in range(sub.index("end") + 1) if sub.entrycget(i, "value") == o][0]; sub.invoke(k); self.assertEqual(P.conf()[key[2:]], o)
            m.invoke(names.index(P.T("m_private"))); self.assertTrue(P.conf()["hide"]); m.invoke(names.index(P.T("m_home"))); n = len(w.rows); m.invoke(names.index(P.T("m_hide"))); self.assertEqual(len(w.rows), n - 1)
            m.invoke(names.index(P.T("m_clear"))); self.assertTrue(all(st in W.OPEN for _, st in w.rows)); m.invoke(names.index(P.T("m_off"))); self.assertTrue(w.gone); self.assertFalse(P.conf()["on"])
        finally: tkinter.Menu.tk_popup = real

    def test_place(self):
        two = [{"dev": "A", "first": True, "work": (0, 0, 1920, 1040), "side": 1080}, {"dev": "B", "first": False, "work": (-2560, -200, 0, 1200), "side": 1440}]
        real = W.PM.all; W.PM.all = staticmethod(lambda: two)
        try:
            with open(os.path.join(TMP, "window.json"), "w") as f: json.dump({"right": -111, "bottom": 985, "small": False}, f)                # 1.x 에서 옮겨 둔 자리
            self.rec("가", {}, {"n": 1, "t": time.time()}); w = self.win(); self.assertEqual((w.m["dev"], w.W), ("B", 590)); x, y = w.rect(); self.assertTrue(-2560 <= x and x + w.W + 2 <= 0 and y + w.h + 2 <= 1200, (x, y))
            w.keep(-2560 + w.W + 2, -200 + w.h + 2); self.assertEqual(w.c["pos"]["edge"], "top"); self.assertEqual(w.rect(), (-2560, -200))                   # 왼쪽 위에 붙이면 아래로 자람
            W.PM.all = staticmethod(lambda: two[:1]); w.t_mon = 0; self.beat(w); x, y = w.rect(); self.assertEqual((w.m["dev"], w.W), ("A", 442)); self.assertTrue(0 <= x and x + w.W + 2 <= 1920 and 0 <= y)        # 모니터를 뽑음
            W.PM.all = staticmethod(lambda: two); w.t_mon = 0; self.beat(w); self.assertEqual(w.m["dev"], "B")                                      # 다시 꽂으면 제자리
            for r, b in ((9999, 9999), (-9999, -9999), (0, 0), (1000, 500)):
                w.keep(r, b); x, y = w.rect(); l, t, rr, bb = w.m["work"]; self.assertTrue(l <= x and x + w.W + 2 <= rr and t <= y and y + w.h + 2 <= bb, (r, b, x, y))
        finally: W.PM.all = staticmethod(real)

    def test_survives(self):
        """한 작업이 이상해도, 한 박자가 통째로 실패해도 창은 계속 돎"""
        self.seed(); w = self.win(); n = len(w.rows); j = w.rows[0][0]; j.state = None; self.beat(w); self.assertEqual((len(w.rows), len(self.errs)), (n - 1, 1)); self.errs.clear()
        load = w.store.load; w.store.load = None; self.beat(w); self.assertEqual(len(self.errs), 1); self.errs.clear(); w.store.load = load; del j.state; self.rec("새것", {}, {"n": 1, "t": time.time()}); self.beat(w); self.assertIn("새것", [r[0].title for r in w.rows])

    def test_flash_and_past(self):
        self.rec("가", {"t": time.time() - 500}, {"n": 9, "t": time.time() - 420}, {"e": "end", "t": time.time() - 420}); self.rec("나", {}, {"n": 1, "t": time.time()}); self.rec("다", {"title": "가"}); w = self.win(); j = [r[0] for r in w.rows if r[0].title == "가"][0]; self.assertAlmostEqual(j.past, 80, delta=1)
        j = [r[0] for r in w.rows if r[0].title == "나"][0]; P.put(j.path, {"e": "fail"}); self.beat(w); self.assertGreater(j.flash, time.time())

    def test_auto_close(self):
        self.rec("가", {}, {"n": 1, "t": time.time()}); w = self.win(); w.hide([w.rows[0][0]]); self.beat_quiet(w); self.assertTrue(w.gone)

    def beat_quiet(self, w): w.tick()


class Proc(Base):
    """진짜 창 프로세스를 띄웠다 껐다 (화면에는 안 보임)"""
    def setUp(self):
        super().setUp(); self.src = os.path.join(TMP, "src_" + self._testMethodName); shutil.copytree(SRC, self.src, ignore=shutil.ignore_patterns("tests", "__pycache__", "progress_dir.txt"))
        self.env = {k: v for k, v in os.environ.items() if k != "PROGRESS_WINDOW"}; self.env["PROGRESS_HIDDEN"] = "1"

    def tearDown(self): W.close_window(); self.assertFalse(P.window_alive()); self.assertFalse(os.path.exists(os.path.join(TMP, "error.log")) and read(os.path.join(TMP, "error.log")))

    def go(self, *a): return subprocess.run([PY, os.path.join(self.src, "progress.py"), *a], env=self.env, capture_output=True, timeout=30)

    def until(self, f, s=15):
        end = time.time() + s
        while time.time() < end:
            try:
                r = f()
                if r: return r
            except (OSError, ValueError): pass
            time.sleep(0.1)
        self.fail("시간 안에 안 됨")

    def pid(self): return json.loads(read(os.path.join(TMP, "window.info")))["pid"]

    def test_life(self):
        [p.wait() for p in [subprocess.Popen([PY, os.path.join(self.src, "progress.py"), "start", "일%d" % i, "--total", "3"], env=self.env) for i in range(6)]]      # 한꺼번에 시작해도 창은 하나
        self.until(P.window_alive); a = self.until(self.pid); time.sleep(1); self.assertEqual(self.pid(), a)
        subprocess.run(["taskkill", "/f", "/pid", str(a)], capture_output=True); self.until(lambda: not P.window_alive())                    # 창이 강제로 꺼져도
        self.go("start", "다시", "--total", "2"); b = self.until(lambda: self.pid() != a and self.pid()); self.until(P.window_alive)           # 다음 작업 때 다시 뜸
        time.sleep(1); f = os.path.join(self.src, "progress_text.py"); append(f, "\n"); c = self.until(lambda: self.pid() != b and self.pid(), 25); self.until(P.window_alive)          # 새 버전이 깔리면 스스로 바뀜
        self.assertIsNone(P._born(b)); r = self.go("doctor").stdout.decode("utf-8"); self.assertIn("창이 떠 있습니다", r); self.assertNotIn("고장", r)
        self.assertEqual(self.go("off").returncode, 0); self.assertFalse(P.window_alive()); self.go("start", "꺼 둠"); time.sleep(1.5); self.assertFalse(P.window_alive()); self.go("on"); self.until(P.window_alive)

    def test_close_queue(self):
        """여러 개가 한꺼번에 뜨려고 기다리던 중이라도, 닫으면 닫힌 채로 있음"""
        self.go("start", "가"); self.until(P.window_alive); self.until(self.pid)
        q = [subprocess.Popen([PY, os.path.join(self.src, "progress.py"), "window"], env=self.env) for _ in range(4)]; time.sleep(1)
        self.assertTrue(W.close_window()); [p.wait(20) for p in q]; self.assertFalse(P.window_alive())
        self.go("start", "나"); self.until(P.window_alive)                                                    # 다음 작업 때는 다시 뜸

    def test_missed_studio(self):
        """창이 없는 동안 다 끝난 Studio 시험을, 나중에 뜬 창이 알아봄 (처음 신고된 문제)"""
        t = time.time(); f = shutil.copy(os.path.join(DATA, [x for x in os.listdir(DATA) if "FEDC2" in x][0]), os.path.join(TMP, "studio"))
        shutil.copy(os.path.join(DATA, "20261224-160135-25144-e36e.log"), TMP); self.go("start", "딴 일"); self.until(lambda: self.one("골드 시험").end == "end")

    def test_broken_python(self):
        """tkinter 를 못 쓰는 파이썬이면 다른 파이썬을 찾아봄"""
        with open(os.path.join(self.src, "tkinter.py"), "w") as f: f.write("raise ImportError('no tkinter')")
        self.go("start", "가"); self.until(lambda: "no tkinter" in read(os.path.join(TMP, "error.log"))); time.sleep(3)
        self.assertFalse(P.window_alive()); os.remove(os.path.join(TMP, "error.log"))


def _child(p):
    for _ in range(100): p.step()


if __name__ == "__main__":
    if sys.argv[1:] == ["--pool"]:
        import multiprocessing
        with P.Progress("여러 프로세스", 1200) as p, multiprocessing.Pool(4) as q: q.map(_child, [p] * 12)
        sys.exit(0)
    groups = [n for n, c in list(globals().items()) if isinstance(c, type) and issubclass(c, Base) and c is not Base]
    if len(sys.argv) == 1:                                       # 묶음마다 프로세스 하나씩 동시에
        ps = [(g, subprocess.Popen([PY, os.path.abspath(__file__), g], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)) for g in groups]; bad = 0
        for g, p in ps: o = p.communicate(timeout=300)[0].decode("utf-8", "replace"); bad += p.returncode != 0; print("%s %s — %s" % ("통과" if not p.returncode else "실패", g, o if p.returncode else [l for l in o.splitlines() if l.startswith("Ran")][0]))
        shutil.rmtree(TMP, ignore_errors=True); sys.exit(bad)
    try: sys.exit(not unittest.main(argv=sys.argv, exit=False).result.wasSuccessful())
    finally: shutil.rmtree(TMP, ignore_errors=True)

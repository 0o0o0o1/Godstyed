# 설명서 만들기 + 배포 묶음 만들기 → exports/진행막대_<버전>.zip     (progress*.py·SKILL.*.md 를 고쳤으면 다시 실행)
# 저장소의 .claude/skills/progress-bar/SKILL.md 도 여기 SKILL.ko.md 에서 나온다 → 고칠 때는 SKILL.ko.md 를 고칠 것.
import os, re, sys, ast, zipfile, getpass
SELLER = ""            # 팔기 전에 채울 것: 이용약관에 들어갈 판매자 이름·연락처
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def rd(*p):
    with open(os.path.join(*p), encoding="utf-8") as f: return f.read().replace("\r\n", "\n")


code = {n: rd(R, "scripts", n) for n in ("progress.py", "progress_window.py", "progress_text.py")}
for n, s in code.items(): ast.parse(s, n)
ver = re.search(r'^VERSION = "(.+)"', code["progress.py"], re.M).group(1)
fill = lambda s: s.replace("{{VER}}", ver).replace("{{SELLER}}", SELLER or "(판매자 이름과 연락처)")

skill = rd(H, "SKILL.ko.md").replace("{{RUN}}", "python scripts/progress.py").replace("`{{DIR}}/progress.py`", "`scripts/progress.py`").replace("{{DIR}}", r"<저장소>\scripts").replace("{{BLENDER}}", "D:/blender.exe").replace("{{SET}}", "`.claude/settings.json`")
assert "{{" not in skill
out = os.path.join(R, ".claude", "skills", "progress-bar", "SKILL.md")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8", newline="\n") as f: f.write(skill)

BAT = """@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist install.py (
  echo 압축을 먼저 풀고, 풀린 폴더 안에서 다시 눌러 주세요.
  echo Please extract the zip first.
  pause
  exit /b 1
)
set PY=
python -c "import sys,tkinter;sys.exit(sys.version_info[1]<11)" >nul 2>nul && set PY=python
if not defined PY py -c "import sys,tkinter;sys.exit(sys.version_info[1]<11)" >nul 2>nul && set PY=py
if not defined PY (
  echo 파이썬 3.11 이상이 없습니다. https://www.python.org/downloads/ 에서 설치한 뒤 다시 눌러 주세요.
  echo 설치 첫 화면에서 "Add python.exe to PATH" 를 꼭 켜세요.
  echo Python 3.11 or later was not found. Install it from python.org and tick "Add python.exe to PATH".
  pause
  exit /b 1
)
%PY% -B install.py ARG
set R=%errorlevel%
echo.
pause
exit /b %R%
"""
files = {"설치.bat": BAT.replace(" ARG", ""), "지우기.bat": BAT.replace("ARG", "--remove"), "점검.bat": BAT.replace("ARG", "--check"), "install.py": rd(H, "install.py"),
         "SKILL.ko.md": rd(H, "SKILL.ko.md"), "SKILL.en.md": rd(H, "SKILL.en.md"), **code, **{n: "\ufeff" + fill(rd(H, n)) for n in ("읽어보기.txt", "README.en.txt", "바뀐점.txt", "이용약관.txt")}}
for n, s in files.items():                                      # 만든 사람 PC·프로젝트 이름이 딸려 가지 않게
    m = re.search(r"(?i)godst|(?<![\\\w])D:[/\\]|[/\\]Users[/\\]\w|@gmail|" + re.escape(getpass.getuser()), s)
    assert not m, "%s 에 내 PC 정보: %s" % (n, s[max(0, m.start() - 40):m.end() + 40])
out = os.path.join(R, "exports", "진행막대_%s.zip" % ver)
os.makedirs(os.path.dirname(out), exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n, s in files.items(): z.writestr("진행막대/" + n, s.replace("\n", "\r\n") if n.endswith((".bat", ".txt")) else s)
print(out)
if not SELLER: print("주의: 이용약관의 판매자 이름이 비어 있음 (make_zip.py 의 SELLER)")

# 친구에게 보낼 묶음 만들기 → exports/진행막대.zip  (progress.py·SKILL.md 를 고쳤으면 다시 실행)
import os, zipfile
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
rd = lambda *p: open(os.path.join(*p), encoding="utf-8").read().replace("\r\n", "\n")


def rep(s, pairs):
    for a, b in pairs:
        assert a in s, "바꿀 글이 없음: " + a
        s = s.replace(a, b)
    return s


code = rep(rd(R, "scripts", "progress.py"), [
    ('DIR = os.path.join(ROOT, "exports", "_progress")', 'DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_progress")'),
    ("# AppData·TEMP 는 스토어판 파이썬·앱마다 다른 폴더로 바뀔 수 있어 저장소 안(.gitignore 된 exports)에 둔다", "# AppData·TEMP 는 스토어판 파이썬·앱마다 다른 폴더로 바뀔 수 있어 이 파일 옆에 둔다"),
    ("exports/_progress/<작업>.log", "_progress/<작업>.log"),
    (".claude/skills/progress-bar/SKILL.md", "SKILL.md"), (".claude/settings.json", "settings.json")])
skill = rep(rd(R, ".claude", "skills", "progress-bar", "SKILL.md"), [
    (r"<저장소>\scripts", "{{DIR}}"), ("python scripts/progress.py", "{{RUN}}"), ("`scripts/progress.py`", "`{{DIR}}/progress.py`"),
    ("`progress.py start", "`{{RUN}} start"), ("D:/blender.exe", "blender"), (".claude/settings.json", "~/.claude/settings.json")])
bat = """@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist install.py (
  echo 압축을 먼저 풀고, 풀린 폴더 안에서 다시 눌러 주세요.
  pause
  exit /b 1
)
set PY=
python -c "1" >nul 2>nul && set PY=python
if not defined PY py -c "1" >nul 2>nul && set PY=py
if not defined PY (
  echo 파이썬이 없습니다. https://www.python.org/downloads/ 에서 설치한 뒤 다시 눌러 주세요.
  echo 설치 첫 화면에서 "Add python.exe to PATH" 를 꼭 켜세요.
  pause
  exit /b 1
)
%PY% install.py ARG
pause
"""
out = os.path.join(R, "exports", "진행막대.zip")
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for n, s in (("설치.bat", bat.replace(" ARG", "")), ("지우기.bat", bat.replace("ARG", "--remove")), ("읽어보기.txt", "\ufeff" + rd(H, "읽어보기.txt")),
                 ("install.py", rd(H, "install.py")), ("progress.py", code), ("SKILL.md", skill)):
        z.writestr("진행막대/" + n, s.replace("\n", "\r\n") if n.endswith((".bat", ".txt")) else s)
print(out)

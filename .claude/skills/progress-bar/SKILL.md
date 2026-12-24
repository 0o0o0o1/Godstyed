---
name: progress-bar
description: 진행 막대 창 — 긴 작업의 "총 N개 중 M개 완료"와 퍼센트, 남은 시간, 작업 중·멈춤·실패·완료를 화면 위 작은 창에 띄운다. 여러 개를 처리하거나 20초 넘게 걸릴 명령(Python·Bash·blender -b·Studio execute_luau)을 돌리기 전에 스스로 쓰고, 사용자가 "진행 상황", "몇 퍼센트", "작업 중인지 모르겠다", "멈춘 작업이라고 떠" 라고 할 때 쓴다.
---

# 진행 막대

도구는 `scripts/progress.py` (설치할 것 없음). 작업을 시작하면 창이 저절로 뜨고, **숫자는 돌아가는 스크립트가 스스로 올린다** — Claude 는 시작할 때 한 번 붙이기만 하고, 숫자를 보려고 도구를 부르거나 기다리지 않는다.
막대 쪽에서 무슨 일이 나도 본 작업의 결과·출력·종료 코드는 바뀌지 않는다.

## 1. 개수와 이름 정하기
- 하나 = 사용자가 셀 수 있는 것(이미지 한 장, 건물 하나, 부품 하나). 하나가 몇 분씩 걸리면 더 잘게 나눈다.
- 총 개수는 실제로 센 값만 넣는다. 모르면 빼면 되고, 그때는 퍼센트 없이 완료 개수와 지금 하는 일만 나온다.
- 이름·지금 하는 일은 한국어로 짧게. 같은 때 도는 작업끼리 이름이 겹치지 않게. 다시 돌릴 때는 같은 이름을 쓴다 (앞의 실패 줄이 사라지고, 지난번에 걸린 시간이 나옴).

## 2. 작업 종류에 맞게 붙이기

**고치지 않을 스크립트·프로그램** — 앞에 감싸기만 한다. 출력에 `12/40`·`45%` 같은 것이 있으면 스스로 알아보고 센다.
```
python scripts/progress.py run "영상 바꾸기" -- 명령 인자…
python scripts/progress.py run "건물 굽기" --total 8 --match "^BUILT (\S+)" -- D:/blender.exe -b --factory-startup --python-exit-code 1 --python x.py
```
- 그런 출력이 없으면 `--match 정규식`: 맞는 줄마다 1, 괄호 부분이 "지금 하는 일".
- `blender -b` 는 스크립트가 오류로 끝나도 종료 코드가 0 이라 `--python-exit-code 1` 을 꼭 넣고, 안의 `print` 는 `flush=True` (없으면 숫자가 한꺼번에 오름).

**Python (화면 Blender, `blender -b` 안의 파이썬도 같음)**
```python
import sys; sys.path.insert(0, r"<저장소>\scripts")
from progress import track, Progress
for f in track(files, "텍스처 굽기", os.path.basename):   # 셋째 = 지금 하는 일로 보일 글 (생략 가능). 개수를 모르는 것은 total=N
    ...
with Progress("마을 정리", total=24) as p:                # 반복문 하나로 안 되는 일
    p.now("담장"); ...; p.step()                          # 실패한 것은 p.step(ok=False), 개수가 바뀌면 p.set(done=3, total=30)
```
예외가 나거나 프로세스가 꺼지면 까닭과 함께 실패로 나온다. 스레드·`multiprocessing.Pool` 에 `p` 를 그대로 넘겨도 된다.

**Bash 반복문**
```
for f in *.png; do 처리 "$f"; echo "끝 $f"; done | python scripts/progress.py pipe "변환" --total 40 --match "^끝 (.*)"
```
파이프 쪽은 앞 명령의 종료 코드를 모른다: 모자라면 "덜 끝남"으로 나온다. 종료 코드가 필요하면 앞에 `set -o pipefail;`.

**Roblox Studio `execute_luau`** — Luau 는 파일을 못 쓰지만 `print` 가 Studio 기록 파일에 바로 찍혀서, 한 번 부른 실행 도중에도 숫자가 올라간다. 나눠 부를 필요 없다. 먼저 등록하고, 같은 이름으로 print 한다.
```
python scripts/progress.py studio "나무 심기" --total 300
```
```lua
local function track(name, items, fn)
	local total, last = #items, 0
	for i, it in items do
		local ok, e = pcall(fn, it, i)
		if not ok then
			print(`PGT|{name}|{i - 1}|{total}|{it}`)
			print(`PGT|{name}|fail|{e}`)
			error(e, 0)
		end
		if i == total or os.clock() - last >= 0.1 then   -- 출력 창이 넘치지 않게 1초에 10번까지
			last = os.clock()
			print(`PGT|{name}|{i}|{total}|{it}`)
		end
	end
	print(`PGT|{name}|end`)
end
```
- 이름에 `|` 를 쓰지 않는다. 끝에는 꼭 `PGT|이름|end`.
- 등록을 빼먹거나 같은 시험을 다시 돌려도 첫 숫자가 오면 줄이 저절로 생긴다. 창이 꺼져 있던 사이의 숫자도 나중에 읽는다.
- `task.wait()` 없이 오래 돌면 숫자는 올라가도 Studio 화면은 굳는다. 덩어리마다 `task.wait()`.
- `track` 밖에서 난 오류나 실행 시간 초과는 알릴 길이 없어 60초 뒤 "멈춘 것 같음"으로 나온다. 그때는 `python scripts/progress.py fail "나무 심기" "까닭"` 으로 닫는다.

**도구를 여러 번 불러야만 하는 일** (한 스크립트로 못 묶을 때만): 어차피 부르는 명령 뒤에 덧붙인다. 막대만을 위해 따로 부르지 않는다.
`python scripts/progress.py start "이름" --total 5` → `add "이름" --now "담장"` (실패는 `--bad`, 개수를 직접 맞추기는 `--done 3`) → `done "이름"` 또는 `fail "이름" "까닭"`

## 3. 창에 나오는 말
| 표시 | 뜻 |
|---|---|
| 작업 중 (점이 깜빡임) | 돌고 있음. 3개째부터 남은 시간이 나옴. "하나가 오래 걸리는 중"이면 숫자는 그대로지만 CPU 를 쓰고 있음 |
| 멈춘 것 같음 | 프로세스는 있는데 60초(또는 가장 길던 간격의 3배) 동안 그대로이고 CPU 도 안 씀. 인터넷을 오래 기다리는 일이면 `stall=300` / `--stall 300` |
| 시작 기다리는 중 → 소식 없음 | Studio 작업을 등록만 하고 숫자가 안 옴 (5분 뒤 바뀜). print 의 이름이 등록한 이름과 같은지 본다 |
| 중간에 꺼짐 · 실패 | 프로세스가 죽음 · 오류를 알리고 끝남 (까닭이 나옴) |
| 덜 끝남 · 끝남 (실패 있음) | 오류 없이 끝났지만 총 개수에 모자람 · 일부가 실패함 |
| 완료 | 10분 뒤 사라짐. 문제 있게 끝난 줄은 30분 뒤, 같은 이름의 작업을 다시 돌리면 바로 사라짐 |

**Claude 줄**: 대화마다 한 줄이 저절로 나온다 — `.claude/settings.json` 의 훅이 `progress.py hook` 을 부름(출력이 없어 토큰 0). Claude 가 따로 할 일은 없다. Bash 의 설명(description)이 한국어일 때만 창에 나오니 한국어로 쓴다.

창 다루기: 끌어서 옮김 · — 간단히 · ✕ 닫기(작업은 계속 돎, 다음 작업이나 질문 때 다시 뜸) · 줄에 마우스를 올리면 나오는 ✕ 로 그 줄만 치움 · 휠로 넘김 · 오른쪽 클릭(또는 ⋯)으로 크기·색·알림 소리·언어·질문 가리기·창 끄기.
사용자가 말로 부탁하면 `python scripts/progress.py config 이름 값` (small on/off, size small/normal/large, theme dark/light/auto, sound off/fail/all, claude on/off, hide on/off, lang auto/ko/en), 끄기·켜기는 `off`·`on`.

## 4. 끝난 뒤, 이상할 때
- 결과는 명령의 출력으로 판단한다. 창에 실패·멈춤이 떴다고 하면 `python scripts/progress.py status` (지금 줄들), `history` (지난 작업과 걸린 시간).
- 창이 안 뜨거나 이상하면 `python scripts/progress.py doctor` — 파이썬·기록 폴더·창·Claude 연결·내부 오류를 점검하고 고칠 방법을 알려 준다. 창이 없어도 본 작업은 그대로 돈다. 한 번만 창 없이 돌리려면 환경 변수 `PROGRESS_WINDOW=0`.

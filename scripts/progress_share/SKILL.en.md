---
name: progress-bar
description: Progress window — shows "M of N done", percent, time left and the state (working, stuck, failed, done) of long jobs in a small always-on-top window. Use it on your own before running anything that handles many items or takes over 20 seconds (Python, Bash, blender -b, Roblox Studio execute_luau), and when the user asks "how far along is it", "what percent", "is it still working" or "it says stuck".
---

# Progress window

The tool is `{{DIR}}/progress.py` (nothing to install). The window opens by itself when a job starts, and **the running script raises the numbers itself** — attach it once at the start; never call a tool or wait just to look at the numbers.
Whatever happens on the progress side, the job's result, output and exit code stay the same.

## 1. Choose the unit and the name
- One item = something the user can count (one image, one building). If one item takes minutes, split it further.
- Pass a total only if you really counted it. Without it the window shows the number done and the current item, with no percent.
- Keep names short, unique among jobs running at the same time, and the same when you run a job again (the old failed row disappears and the last duration is shown).

## 2. Attach it

**Programs you will not edit** — just wrap them. Output such as `12/40` or `45%` is recognised automatically.
```
{{RUN}} run "Convert video" -- command args…
{{RUN}} run "Bake buildings" --total 8 --match "^BUILT (\S+)" -- {{BLENDER}} -b --factory-startup --python-exit-code 1 --python x.py
```
- Without such output use `--match REGEX`: one per matching line; the group is the current item.
- `blender -b` exits with 0 even when the script fails, so always pass `--python-exit-code 1`, and print with `flush=True`.

**Python (also inside Blender)**
```python
import sys; sys.path.insert(0, r"{{DIR}}")
from progress import track, Progress
for f in track(files, "Bake textures", os.path.basename):   # third = text for the current item (optional); total=N for generators
    ...
with Progress("Clean up town", total=24) as p:
    p.now("fence"); ...; p.step()                            # p.step(ok=False) for a failed item, p.set(done=3, total=30) to correct
```
Exceptions and killed processes show up as failures with the reason. `p` can be passed to threads and `multiprocessing.Pool`.

**Bash loops**
```
for f in *.png; do convert_it "$f"; echo "ok $f"; done | {{RUN}} pipe "Convert" --total 40 --match "^ok (.*)"
```
The pipe side cannot see the exit code of the loop; put `set -o pipefail;` in front if you need it.

**Roblox Studio `execute_luau`** — Luau cannot write files, but `print` reaches the Studio log at once, so numbers move during a single call. Register first, then print with the same name.
```
{{RUN}} studio "Plant trees" --total 300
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
		if i == total or os.clock() - last >= 0.1 then
			last = os.clock()
			print(`PGT|{name}|{i}|{total}|{it}`)
		end
	end
	print(`PGT|{name}|end`)
end
```
- No `|` in names, and always finish with `PGT|name|end`. Unregistered or repeated runs get a row at the first number; numbers printed while the window was closed are read later.
- Errors outside `track` and timeouts cannot be reported; close the row with `{{RUN}} fail "Plant trees" "reason"`.

**Work that needs several tool calls**: append to commands you run anyway.
`{{RUN}} start "Name" --total 5` → `add "Name" --now "fence"` (`--bad` for a failure, `--done 3` to set the count) → `done "Name"` or `fail "Name" "reason"`

## 3. What the window says
| Label | Meaning |
|---|---|
| Working | Running; time left appears from the third item. "One item is taking long" = no new number, but the CPU is busy |
| Looks stuck | Alive, but nothing for 60 s (or 3× the longest gap) and no CPU use. For long network waits use `stall=300` / `--stall 300` |
| Waiting to start → No signal | A Studio job was registered but no number has arrived (after 5 minutes). Check that the printed name matches |
| Exited early · Failed | The process died · it reported an error (with the reason) |
| Incomplete · Done with failures | Ended without an error but short of the total · some items failed |
| Done | Disappears after 10 minutes; problem rows after 30, or as soon as a job with the same name starts |

**Claude rows** appear by themselves, one per conversation: hooks in {{SET}} call `progress.py hook` (no output, no tokens).

The user can drag the window, use — (compact) and ✕ (close until the next job), dismiss one row with the ✕ shown on hover, scroll with the wheel, and right-click for size, theme, sound, language, privacy and off. If they ask you: `{{RUN}} config KEY VALUE` (small on/off, size small/normal/large, theme dark/light/auto, sound off/fail/all, claude on/off, hide on/off, lang auto/ko/en), or `off` / `on`.

## 4. Afterwards, and when something is wrong
- Judge the result by the command's output. If the user reports a failed or stuck row: `{{RUN}} status`, `history`.
- If the window does not open: `{{RUN}} doctor` checks everything and says how to fix it. Jobs run fine without the window; `PROGRESS_WINDOW=0` skips it once.

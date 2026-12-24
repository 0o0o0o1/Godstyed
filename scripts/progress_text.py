# 화면에 나오는 말. 새 언어는 아래 표에 열을 하나 더 넣으면 된다. {0} = 끼워 넣을 값.
import os

LANGS = ("ko", "en")
W = {
    "lang": ("ko", "en"),
    # 창
    "title": ("작업 진행", "Progress"),
    "n_run": ("{0}개 도는 중", "{0} running"),
    "more": ("그 밖에 {0}개 — 휠로 넘겨 보기", "{0} more — scroll to see"),
    "empty": ("도는 작업이 없어요", "Nothing is running"),
    # 상태
    "st_run": ("작업 중", "Working"), "st_wait": ("시작 기다리는 중", "Waiting to start"), "st_quiet": ("소식 없음", "No signal"),
    "st_stall": ("멈춘 것 같음", "Looks stuck"), "st_done": ("완료", "Done"), "st_part": ("덜 끝남", "Incomplete"),
    "st_part_bad": ("끝남 (실패 있음)", "Done with failures"), "st_fail": ("실패", "Failed"), "st_dead": ("중간에 꺼짐", "Exited early"),
    "st_cut": ("중단함", "Interrupted"), "st_ask": ("답을 기다리는 중", "Waiting for you"), "st_claude": ("Claude 일하는 중", "Claude is working"),
    "st_think": ("오래 생각하는 중", "Thinking for a while"), "st_answered": ("대답 끝", "Answered"), "st_err": ("오류로 멈춤", "Stopped by an error"),
    # 숫자
    "c_total": ("총 {0}개 중 {1}개 완료", "{1} of {0} done"), "c_open": ("{0}개 완료", "{0} done"), "c_tools": ("도구 {0}번", "{0} tool calls"),
    "c_over": ("{0}개 완료 (처음 센 {1}개보다 많음)", "{0} done (more than the {1} expected)"), "c_none": ("할 것이 없음", "Nothing to do"), "c_pct": ("{0}% 완료", "{0}% done"),
    "c_bad": ("실패 {0}개", "{0} failed"),
    # 자세한 줄
    "d_why": ("까닭: ", "Reason: "), "d_last": ("마지막: ", "Last: "), "d_now": ("지금: ", "Now: "),
    "d_moved": ("{0} 전에 움직임", "moved {0} ago"), "d_for": ("{0}째", "for {0}"), "d_took": ("{0} 걸림", "took {0}"), "d_same": ("{0}째 그대로", "no change for {0}"),
    "d_waited": ("{0}째 기다림", "waiting {0}"), "d_left": ("약 {0} 남음", "about {0} left"), "d_soon": ("곧 끝남", "almost done"),
    "d_slow": ("하나가 오래 걸리는 중 — 컴퓨터는 일하고 있음", "One item is taking long — the computer is still working"),
    "d_past": ("지난번엔 {0} 걸림", "took {0} last time"), "d_bg": ("뒤에서 {0}개 더 도는 중", "{0} still running in the background"),
    "d_quiet": ("등록만 되고 숫자가 한 번도 안 옴", "Registered, but no number has arrived"),
    "d_studio_gone": ("Roblox Studio 가 꺼짐", "Roblox Studio was closed"),
    "s": ("{0}초", "{0}s"), "ms": ("{0}분 {1}초", "{0}m {1}s"), "m": ("{0}분", "{0}m"), "hm": ("{0}시간 {1}분", "{0}h {1}m"), "dh": ("{0}일 {1}시간", "{0}d {1}h"),
    # 메뉴
    "m_hide": ("이 줄 치우기", "Dismiss this row"), "m_copy": ("까닭 복사", "Copy the reason"), "m_clear": ("끝난 줄 모두 치우기", "Dismiss finished rows"),
    "m_small": ("간단히 보기", "Compact view"), "m_size": ("크기", "Size"), "m_size_small": ("작게", "Small"), "m_size_normal": ("보통", "Normal"), "m_size_large": ("크게", "Large"),
    "m_theme": ("색", "Theme"), "m_theme_dark": ("어둡게", "Dark"), "m_theme_light": ("밝게", "Light"), "m_theme_auto": ("윈도우 설정대로", "Match Windows"),
    "m_sound": ("알림 소리", "Sound"), "m_sound_off": ("끔", "Off"), "m_sound_fail": ("실패했을 때만", "Only on failure"), "m_sound_all": ("끝날 때마다", "Whenever a job ends"),
    "m_claude": ("Claude 줄 보이기", "Show Claude rows"), "m_private": ("질문 내용 가리기", "Hide my prompts"),
    "m_lang": ("언어 (Language)", "Language (언어)"), "m_lang_auto": ("윈도우 설정대로", "Match Windows"), "m_lang_ko": ("한국어", "한국어"), "m_lang_en": ("English", "English"),
    "m_home": ("자리 처음으로", "Reset position"), "m_folder": ("기록 폴더 열기", "Open the data folder"),
    "m_off": ("창 끄기 (다시 켤 때까지 안 뜸)", "Turn off (stays off until you turn it on)"), "m_close": ("닫기", "Close"),
    # Claude 줄
    "thinking": ("생각하는 중", "Thinking"), "going_on": ("이어서 일하는 중", "Continuing"), "asking": ("질문 (내용 가림)", "Prompt (hidden)"), "helper": ("도우미", "Helper"),
    "please_answer": ("질문에 답해 주세요", "Please answer the question"), "please_allow": ("허락할지 골라 주세요", "Please allow or deny"), "api_error": ("서버 오류로 대답이 끊김", "The reply was cut off by a server error"),
    "t_run": ("명령 실행 중", "Running a command"), "t_edit": ("파일 고치는 중", "Editing"), "t_read": ("파일 읽는 중", "Reading"), "t_skill": ("스킬 읽는 중", "Reading a skill"),
    "t_agent": ("도우미에게 맡기는 중", "Handing off to a helper"), "t_web": ("웹에서 찾는 중", "Searching the web"), "t_studio": ("Studio 에서 작업 중", "Working in Studio"),
    "t_blender": ("Blender 에서 작업 중", "Working in Blender"), "t_screen": ("화면 보는 중", "Looking at the screen"), "t_browser": ("브라우저 보는 중", "Using the browser"), "t_tool": ("도구 쓰는 중", "Using a tool"),
    # 끝난 까닭
    "stopped_by_user": ("사용자가 멈춤", "Stopped by the user"), "left_early": ("중간에 그만둠", "Left early"), "exit_code": ("종료 코드 {0}", "exit code {0}"),
    "no_program": ("프로그램을 찾을 수 없음: {0}", "Program not found: {0}"), "bad_match": ("[진행 막대] --match 정규식이 잘못되어 개수 없이 돌립니다: {0}", "[progress] bad --match pattern, running without a count: {0}"),
    "no_job": ("[진행 막대] 진행 중인 작업이 없음: {0}", "[progress] no running job: {0}"), "need_cmd": ("-- 뒤에 돌릴 명령이 필요합니다", "put the command after --"),
    # 명령줄 도움말
    "h_all": ("진행 막대 — 긴 작업이 몇 개 중 몇 개 끝났는지 작은 창으로 보여 줍니다", "Progress — shows how far long jobs have got in a small window"),
    "h_run": ("명령을 감싸 돌리며 셈: run 이름 [--total N] [--match 정규식] -- 명령…", "wrap a command: run NAME [--total N] [--match REGEX] -- COMMAND…"),
    "h_pipe": ("파이프로 받은 줄을 셈: … | pipe 이름 --total N --match 정규식", "count piped lines: … | pipe NAME --total N --match REGEX"),
    "h_start": ("작업 시작 (숫자는 add 로)", "start a job (count with add)"), "h_studio": ("Roblox Studio 작업 시작 (숫자는 print 로)", "start a Roblox Studio job (count with print)"),
    "h_add": ("N개 끝남", "N more done"), "h_done": ("작업 끝", "job finished"), "h_fail": ("작업 실패", "job failed"), "h_status": ("작업마다 한 줄", "one line per job"),
    "h_history": ("지난 작업과 걸린 시간", "past jobs and how long they took"), "h_config": ("설정 보기·바꾸기", "show or change settings"),
    "h_doctor": ("잘 안 될 때 점검", "check the setup"), "h_demo": ("시험 삼아 여러 막대를 띄움", "show sample bars"),
    "h_open": ("창 띄우기", "open the window"), "h_close": ("창 닫기 (다음 작업 때 다시 뜸)", "close the window (it returns with the next job)"),
    "h_on": ("창 켜기", "turn the window on"), "h_off": ("창 끄기 (켤 때까지 안 뜸)", "turn the window off"),
    "w_open": ("창을 띄웠습니다.", "The window is open."), "w_cant": ("창을 띄우지 못했습니다. progress.py doctor 로 점검하세요.", "Could not open the window. Run progress.py doctor."),
    "w_closed": ("창을 닫았습니다.", "The window is closed."), "w_busy": ("창이 아직 안 닫혔습니다. 창의 ✕ 를 눌러 주세요.", "The window is still open. Press its ✕."),
    "no_history": ("지난 작업이 없습니다.", "No past jobs."),
    # 점검
    "ok": ("정상", "OK"), "warn": ("주의", "WARN"), "bad": ("고장", "BAD"),
    "x_ver": ("버전 {0}", "version {0}"), "x_win": ("윈도우에서만 창이 뜹니다", "The window only works on Windows"),
    "x_py": ("창을 띄울 파이썬: {0}", "Python for the window: {0}"),
    "x_nopy": ("창을 띄울 파이썬(tkinter 포함)이 없습니다 → python.org 에서 설치하고 \"Add python.exe to PATH\" 를 켜세요", "No Python with tkinter found → install from python.org and tick \"Add python.exe to PATH\""),
    "x_dir": ("기록 폴더: {0}", "Data folder: {0}"), "x_nodir": ("기록 폴더에 쓸 수 없습니다: {0}", "Cannot write to the data folder: {0}"),
    "x_miss": ("파일이 빠졌습니다: {0} → 다시 설치하세요", "Missing file: {0} → install again"),
    "x_off": ("창이 꺼져 있습니다 → progress.py on", "The window is turned off → progress.py on"),
    "x_env": ("환경 변수 PROGRESS_WINDOW=0 때문에 창이 안 뜹니다", "PROGRESS_WINDOW=0 keeps the window closed"),
    "x_win_on": ("창이 떠 있습니다 (버전 {0})", "The window is open (version {0})"), "x_win_old": ("창이 옛 버전입니다 → 창의 ✕ 를 누르면 다음 작업 때 새 창이 뜹니다", "An older window is open → press its ✕; the next job opens the new one"),
    "x_win_ok": ("창이 잘 뜹니다", "The window opens"), "x_win_bad": ("창이 뜨지 않습니다", "The window does not open"),
    "x_hook": ("Claude 연결: {0}", "Claude hooks: {0}"), "x_nohook": ("Claude 연결이 없습니다 (막대는 되고 Claude 줄만 안 나옴) → 설치.bat 을 다시 누르세요", "No Claude hooks (bars work, Claude rows do not) → run the installer again"),
    "x_hook2": ("Claude 연결이 두 군데 있어 창이 두 개 뜰 수 있습니다: {0}", "Hooks are set in two places, so two windows may open: {0}"),
    "x_hook_t": ("마지막 Claude 신호: {0} 전", "Last signal from Claude: {0} ago"), "x_err": ("최근 하루의 내부 오류 {0}건 — 마지막: {1}", "{0} internal errors in the last day — latest: {1}"), "x_noerr": ("내부 오류 없음", "No internal errors"),
}


def lang(want="auto"):
    if want in LANGS: return want
    try:
        import ctypes
        return "ko" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x12 else "en"
    except Exception:
        return "ko" if (os.environ.get("LANG") or "").startswith("ko") else "en"


def get(key, want="auto", *a):
    s = W[key][LANGS.index(lang(want))]
    return s.format(*a) if a else s

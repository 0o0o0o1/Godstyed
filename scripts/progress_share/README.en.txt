Progress {{VER}}
Shows what Claude Code is doing and how far long jobs have got, in a small always-on-top window.

You need
  - Windows 10 or 11 (the window does not open on macOS or Linux)
  - Claude Code 2.1.139 or later (the Code tab of the desktop app, or the terminal)
  - Python 3.11 or later from https://www.python.org/downloads/ - tick "Add python.exe to PATH" in the installer.

Install
  1. Extract the zip first.
  2. Double-click "설치.bat" (install). If Windows shows a blue warning, choose "More info" and then "Run anyway".
  3. Open a new Claude conversation and send anything. The window opens at the bottom right.
  To update, run the same file of the new version. Your settings are kept.

Use
  - Nothing to do: Claude attaches a bar to long jobs by itself. If it does not, say "show a progress bar for this".
  - Drag to move, - for the compact view, x to close (the job goes on). Hover a row and press its x to dismiss it. Scroll with the wheel.
  - Right-click for size, theme, sound, language, hiding your prompts and turning the window off.

Trouble?  Double-click "점검.bat" (check).
Uninstall: double-click "지우기.bat".

What changes on your PC
  - Files are added to .claude\skills\progress-bar in your user folder, and hooks to .claude\settings.json (a backup is kept).
  - The start of your prompts and the current action are written to your own PC for up to 7 days. Nothing is sent anywhere.

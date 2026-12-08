# 새 Claude 계정(또는 새 PC)에서 이 저장소 작업 환경을 맞추는 스크립트.
# 하는 일: 저장소의 docs/setup/memory/*.md (Claude 기억 메모) 를 이 계정의 기억 폴더로 복사.
# 스킬(.claude/skills)·Blender/Roblox MCP(.mcp.json)는 저장소에 있어서 따로 할 일 없음.
#
# 실행 (저장소 폴더에서):
#   powershell -ExecutionPolicy Bypass -File scripts\setup\new_account_setup.ps1
# 두 번째 계정을 CLAUDE_CONFIG_DIR 로 따로 쓰는 경우엔 같은 창에서 먼저
#   $env:CLAUDE_CONFIG_DIR="$HOME\.claude-account2"
# 를 해 두고 실행하면 그 계정 폴더로 복사된다.

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path

# Claude 설정 폴더 (CLAUDE_CONFIG_DIR 가 있으면 그쪽)
if ($env:CLAUDE_CONFIG_DIR) { $configDir = $env:CLAUDE_CONFIG_DIR } else { $configDir = Join-Path $HOME '.claude' }

# 프로젝트 폴더 이름: 경로의 ':' '\' '/' 를 '-' 로 (D:\god -> D--god)
$projKey = ($repo.TrimEnd('\') -replace '[:\\/]', '-')
$memDir = Join-Path $configDir "projects\$projKey\memory"
New-Item -ItemType Directory -Force $memDir | Out-Null

$src = Join-Path $repo 'docs\setup\memory'
$copied = 0; $skipped = 0
foreach ($f in Get-ChildItem $src -Filter *.md) {
    $dst = Join-Path $memDir $f.Name
    # 이미 있고 더 최근에 고친 파일이면 덮어쓰지 않음
    if ((Test-Path $dst) -and ((Get-Item $dst).LastWriteTime -gt $f.LastWriteTime)) {
        Write-Host "건너뜀 (이 계정 쪽이 더 최신): $($f.Name)"
        $skipped++
        continue
    }
    Copy-Item $f.FullName $dst -Force
    $copied++
}
Write-Host "기억 메모 복사 완료: $copied 개 복사, $skipped 개 건너뜀 -> $memDir"

# 필요한 프로그램 확인
foreach ($cmd in 'git', 'node', 'uvx') {
    if (Get-Command $cmd -ErrorAction SilentlyContinue) {
        $v = & $cmd --version 2>$null | Select-Object -First 1
        Write-Host "확인: $cmd $v"
    } else {
        Write-Host "없음: $cmd  (docs/setup/새계정_준비.md 참고해서 설치)"
    }
}

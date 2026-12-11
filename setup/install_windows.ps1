# AI 드라마 워크플로우 키트 — Windows 설치 스크립트
# Claude Code 가 setup/AUTO_SETUP.md 를 따라 실행한다. 사람이 직접 실행해도 된다:
#   powershell -ExecutionPolicy Bypass -File setup\install_windows.ps1
# 하는 일: winget 으로 프로그램 설치(이미 있으면 건너뜀) → Python 패키지 → VS Code 확장 → 결과 표
# 지우는 것 없음. 관리자 권한 창(UAC)이 뜨면 «예»를 눌러야 한다.

$ErrorActionPreference = "Continue"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$KitRoot = Split-Path -Parent $PSScriptRoot

function Refresh-Path {
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
                [System.Environment]::GetEnvironmentVariable("Path", "User")
}

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "[멈춤] winget 이 없습니다. Microsoft Store 에서 '앱 설치 관리자(App Installer)'를 설치한 뒤 다시 실행하세요." -ForegroundColor Red
    exit 1
}

# 이름 · winget ID · 설치 확인용 명령
$apps = @(
    @{ Name = "Git";          Id = "Git.Git";                      Cmd = "git" },
    @{ Name = "Python 3.12";  Id = "Python.Python.3.12";           Cmd = "py" },
    @{ Name = "Node.js LTS";  Id = "OpenJS.NodeJS.LTS";            Cmd = "node" },
    @{ Name = "VS Code";      Id = "Microsoft.VisualStudioCode";   Cmd = "code" },
    @{ Name = "FFmpeg";       Id = "Gyan.FFmpeg";                  Cmd = "ffmpeg" },
    @{ Name = "GitHub CLI";   Id = "GitHub.cli";                   Cmd = "gh" },
    @{ Name = "Blender";      Id = "BlenderFoundation.Blender";    Cmd = "" }
)

$result = @()
foreach ($a in $apps) {
    $has = $false
    if ($a.Cmd -ne "") { $has = [bool](Get-Command $a.Cmd -ErrorAction SilentlyContinue) }
    else { $has = [bool](Get-ChildItem "C:\Program Files\Blender Foundation" -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Select-Object -First 1) }
    if ($has) {
        Write-Host "[있음] $($a.Name)" -ForegroundColor Green
        $result += [pscustomobject]@{ 프로그램 = $a.Name; 결과 = "이미 있음" }
        continue
    }
    Write-Host "[설치] $($a.Name) ..." -ForegroundColor Cyan
    winget install --id $a.Id -e --source winget --accept-package-agreements --accept-source-agreements --silent
    Refresh-Path
    $result += [pscustomobject]@{ 프로그램 = $a.Name; 결과 = $(if ($LASTEXITCODE -eq 0) { "설치함" } else { "확인 필요(코드 $LASTEXITCODE)" }) }
}
Refresh-Path

# Python 찾기 — Microsoft Store 의 가짜 python 대신 py 런처로 3.12 를 쓴다
$py = $null
try { $py = (& py -3.12 -c "import sys; print(sys.executable)" 2>$null) } catch {}
if (-not $py) { try { $py = (& python -c "import sys; print(sys.executable)" 2>$null) } catch {} }
if ($py) {
    Write-Host "[Python] $py" -ForegroundColor Green
    & $py -m pip install --upgrade pip
    & $py -m pip install -r (Join-Path $PSScriptRoot "requirements.txt")
    $result += [pscustomobject]@{ 프로그램 = "Python 패키지(whisper 등)"; 결과 = $(if ($LASTEXITCODE -eq 0) { "설치함" } else { "확인 필요" }) }
} else {
    $result += [pscustomobject]@{ 프로그램 = "Python 패키지"; 결과 = "Python 을 못 찾음 — 새 터미널에서 다시 실행" }
}

# VS Code 확장 — Claude Code · Python · 한국어 화면
if (Get-Command code -ErrorAction SilentlyContinue) {
    foreach ($ext in @("anthropic.claude-code", "ms-python.python", "MS-CEINTL.vscode-language-pack-ko")) {
        code --install-extension $ext --force | Out-Null
    }
    $result += [pscustomobject]@{ 프로그램 = "VS Code 확장(Claude Code·Python·한국어)"; 결과 = "설치함" }
}

Write-Host ""
$result | Format-Table -AutoSize
Write-Host "다음: python setup\check_env.py 로 전체 확인" -ForegroundColor Yellow
Write-Host "※ 방금 설치한 프로그램이 '없음'으로 나오면 터미널(과 Claude Code)을 껐다 켜면 됩니다." -ForegroundColor Yellow

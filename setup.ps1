# Cai Skill Edit tren Windows 10/11 va tao thu muc lam viec. Chay lai an toan.
#   powershell -ExecutionPolicy Bypass -File setup.ps1 [-WS "D:\SkillEdit"]
param([string]$WS = "$env:USERPROFILE\Videos\SkillEdit")
$ErrorActionPreference = "Continue"
$SK = $PSScriptRoot
function Refresh-Path { $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User") }
function WG($id) { winget install --id $id -e --accept-source-agreements --accept-package-agreements; Refresh-Path }
Refresh-Path
Write-Host "== 1/5 winget"
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { Write-Host "Chua co winget -> cai 'App Installer' tu Microsoft Store roi chay lai."; exit 1 }
Write-Host "== 2/5 ffmpeg + Python 3.12 + Git"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { WG "Gyan.FFmpeg" }
$has312 = $false
try { if ((& py -3.12 -c "print(1)" 2>$null) -eq "1") { $has312 = $true } } catch {}
if (-not $has312) { WG "Python.Python.3.12" }
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { WG "Git.Git" }
Write-Host "== 3/5 Thu muc lam viec: $WS"
foreach ($d in "projects","assets\music","scripts") { New-Item -ItemType Directory -Force -Path (Join-Path $WS $d) | Out-Null }
Copy-Item "$SK\scripts\*" "$WS\scripts\" -Recurse -Force
Copy-Item "$SK\VERSION" "$WS\.skill_version" -Force
if (-not (Test-Path "$WS\CLAUDE.md")) {
  $t = Get-Content "$SK\templates\CLAUDE.md.tpl" -Raw -Encoding UTF8
  $t = $t.Replace("{{SK}}", $SK).Replace("{{PY}}", ".venv\Scripts\python").Replace("{{REVEAL}}", "explorer /select,<file>")
  [IO.File]::WriteAllText("$WS\CLAUDE.md", $t, (New-Object Text.UTF8Encoding $false))
}
Write-Host "== 4/5 Python (.venv): numpy scipy pillow faster-whisper"
Set-Location $WS
if (-not (Test-Path ".venv")) { py -3.12 -m venv .venv }
.\.venv\Scripts\python -m pip install -q --upgrade pip
.\.venv\Scripts\python -m pip install -q numpy scipy pillow faster-whisper
if ($LASTEXITCODE -ne 0) { Write-Host "pip loi - xem thong bao o tren"; exit 1 }
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) { .\.venv\Scripts\python -m pip install -q nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*" }
[Environment]::SetEnvironmentVariable("PYTHONUTF8", "1", "User"); $env:PYTHONUTF8 = "1"
Write-Host "== Nhac nen co giay phep (Mixkit)"
.\.venv\Scripts\python scripts\music.py --install
Write-Host "== 5/5 Kiem tra"
.\.venv\Scripts\python scripts\check_env.py
Write-Host ""
Write-Host "Tiep theo: hoi nguoi dung style (CAI-DAT.md buoc 6) -> style.json"
Write-Host "Chay thu: cd `"$WS`"; .\.venv\Scripts\python scripts\demo_project.py"
Write-Host "Mo Claude Code: cd `"$WS`"; claude"

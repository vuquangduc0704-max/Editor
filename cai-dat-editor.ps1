# ============================================================
#  CAI DAT CON AI DUNG VIDEO "EDITOR" (Windows 10/11)
#  - Claude Code + skill rough-cut + skill openmontage-video
#  Chay bang CAI-DAT-EDITOR.bat (bam dup), hoac:
#    powershell -ExecutionPolicy Bypass -File .\cai-dat-editor.ps1 [-CoBan] [-ThuMuc "D:\Editor"]
#  -CoBan  : chi cai phan cat ghep co ban (FFmpeg + Python), bo qua OpenMontage (Node, thu vien)
#  -ThuMuc : noi dat repo khi chay file nay rieng le (mac dinh Documents\Editor)
#  Chay lai nhieu lan khong sao: phan nao co roi thi bo qua hoac cap nhat.
# ============================================================
param(
    [switch]$CoBan,
    [string]$ThuMuc = (Join-Path $env:USERPROFILE "Documents\Editor")
)

$ErrorActionPreference = "Continue"
$RepoUrl   = "https://github.com/vuquangduc0704-max/Editor.git"
$ClaudeBin = Join-Path $env:USERPROFILE ".local\bin"
$script:SoLoi = 0

function Buoc($so, $ten) { Write-Host ""; Write-Host "== Buoc $so : $ten" -ForegroundColor Cyan }
function OK($msg)   { Write-Host "  OK   $msg" -ForegroundColor Green }
function Loi($msg)  { Write-Host "  LOI  $msg" -ForegroundColor Red; $script:SoLoi++ }
function Note($msg) { Write-Host "  ...  $msg" -ForegroundColor Yellow }

function Lam-Moi-Path {
    $m = [Environment]::GetEnvironmentVariable("Path", "Machine")
    $u = [Environment]::GetEnvironmentVariable("Path", "User")
    $env:Path = "$m;$u"
}

function Them-Vao-Path($dir) {
    if (-not (Test-Path $dir)) { return }
    $u = [Environment]::GetEnvironmentVariable("Path", "User")
    if ($u -notlike "*$dir*") {
        [Environment]::SetEnvironmentVariable("Path", "$u;$dir", "User")
    }
    if ($env:Path -notlike "*$dir*") { $env:Path = "$env:Path;$dir" }
}

function Cai-Winget($id, $ten) {
    Note "Dang cai $ten (winget $id)..."
    winget install --id $id -e --silent --accept-source-agreements --accept-package-agreements | Out-Host
    Lam-Moi-Path
}

# Tra ve duong dan python.exe >= 3.10 dung duoc (bo qua ban gia cua Microsoft Store)
function Tim-Python {
    $ungVien = @()
    $cmd = Get-Command python -ErrorAction SilentlyContinue
    if ($cmd -and $cmd.Source -notlike "*WindowsApps*") { $ungVien += $cmd.Source }
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($v in @("3.12", "3.11", "3.13", "3.10")) {
            $p = (& py "-$v" -c "import sys; print(sys.executable)" 2>$null)
            if ($LASTEXITCODE -eq 0 -and $p) { $ungVien += $p.Trim() }
        }
    }
    foreach ($d in @("Python312", "Python311", "Python313", "Python310")) {
        $ungVien += (Join-Path $env:LOCALAPPDATA "Programs\Python\$d\python.exe")
    }
    foreach ($p in $ungVien) {
        if (-not (Test-Path $p)) { continue }
        & $p -c "import sys; raise SystemExit(0 if sys.version_info[:2] >= (3,10) else 1)" 2>$null
        if ($LASTEXITCODE -eq 0) { return $p }
    }
    return $null
}

# ---------- 1. winget ----------
Buoc 1 "Kiem tra winget"
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Loi "May chua co winget. Mo Microsoft Store, cai 'App Installer' roi chay lai file nay."
    exit 1
}
OK "Co winget"

# ---------- 2. Git ----------
Buoc 2 "Git"
Lam-Moi-Path
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Cai-Winget "Git.Git" "Git" }
if (Get-Command git -ErrorAction SilentlyContinue) { OK (git --version) }
else { Loi "Cai Git khong thanh cong. Dong cua so, mo lai va chay lai file nay."; exit 1 }

# ---------- 3. Claude Code ----------
Buoc 3 "Claude Code"
$ClaudeExe = Join-Path $ClaudeBin "claude.exe"
if ((Test-Path $ClaudeExe) -or (Get-Command claude -ErrorAction SilentlyContinue)) {
    OK "Da co Claude Code"
} else {
    Note "Dang tai va cai Claude Code (doi 1-3 phut)..."
    powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://claude.ai/install.ps1 | iex"
}
Them-Vao-Path $ClaudeBin
if ((Test-Path $ClaudeExe) -or (Get-Command claude -ErrorAction SilentlyContinue)) { OK "Lenh 'claude' san sang" }
else { Loi "Chua cai duoc Claude Code. Xem https://claude.com/claude-code roi chay lai file nay." }

# ---------- 4. FFmpeg ----------
Buoc 4 "FFmpeg + FFprobe"
Lam-Moi-Path
if (-not ((Get-Command ffmpeg -ErrorAction SilentlyContinue) -and (Get-Command ffprobe -ErrorAction SilentlyContinue))) {
    Cai-Winget "Gyan.FFmpeg" "FFmpeg (ban full, co libx264)"
}
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
    $enc = (ffmpeg -hide_banner -encoders 2>$null | Select-String "libx264")
    if ($enc) { OK ((ffmpeg -version 2>$null | Select-Object -First 1)) }
    else { Loi "FFmpeg thieu libx264. Go: winget install Gyan.FFmpeg" }
} else { Loi "Chua co FFmpeg trong PATH. Dong cua so, mo lai va chay lai file nay." }

# ---------- 5. Python ----------
Buoc 5 "Python 3.10+"
$Py = Tim-Python
if (-not $Py) { Cai-Winget "Python.Python.3.12" "Python 3.12"; $Py = Tim-Python }
if ($Py) {
    Them-Vao-Path (Split-Path $Py)
    Them-Vao-Path (Join-Path (Split-Path $Py) "Scripts")
    OK ("Python: " + (& $Py --version) + "  ($Py)")
} else { Loi "Chua cai duoc Python 3.10+. Cai tu https://www.python.org (tich 'Add to PATH') roi chay lai." }

# ---------- 6. Ma nguon Editor ----------
Buoc 6 "Ma nguon Editor (GitHub vuquangduc0704-max/Editor)"
$DayLaRepo = Test-Path (Join-Path $PSScriptRoot ".claude\skills\rough-cut\rough_cut.py")
if ($DayLaRepo) {
    $Repo = $PSScriptRoot
    OK "Dung thu muc dang chua file cai dat: $Repo"
    if (Test-Path (Join-Path $Repo ".git")) {
        Note "Cap nhat ban moi nhat tu GitHub..."
        git -C $Repo -c core.longpaths=true pull --ff-only | Out-Host
    }
} else {
    $Repo = $ThuMuc
    if (Test-Path (Join-Path $Repo ".git")) {
        Note "Da co repo o $Repo, dang cap nhat..."
        git -C $Repo -c core.longpaths=true pull --ff-only | Out-Host
    } else {
        Note "Dang tai repo ve $Repo (co the mat vai phut)..."
        git -c core.longpaths=true clone $RepoUrl $Repo | Out-Host
    }
}
if (Test-Path (Join-Path $Repo ".claude\skills\rough-cut\rough_cut.py")) { OK "Ma nguon o: $Repo" }
else { Loi "Khong tai duoc repo. Kiem tra mang / quyen truy cap $RepoUrl"; exit 1 }
git config --global core.longpaths true 2>$null
foreach ($d in @("input", "output")) { New-Item -ItemType Directory -Force (Join-Path $Repo $d) | Out-Null }
OK "Da tao thu muc input\ (bo video vao day) va output\ (ban xuat)"

# ---------- 6b. Goi bi mat (so giao thuc, tri nho Claude, API key) ----------
$Goi = Join-Path $Repo "bi-mat\ca-nhan.enc"
if (Test-Path $Goi) {
    Buoc "6b" "Goi bi mat ca nhan (ma hoa)"
    $tl = Read-Host "  Mo goi bi mat (so giao thuc, tri nho Claude, API key)? (Y/N)"
    if ($tl -match '^[Yy]') {
        $moDuoc = $false
        for ($i = 1; $i -le 3 -and -not $moDuoc; $i++) {
            powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Repo "bi-mat.ps1") -MoRa -Repo $Repo
            $moDuoc = ($LASTEXITCODE -eq 0)
            if (-not $moDuoc -and $i -lt 3) { Note "Chua mo duoc, thu lai ($i/3)..." }
        }
        if ($moDuoc) { OK "Da mo goi bi mat" } else { Loi "Khong mo duoc goi bi mat. Chay lai MO-GOI-BI-MAT.bat sau." }
    } else { Note "Bo qua. Muon mo sau: bam dup MO-GOI-BI-MAT.bat" }
}

# ---------- 7. OpenMontage ----------
$OM = Join-Path $Repo "OpenMontage"
if ($CoBan) {
    Buoc 7 "OpenMontage"
    Note "Bo qua (-CoBan). Chay lai khong co -CoBan khi can dung day du OpenMontage."
} else {
    Buoc 7 "Node.js (cho Remotion / HyperFrames cua OpenMontage)"
    Lam-Moi-Path
    if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Cai-Winget "OpenJS.NodeJS.LTS" "Node.js LTS" }
    Them-Vao-Path (Join-Path $env:ProgramFiles "nodejs")
    if (Get-Command node -ErrorAction SilentlyContinue) { OK ("Node " + (node --version)) }
    else { Loi "Chua cai duoc Node.js. Cai tu https://nodejs.org roi chay lai." }

    Buoc 8 "Thu vien Python cua OpenMontage (.venv)"
    $Venv = Join-Path $OM ".venv\Scripts\python.exe"
    if ($Py -and -not (Test-Path $Venv)) {
        Note "Tao moi truong ao OpenMontage\.venv..."
        & $Py -m venv (Join-Path $OM ".venv")
    }
    if (Test-Path $Venv) {
        & $Venv -m pip install --upgrade pip -q | Out-Host
        Note "Cai requirements.txt (vai phut)..."
        & $Venv -m pip install -r (Join-Path $OM "requirements.txt") | Out-Host
        if ($LASTEXITCODE -eq 0) { OK "Da cai thu vien OpenMontage" } else { Loi "pip install requirements.txt bi loi (xem tren)" }
        Note "Cai giong doc offline Piper (khong bat buoc)..."
        & $Venv -m pip install piper-tts -q 2>$null | Out-Host
        if ($LASTEXITCODE -eq 0) { OK "Co Piper TTS" } else { Note "Bo qua Piper (se dung TTS qua dich vu)" }
        $SkReq = Join-Path $Repo ".claude\skills\requirements.txt"
        if (Test-Path $SkReq) {
            Note "Cai thu vien chung cua cac skill (mau, 3D, chu dong, am thanh, ban do, phim drama)..."
            & $Venv -m pip install -r $SkReq -q | Out-Host
            if ($LASTEXITCODE -eq 0) { OK "Da cai thu vien cac skill" } else { Loi "pip install thu vien skill bi loi (xem tren)" }
        }
        Note "Cai bo loc tap am giong MC (DeepFilterNet, ~27 MB)..."
        & $Venv (Join-Path $Repo ".claude\skills\am-thanh-mc\scripts\giong_mc.py") --install | Out-Host
        if ($LASTEXITCODE -eq 0) { OK "Co bo loc tap am giong" } else { Note "Chua tai duoc, skill am-thanh-mc se tu tai lai khi dung" }
    } else { Loi "Khong tao duoc OpenMontage\.venv" }

    Buoc 8b "Blender 4.5 LTS portable (video-giai-thich kieu B - hoat hinh 3D)"
    $BlRoot = Join-Path $env:LOCALAPPDATA "video-giai-thich"
    $BlExe = Get-ChildItem $BlRoot -Filter blender.exe -Recurse -Depth 2 -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($BlExe) { OK ("Da co Blender: " + $BlExe.FullName) }
    else {
        try {
            New-Item -ItemType Directory -Force $BlRoot | Out-Null
            $BlUrl = "https://download.blender.org/release/Blender4.5/"
            $ProgressPreference = 'SilentlyContinue'
            $ls = Invoke-WebRequest $BlUrl -UseBasicParsing -TimeoutSec 60
            $zip = $ls.Links.href | Where-Object { $_ -match '^blender-4\.5\.(\d+)-windows-x64\.zip$' } |
                Sort-Object { [int]([regex]::Match($_, '4\.5\.(\d+)').Groups[1].Value) } | Select-Object -Last 1
            $ver = [regex]::Match($zip, '4\.5\.\d+').Value
            Note "Tai $zip (~400 MB)..."
            $zp = Join-Path $BlRoot $zip
            Invoke-WebRequest ($BlUrl + $zip) -OutFile $zp -UseBasicParsing -TimeoutSec 3600
            $shaTxt = (Invoke-WebRequest ($BlUrl + "blender-$ver.sha256") -UseBasicParsing -TimeoutSec 60).Content
            if ($shaTxt -is [byte[]]) { $shaTxt = [Text.Encoding]::UTF8.GetString($shaTxt) }
            $h = (Get-FileHash $zp -Algorithm SHA256).Hash.ToLower()
            if ($shaTxt -match "$h\s+$([regex]::Escape($zip))") {
                Expand-Archive $zp -DestinationPath $BlRoot -Force; Remove-Item $zp
                OK "Da cai Blender $ver tai $BlRoot"
            } else { Remove-Item $zp; Loi "Blender tai ve sai ma SHA-256 - da xoa, chay lai sau" }
        } catch { Loi ("Khong tai duoc Blender: " + $_.Exception.Message) }
    }

    Buoc 9 "Remotion composer (npm install)"
    $Rc = Join-Path $OM "remotion-composer"
    if ((Get-Command npm -ErrorAction SilentlyContinue) -and (Test-Path (Join-Path $Rc "package.json"))) {
        Push-Location $Rc
        npm install --no-audit --no-fund | Out-Host
        $npmOk = ($LASTEXITCODE -eq 0)
        Pop-Location
        if ($npmOk) { OK "Da cai Remotion composer" } else { Loi "npm install bi loi (xem tren)" }
    } else { Loi "Thieu npm hoac remotion-composer\package.json" }

    Buoc 9b "Phim drama kieu nguoi AI giong that (khong bat buoc)"
    Note "Phim drama kieu HOAT HINH dung duoc ngay, khong can phan nay."
    $tl = Read-Host "  Tai them ~36 GB model cho kieu nguoi AI giong that? Can card NVIDIA 8 GB+ (Y/N, Enter = khong)"
    if ($tl -match '^[Yy]') {
        & $Py (Join-Path $Repo ".claude\skills\drama-editor\scripts\drama.py") setup | Out-Host
        if ($LASTEXITCODE -eq 0) { OK "Da cai model phim AI" } else { Loi "Cai model phim AI bi loi. Chay lai sau: drama.py setup" }
    } else { Note "Bo qua. Muon cai sau: python .claude\skills\drama-editor\scripts\drama.py setup" }

    Buoc 10 "File khoa API (.env)"
    $EnvFile = Join-Path $OM ".env"
    if (-not (Test-Path $EnvFile)) {
        Copy-Item (Join-Path $OM ".env.example") $EnvFile
        Note "Da tao OpenMontage\.env tu mau. Mo file nay dien API key cua anh (FAL_KEY, OPENAI_API_KEY...) neu dung tao anh/video AI."
    } else { OK "Da co OpenMontage\.env (giu nguyen, khong ghi de)" }
}

# ---------- Kiem tra cuoi ----------
Buoc "cuoi" "Kiem tra"
if ($Py) {
    & $Py (Join-Path $Repo ".claude\skills\rough-cut\rough_cut.py") --help *> $null
    if ($LASTEXITCODE -eq 0) { OK "Skill rough-cut chay duoc" } else { Loi "rough_cut.py chua chay duoc" }
}
if (-not $CoBan -and (Test-Path (Join-Path $OM ".venv\Scripts\python.exe"))) {
    & (Join-Path $OM ".venv\Scripts\python.exe") -c "import numpy, scipy, cv2, PIL, shapely, skia, edge_tts, faster_whisper"
    if ($LASTEXITCODE -eq 0) { OK "Du thu vien cho cac skill" } else { Loi "Con thieu thu vien skill (xem tren), chay lai file nay" }
    Push-Location $OM
    & (Join-Path $OM ".venv\Scripts\python.exe") -c "from tools.tool_registry import registry; registry.discover(); print('OpenMontage: nap', len(registry.provider_menu()), 'nhom cong cu')"
    if ($LASTEXITCODE -eq 0) { OK "OpenMontage nap duoc" } else { Loi "OpenMontage chua nap duoc (xem tren)" }
    Pop-Location
}

Write-Host ""
if ($script:SoLoi -eq 0) {
    Write-Host "================  XONG  ================" -ForegroundColor Green
} else {
    Write-Host "======  XONG, CON $($script:SoLoi) LOI (chu do o tren)  ======" -ForegroundColor Red
}
Write-Host "Mo PowerShell MOI roi dan:" -ForegroundColor Cyan
Write-Host "   cd `"$Repo`"; claude" -ForegroundColor White
Write-Host "Lan dau: dang nhap tai khoan Claude, chon 'Yes, I trust this folder'."
Write-Host "Dung: go / de xem het skill (/rough-cut, /color-grading, /3d-product, /drama-editor...), vi du:"
Write-Host "   /rough-cut dung clip trong input thanh ban doc 9:16"

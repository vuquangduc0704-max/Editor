# ============================================================
#  GOI BI MAT CA NHAN (ma hoa AES-256 bang mat khau)
#  - So giao thuc Claude (CLAUDE.md, giao-thuc-anh-em.md), tri nho Claude, API key OpenMontage\.env
#  - File ma hoa: bi-mat\ca-nhan.enc (an toan khi day len repo cong khai NEU mat khau manh)
#  May cu  : DONG-GOI-BI-MAT.bat   (hoac: bi-mat.ps1 -DongGoi)
#  May moi : MO-GOI-BI-MAT.bat     (hoac: bi-mat.ps1 -MoRa)   - CAI-DAT-EDITOR.bat cung tu hoi
#  Mat khau KHONG luu o dau ca: quen mat khau = khong mo duoc.
# ============================================================
param(
    [switch]$DongGoi,
    [switch]$MoRa,
    [string]$MatKhau,                                   # chi de thu nghiem; binh thuong de trong de go an
    [string]$NhaClaude = (Join-Path $env:USERPROFILE ".claude"),
    [string]$Repo = $PSScriptRoot
)
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Security
Add-Type -AssemblyName System.IO.Compression.FileSystem

$GoiFile = Join-Path $Repo "bi-mat\ca-nhan.enc"
$Magic   = [Text.Encoding]::ASCII.GetBytes("AUTO365-BIMAT-1")
$VongLap = 300000

function Khoa-Tu-Mat-Khau([string]$mk, [byte[]]$salt) {
    $kdf = New-Object Security.Cryptography.Rfc2898DeriveBytes($mk, $salt, $VongLap, [Security.Cryptography.HashAlgorithmName]::SHA256)
    $b = $kdf.GetBytes(64)
    return @(, $b)
}

function Lay-Mat-Khau([bool]$hoiLai) {
    if ($MatKhau) { return $MatKhau }
    $s1 = Read-Host "Nhap mat khau goi bi mat" -AsSecureString
    $mk = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s1))
    if ($hoiLai) {
        if ($mk.Length -lt 10) { throw "Mat khau qua ngan: can it nhat 10 ky tu (nen dung cau dai, co so va ky tu dac biet)." }
        $s2 = Read-Host "Nhap lai mat khau" -AsSecureString
        $mk2 = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s2))
        if ($mk -ne $mk2) { throw "Hai lan nhap mat khau khong khop." }
    }
    return $mk
}

# Ten thu muc tri nho Claude theo duong dan: C:\Users\an -> C--Users-an
function Khoa-Du-An([string]$p) { return ($p.TrimEnd('\') -replace '[^A-Za-z0-9]', '-') }

function Ma-Hoa([byte[]]$du, [string]$mk) {
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    $salt = New-Object byte[] 16; $rng.GetBytes($salt)
    $iv = New-Object byte[] 16; $rng.GetBytes($iv)
    $k = Khoa-Tu-Mat-Khau $mk $salt
    $aes = [Security.Cryptography.Aes]::Create()
    $aes.Key = [byte[]]$k[0..31]; $aes.IV = $iv
    $ct = $aes.CreateEncryptor().TransformFinalBlock($du, 0, $du.Length)
    $h = New-Object Security.Cryptography.HMACSHA256 (, [byte[]]$k[32..63])
    $mac = $h.ComputeHash([byte[]]($salt + $iv + $ct))
    return [byte[]]($Magic + $salt + $iv + $mac + $ct)
}

function Giai-Ma([byte[]]$all, [string]$mk) {
    $n = $Magic.Length
    if ($all.Length -lt $n + 80 -or [Text.Encoding]::ASCII.GetString($all, 0, $n) -ne "AUTO365-BIMAT-1") { throw "File goi bi mat hong hoac khong dung dinh dang." }
    $salt = $all[$n..($n + 15)]; $iv = $all[($n + 16)..($n + 31)]; $mac = $all[($n + 32)..($n + 63)]
    $ct = [byte[]]$all[($n + 64)..($all.Length - 1)]
    $k = Khoa-Tu-Mat-Khau $mk ([byte[]]$salt)
    $h = New-Object Security.Cryptography.HMACSHA256 (, [byte[]]$k[32..63])
    $mac2 = $h.ComputeHash([byte[]]($salt + $iv + $ct))
    if ([Convert]::ToBase64String($mac2) -ne [Convert]::ToBase64String([byte[]]$mac)) { throw "Sai mat khau (hoac file bi sua)." }
    $aes = [Security.Cryptography.Aes]::Create()
    $aes.Key = [byte[]]$k[0..31]; $aes.IV = [byte[]]$iv
    return $aes.CreateDecryptor().TransformFinalBlock($ct, 0, $ct.Length)
}

if ($DongGoi) {
    $tam = Join-Path ([IO.Path]::GetTempPath()) ("bimat_" + [guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Force "$tam\claude" | Out-Null
    $co = @()
    foreach ($f in @("CLAUDE.md", "giao-thuc-anh-em.md")) {
        $p = Join-Path $NhaClaude $f
        if (Test-Path $p) { Copy-Item $p "$tam\claude\$f"; $co += $f }
    }
    $mem = Join-Path $NhaClaude ("projects\" + (Khoa-Du-An $env:USERPROFILE) + "\memory")
    if (Test-Path $mem) { Copy-Item $mem "$tam\claude\memory" -Recurse; $co += "memory\ (" + (Get-ChildItem $mem -File).Count + " file)" }
    $envOM = Join-Path $Repo "OpenMontage\.env"
    if (Test-Path $envOM) { New-Item -ItemType Directory -Force "$tam\env" | Out-Null; Copy-Item $envOM "$tam\env\OpenMontage.env"; $co += "OpenMontage\.env (API key)" }
    else { Write-Host "  (Chua co OpenMontage\.env tren may nay -> chua co API key nao de dong goi)" -ForegroundColor Yellow }
    if ($co.Count -eq 0) { throw "Khong tim thay gi de dong goi." }

    $zip = "$tam.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($tam, $zip)
    $mk = Lay-Mat-Khau $true
    $enc = Ma-Hoa ([IO.File]::ReadAllBytes($zip)) $mk
    New-Item -ItemType Directory -Force (Split-Path $GoiFile) | Out-Null
    [IO.File]::WriteAllBytes($GoiFile, $enc)
    Remove-Item $tam -Recurse -Force; Remove-Item $zip -Force
    Write-Host "Da dong goi + ma hoa: $GoiFile" -ForegroundColor Green
    $co | ForEach-Object { Write-Host "   - $_" }
    exit 0
}

if ($MoRa) {
    if (-not (Test-Path $GoiFile)) { throw "Khong co $GoiFile" }
    $mk = Lay-Mat-Khau $false
    $zipBytes = Giai-Ma ([IO.File]::ReadAllBytes($GoiFile)) $mk
    $tam = Join-Path ([IO.Path]::GetTempPath()) ("bimat_" + [guid]::NewGuid().ToString("N"))
    [IO.File]::WriteAllBytes("$tam.zip", $zipBytes)
    [IO.Compression.ZipFile]::ExtractToDirectory("$tam.zip", $tam)
    $stamp = Get-Date -Format "yyyyMMdd-HHmmss"

    function Dat-File($nguon, $dich) {
        New-Item -ItemType Directory -Force (Split-Path $dich) | Out-Null
        if (Test-Path $dich) {
            if ((Get-FileHash $nguon).Hash -eq (Get-FileHash $dich).Hash) { return }
            Copy-Item $dich "$dich.bak-$stamp"
        }
        Copy-Item $nguon $dich -Force
    }

    New-Item -ItemType Directory -Force $NhaClaude | Out-Null
    foreach ($f in @("CLAUDE.md", "giao-thuc-anh-em.md")) {
        if (Test-Path "$tam\claude\$f") { Dat-File "$tam\claude\$f" (Join-Path $NhaClaude $f); Write-Host "  OK   $f -> $NhaClaude" -ForegroundColor Green }
    }
    if (Test-Path "$tam\claude\memory") {
        # Tri nho Claude gan voi thu muc mo Claude: dat cho ca thu muc nguoi dung va thu muc Editor
        foreach ($goc in @($env:USERPROFILE, $Repo) | Select-Object -Unique) {
            $dich = Join-Path $NhaClaude ("projects\" + (Khoa-Du-An $goc) + "\memory")
            Get-ChildItem "$tam\claude\memory" -File | ForEach-Object { Dat-File $_.FullName (Join-Path $dich $_.Name) }
            Write-Host "  OK   tri nho -> $dich" -ForegroundColor Green
        }
    }
    if (Test-Path "$tam\env\OpenMontage.env") {
        Dat-File "$tam\env\OpenMontage.env" (Join-Path $Repo "OpenMontage\.env")
        Write-Host "  OK   API key -> OpenMontage\.env" -ForegroundColor Green
    }
    Remove-Item $tam -Recurse -Force; Remove-Item "$tam.zip" -Force
    Write-Host "Da mo goi bi mat. File cu (neu khac) duoc giu ban sao .bak-$stamp" -ForegroundColor Green
    exit 0
}

Write-Host "Dung: bi-mat.ps1 -DongGoi   (may cu)   |   bi-mat.ps1 -MoRa   (may moi)"

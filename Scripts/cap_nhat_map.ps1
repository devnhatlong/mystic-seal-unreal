# Cap nhat map trong Unreal sau khi sua va LUU map trong Blender. Hay dong Unreal truoc khi chay.
#   .\cap_nhat_map.ps1               lam het: xuat tu Blender, nhap vao Unreal, dung lai den, suong, va cham
#   .\cap_nhat_map.ps1 -BoQuaXuat    bo qua buoc xuat hinh tu Blender (khi file .glb da moi)
#   .\cap_nhat_map.ps1 -ChiDungCanh  chi dung lai den, bau troi, suong, va cham (doc lai den tu Blender)
# Truoc khi sua, thu muc Content\SealPath duoc sao luu vao Saved\Backup; neu co buoc loi hoac ban bam Ctrl+C thi tu dong tra lai ban cu.
param([switch]$BoQuaXuat, [switch]$ChiDungCanh)
$ErrorActionPreference = 'Stop'
$du = Split-Path $PSScriptRoot -Parent
$goc = Join-Path (Split-Path $du -Parent) 'mystic-seal'
$bl = Join-Path $goc 'blender'
$blender = 'D:\Blender Foundation\Blender 5.2\blender.exe'
$ue = (Get-ItemProperty 'HKLM:\SOFTWARE\EpicGames\Unreal Engine\5.8' -ErrorAction SilentlyContinue).InstalledDirectory
if (-not $ue) { $ue = 'E:\UnrealEngine\UE_5.8' }
$cmd = Join-Path $ue 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
foreach ($f in $blender, $cmd, "$bl\seal_path.blend") { if (-not (Test-Path $f)) { throw "Khong thay file: $f" } }
New-Item -ItemType Directory -Force "$du\Saved\Logs", "$du\Saved\Backup" | Out-Null
try { $khoa = [IO.File]::Open("$du\Saved\cap_nhat.khoa", 'OpenOrCreate', 'ReadWrite', 'None') } catch { throw 'Lenh cap nhat dang chay o cua so khac.' }
function Test-UnrealDong { if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw 'Unreal dang mo. Hay luu va dong Unreal roi chay lai.' } }
Test-UnrealDong

function Invoke-Buoc($ten, $exe, $thamSo, $dau) {
    Write-Host "== $ten"
    $t = Get-Date
    $ra = Join-Path $du ("Saved\Logs\cap_nhat_" + ($ten -replace '[^A-Za-z]', '') + '.txt')
    $p = Start-Process -FilePath $exe -ArgumentList $thamSo -NoNewWindow -Wait -PassThru -RedirectStandardOutput $ra -RedirectStandardError "$ra.loi"
    Select-String -Path $ra -Pattern $dau | Where-Object { $_.Line -notmatch 'LogInit' } | ForEach-Object { '   ' + ($_.Line -replace '^.*?(MS |LAY |BLOCK |EXPORT |WALK |XUAT |LogPython: Error)', '$1') }
    if ($p.ExitCode -ne 0 -or (Select-String -Path $ra -Pattern 'LogPython: Error|Traceback' -Quiet)) { throw "Buoc '$ten' bi loi. Xem file: $ra" }
    '   xong sau {0:n0} giay' -f ((Get-Date) - $t).TotalSeconds
}
function Invoke-Blender($ten, $script, $them, $dau) {
    Invoke-Buoc $ten $blender (@('-b', '--factory-startup', "`"$bl\seal_path.blend`"", '--python-exit-code', '1', '--python', "`"$script`"") + $them) $dau
}
function Invoke-Unreal($ten, $script) {
    Invoke-Buoc $ten $cmd @("`"$du\MysticSealUE.uproject`"", '-run=pythonscript', "-script=`"$($PSScriptRoot -replace '\\','/')/$script`"", '-unattended', '-nosplash', '-nosound', '-nullrhi', '-stdout') 'LogPython: Warning: MS |LogPython: Error'
}
function Copy-ThuMuc($tu, $den) {
    robocopy $tu $den /MIR /R:2 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Khong chep duoc $tu sang $den" }
    $global:LASTEXITCODE = 0
}

Write-Host ('Dung ban seal_path.blend luu luc {0:HH:mm dd/MM}. Neu vua sua ma chua luu (Ctrl+S) thi phan sua se khong co.' -f (Get-Item "$bl\seal_path.blend").LastWriteTime)
if (-not $ChiDungCanh -and -not $BoQuaXuat) {
    Invoke-Blender 'Xuat tuong chan' "$bl\seal_path\export_game.py" @('--', '--tuong') '^(BLOCK|EXPORT|WALK)'
    Invoke-Blender 'Xuat hinh map' "$PSScriptRoot\xuat_glb.py" @() '^XUAT'
}
Invoke-Blender 'Lay den va bau troi' "$PSScriptRoot\lay_tu_blender.py" @('--', "`"$PSScriptRoot\du_lieu`"") '^LAY'

$noiDung = "$du\Content\SealPath"
$kho = "$du\Saved\Backup"
$danhDau = "$kho\DANG_CAP_NHAT.txt"
$loai = if ($ChiDungCanh) { 'DungCanh' } else { 'SealPath' }
$luu = $null
Test-UnrealDong
if (Test-Path $danhDau) {
    # lan truoc bi tat ngang (dong cua so, mat dien): lay lai nhung file bi thieu, khong de len file dang co
    $cuTruoc = (Get-Content $danhDau -TotalCount 1).Trim()
    if (Test-Path $cuTruoc) {
        Write-Host "Lan cap nhat truoc bi ngat giua chung: lay lai file thieu tu $cuTruoc"
        robocopy $cuTruoc $noiDung /E /XC /XN /XO /R:2 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "Khong chep duoc $cuTruoc sang $noiDung" }
        $global:LASTEXITCODE = 0
    }
}
if (Test-Path $noiDung) {
    $luu = "$kho\${loai}_" + (Get-Date -Format 'yyyyMMdd_HHmmss')
    Write-Host "DUNG MO UNREAL cho toi khi thay chu XONG: mo giua chung thi co hien thanh tam trang, da hien o ca ro, va lan cap nhat nay bi loi."
    Write-Host "== Sao luu ban dang co: $luu"
    Copy-ThuMuc $noiDung "$luu.dang_chep"
    for ($i = 1; ; $i++) {      # vua chep xong, chuong trinh diet virus hoac VS Code co the con dang doc thu muc nay: doi roi thu lai
        try { Rename-Item "$luu.dang_chep" $luu -ErrorAction Stop; break } catch { if ($i -ge 20) { throw "Khong doi ten duoc ban sao luu $luu.dang_chep: $($_.Exception.Message)" }; Start-Sleep 1 }
    }
    Set-Content $danhDau $luu -Encoding utf8
}
$dat = $false
try {
    if (-not $ChiDungCanh) { Invoke-Unreal 'Nhap map' 'nhap_map.py' }
    Invoke-Unreal 'Dung canh' 'dung_canh.py'
    $dat = $true
} finally {
    # chay ca khi bam Ctrl+C
    if ($luu -and -not $dat) {
        Start-Sleep 1
        try {
            Copy-ThuMuc $luu $noiDung
            Remove-Item $danhDau
            [Console]::WriteLine('DUNG GIUA CHUNG: da tra lai ban truoc khi cap nhat.')
        } catch { [Console]::WriteLine("CHUA tra lai duoc ban cu. Hay dong Unreal roi chep $luu de len $noiDung") }
    } elseif ($luu) { Remove-Item $danhDau }
}
foreach ($l in 'SealPath', 'DungCanh') {
    Get-ChildItem $kho -Directory | Where-Object { $_.Name -match "^${l}_\d{8}_\d{6}$" } | Sort-Object Name -Descending | Select-Object -Skip 3 | Remove-Item -Recurse -Force
}
Get-ChildItem $kho -Directory -Filter '*.dang_chep' | Remove-Item -Recurse -Force      # ban chep do cua lan bi ngat truoc
Write-Host 'XONG. Mo MysticSealUE.uproject de xem.'

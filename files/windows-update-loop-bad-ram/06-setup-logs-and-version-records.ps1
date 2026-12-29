# Run in Terminal (Admin). Reads only, copies the setup logs to C:\SetupLogs3 and writes
# a report to C:\setup-logs3.txt. Many records show bad=True on a healthy PC too.
$win = 'C:\Windows'
$bt = 'C:\$WINDOWS.~BT\Sources'
$out = 'C:\setup-logs3.txt'
$keep = 'C:\SetupLogs3'
New-Item -ItemType Directory -Force $keep | Out-Null
# keep a full copy, because Windows Update can wipe the originals
foreach ($d in 'Panther','Rollback') { if (Test-Path -LiteralPath "$bt\$d") { Copy-Item -LiteralPath "$bt\$d" $keep -Recurse -Force -ErrorAction SilentlyContinue } }
$r = @()
foreach ($f in "$bt\Panther\setuperr.log", "$bt\Rollback\setuperr.log", "$bt\Panther\setupact.log", "$bt\Rollback\setupact.log", "$win\Logs\MoSetup\BlueBox.log", "$win\Logs\SetupDiag\SetupDiagResults.xml") {
    $r += "===== $f"
    if (Test-Path -LiteralPath $f) { $r += Get-Content -LiteralPath $f -Tail 150 } else { $r += 'not found' }
}
$since = (Get-Date).AddHours(-3)
$r += '===== crashes'
$r += Get-WinEvent -FilterHashtable @{LogName='Application'; Id=1000; StartTime=$since} -ErrorAction SilentlyContinue | Where-Object Message -match 'setup|TiWorker|TrustedInstaller|dism' | Format-List TimeCreated,Message | Out-String
$r += '===== disk errors'
$r += Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='disk','stornvme','Ntfs','Microsoft-Windows-Ntfs'; Level=1,2,3; StartTime=$since} -ErrorAction SilentlyContinue | Format-List TimeCreated,Id,Message | Out-String
$r += '===== version records'
$root = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\SideBySide\Winners'
$n = 0
foreach ($fam in Get-ChildItem $root) {
    foreach ($k in Get-ChildItem $fam.PSPath) {
        $n++
        $def = $k.GetValue('')
        $names = @($k.GetValueNames() | Where-Object { $_ })
        $bad = (-not $def) -or ($names -notcontains $def)
        if ($bad -or $fam.PSChildName -match 'windows-frameworkudk_|windows-rasapi_') {
            $r += "bad=$bad  $($fam.PSChildName)\$($k.PSChildName)  default=[$def]"
            foreach ($v in $names) { $r += "    $v = $($k.GetValueKind($v)) $(@($k.GetValue($v)) -join ',')" }
        }
    }
}
$r += "$n records checked"
$r += '===== manifests with a damaged start'
$m = 0
foreach ($f in [IO.Directory]::EnumerateFiles("$win\WinSxS\Manifests")) {
    $m++
    $b = New-Object byte[] 4
    try { $s = [IO.File]::Open($f, 'Open', 'Read', 'ReadWrite'); $c = $s.Read($b, 0, 4); $s.Close() } catch { $r += "unreadable  $f"; continue }
    # good files start with DCM, or with < or a byte order mark
    if (-not (($b[0] -eq 0x44 -and $b[1] -eq 0x43 -and $b[2] -eq 0x4D) -or $b[0] -eq 0x3C -or $b[0] -eq 0xEF)) { $r += "$([BitConverter]::ToString($b))  $((Get-Item -LiteralPath $f).Length)  $f" }
}
$r += "$m manifests checked"
$r += '===== rasapi and frameworkudk manifests'
$r += Get-ChildItem "$win\WinSxS\Manifests", 'C:\Fix2' -Recurse -File -Filter '*.manifest' -ErrorAction SilentlyContinue | Where-Object Name -match '^(wow64|amd64)_microsoft-windows-(rasapi|frameworkudk)_' | ForEach-Object { "$($_.Length)  $((Get-FileHash -LiteralPath $_.FullName).Hash.Substring(0,16))  $($_.FullName)" }
$r | Set-Content $out -Encoding utf8
explorer.exe "/select,$out"

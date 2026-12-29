# Run in Terminal (Admin). Reads only and writes a report to C:\cbs-short.txt
$win = 'C:\Windows'
$out = 'C:\cbs-short.txt'
$r = @('===== recent log lines, repeats removed')
# yesterday too, in case midnight passes in between
$days = (Get-Date), (Get-Date).AddDays(-1) | ForEach-Object { $_.ToString('yyyy-MM-dd') }
$pat = ', Error ','is corrupt','manifest missing','\(p\)','\(f\)','Total Detected','CBS_E_','0x80073712','ERROR_SXS','Mark store','Failed to'
$seen = @{}
$lines = Get-ChildItem "$win\Logs\CBS\*.log" | Sort-Object LastWriteTime | Select-String -Pattern $pat -ErrorAction SilentlyContinue | Where-Object { $_.Line.Length -gt 20 -and $_.Line.Substring(0, 10) -in $days } | Select-Object -Last 5000 | ForEach-Object Line
$keep = foreach ($l in $lines[($lines.Count)..0]) {
    if (-not $l) { continue }
    # the first 20 characters are the timestamp
    $k = $l.Substring([Math]::Min(20, $l.Length))
    if (-not $seen[$k]) { $seen[$k] = 1; $l }
}
$keep = @($keep | Select-Object -First 250)
[array]::Reverse($keep)
$r += $keep
$r += '===== empty files in the component store'
foreach ($d in "$win\servicing\Packages", "$win\WinSxS\Manifests", "$win\WinSxS\Catalogs") {
    $e = @(Get-ChildItem -LiteralPath $d -File -Force -ErrorAction SilentlyContinue | Where-Object Length -eq 0)
    $r += "$($e.Count) empty in $d"
    $r += $e | Select-Object -First 100 | ForEach-Object Name
}
$r += '===== registered packages with a missing file'
foreach ($k in Get-ChildItem 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\Packages') {
    foreach ($x in 'mum','cat') { if (-not (Test-Path -LiteralPath "$win\servicing\Packages\$($k.PSChildName).$x")) { $r += "$($k.PSChildName).$x" } }
}
$r += '===== new disk errors since the last start'
$boot = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime
$r += Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='disk','stornvme','Ntfs','Microsoft-Windows-Ntfs'; Level=1,2,3; StartTime=$boot} -ErrorAction SilentlyContinue | Format-List TimeCreated,Id,Message | Out-String
$r | Set-Content $out -Encoding utf8
explorer.exe "/select,$out"

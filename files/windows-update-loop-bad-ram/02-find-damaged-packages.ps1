# Run in Terminal (Admin). Reads only and writes a report to C:\cbs-check.txt
$dir = 'C:\Windows\servicing\Packages'
$reg = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\Packages'
$r = @('===== registered packages with a missing or empty file')
foreach ($k in Get-ChildItem $reg) {
    foreach ($ext in 'mum','cat') {
        $f = Get-Item -LiteralPath "$dir\$($k.PSChildName).$ext" -ErrorAction SilentlyContinue
        if (-not $f -or $f.Length -eq 0) { $r += "$($k.PSChildName).$ext  state=$($k.GetValue('CurrentState'))" }
    }
}
$r += '===== servicing crashes'
$r += Get-WinEvent -FilterHashtable @{LogName='Application'; Id=1000; StartTime=(Get-Date).AddDays(-2)} -ErrorAction SilentlyContinue | Where-Object Message -match 'TiWorker|TrustedInstaller|dism' | Format-List TimeCreated,Message | Out-String
$r | Set-Content C:\cbs-check.txt -Encoding utf8

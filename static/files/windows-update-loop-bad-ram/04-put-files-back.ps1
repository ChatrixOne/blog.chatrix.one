# Run in Terminal (Admin). WRITES to C:\Windows\servicing\Packages: back up first, and do
# not run it before the memory test has passed. Made for ONE PC: replace the two file
# names below with the ones script 02 found and script 03 marked READY on your PC.
$src = 'C:\Packages'
$dst = 'C:\Windows\servicing\Packages'
$bak = 'C:\PackagesBackup'
$mums = 'Microsoft-Windows-Product-Data-Ge-26220-Version-EKB-Wrapper-Package~31bf3856ad364e35~amd64~~10.0.26100.9457.mum',
        'Composition-Core-merged-Package~31bf3856ad364e35~amd64~~10.0.26100.9278.mum'
New-Item -ItemType Directory -Force $bak | Out-Null
Stop-Service TrustedInstaller -Force -ErrorAction SilentlyContinue
foreach ($f in $mums) {
    $new = Get-Item -LiteralPath (Join-Path $src $f) -ErrorAction SilentlyContinue
    if (-not $new -or $new.Length -eq 0) { "NO GOOD COPY  $f"; continue }
    $now = Get-Item -LiteralPath (Join-Path $dst $f) -ErrorAction SilentlyContinue
    # never overwrite a file that already has content
    if ($now -and $now.Length -gt 0) { "SKIPPED, not empty ($($now.Length) bytes)  $f"; continue }
    if ($now) { Copy-Item -LiteralPath $now.FullName $bak -Force }
    # /B uses backup rights, so the folder's permissions stay as Windows set them
    robocopy $src $dst $f /B /R:1 /W:1 /NJH /NJS /NP
    $end = Get-Item -LiteralPath (Join-Path $dst $f) -ErrorAction SilentlyContinue
    if ($end -and (Get-FileHash -LiteralPath $end.FullName).Hash -eq (Get-FileHash -LiteralPath $new.FullName).Hash) { "FIXED  $f" } else { "NOT COPIED  $f" }
}

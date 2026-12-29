# Run in Terminal (Admin). Made for ONE PC: the KB numbers and the two package names
# below are examples. Replace them with the ones script 02 found on your PC.
$fix = 'C:\Fix2'
$inst = 'C:\Windows\servicing\Packages'
$src = 'C:\Packages'
$want = 'Microsoft-Windows-Product-Data-Ge-26220-Version-EKB-Wrapper-Package~31bf3856ad364e35~amd64~~10.0.26100.9457',
        'Composition-Core-merged-Package~31bf3856ad364e35~amd64~~10.0.26100.9278'
New-Item -ItemType Directory -Force $src | Out-Null

$msu = Get-ChildItem $fix -Filter *.msu | Where-Object Name -match 'kb5129195|kb5120998'
foreach ($kb in 'kb5129195', 'kb5120998') { if (-not ($msu.Name -match $kb)) { "MISSING DOWNLOAD  $kb" } }

foreach ($m in $msu) {
    $a = Join-Path $fix ($m.BaseName + '_msu')
    $b = Join-Path $fix ($m.BaseName + '_wim')
    if (Test-Path $b) { continue }
    New-Item -ItemType Directory -Force $a, $b | Out-Null
    # DISM refuses the .msu extension, although the file inside is a normal WIM
    $w = Join-Path $fix ($m.BaseName + '.wim')
    Move-Item $m.FullName $w
    dism /Apply-Image "/ImageFile:$w" /Index:1 "/ApplyDir:$a"
    Move-Item $w $m.FullName
    $inner = Get-ChildItem $a -Filter *.wim | Sort-Object Length -Descending | Select-Object -First 1
    if ($inner) { dism /Apply-Image "/ImageFile:$($inner.FullName)" /Index:1 "/ApplyDir:$b" }
}

foreach ($n in $want) {
    $mum = Get-ChildItem $fix -Recurse -Filter "$n.mum" | Where-Object Length -gt 0 | Select-Object -First 1
    if (-not $mum) { "NOT FOUND  $n"; continue }
    $cat = Join-Path $mum.DirectoryName "$n.cat"
    $old = Join-Path $inst "$n.cat"
    if (-not (Test-Path $cat) -or -not (Test-Path $old)) { "NO CATALOG  $n"; continue }
    $same = (Get-FileHash $cat).Hash -eq (Get-FileHash $old).Hash
    # the signed catalog lists the hash of the .mum it belongs to
    $hex = [BitConverter]::ToString([IO.File]::ReadAllBytes($cat)).Replace('-', ' ')
    $hash = (Get-FileHash $mum.FullName).Hash -replace '(..)(?!$)', '$1 '
    $listed = $hex.Contains($hash)
    if ($same -and $listed) { Copy-Item $mum.FullName, $cat $src -Force; $s = 'READY' } else { $s = 'MISMATCH' }
    "$s  same catalog: $same  hash in catalog: $listed  $n"
}

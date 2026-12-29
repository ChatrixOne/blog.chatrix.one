# Never run in this form: in the post the character was read from a saved report.
# Prints the character codes of one version record. The key name is the one that was damaged here.
$k = 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\SideBySide\Winners\wow64_microsoft-windows-frameworkudk_31bf3856ad364e35_none_c3725fe8d0d3c787\10.0'
(Get-Item -LiteralPath $k).GetValue('').ToCharArray() | ForEach-Object { '{0:X2}' -f [int]$_ }

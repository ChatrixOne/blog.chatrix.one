# Used laptop check: only reads. One temporary battery file is created and deleted.
& {
  $pc  = Get-CimInstance Win32_ComputerSystem
  $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
  $win = Get-CimInstance Win32_OperatingSystem
  $lic = Get-CimInstance SoftwareLicensingProduct -Filter "PartialProductKey IS NOT NULL AND ApplicationID='55c92734-d682-4d71-983e-d6ec3f16059f'"
  "Laptop:     $($pc.Manufacturer) $($pc.SystemFamily) ($($pc.Model))"
  "Processor:  $($cpu.Name)"
  foreach ($m in Get-CimInstance Win32_PhysicalMemory) {
    "Memory:     $($m.Capacity / 1GB) GB, $($m.ConfiguredClockSpeed) MHz, $($m.DeviceLocator)"
  }
  foreach ($d in Get-PhysicalDisk) {
    $c = $d | Get-StorageReliabilityCounter
    $wear  = if ($null -ne $c.Wear) { "wear $($c.Wear)%" } else { "wear not reported" }
    $hours = if ($c.PowerOnHours) { "$($c.PowerOnHours) hours" } else { "hours not reported" }
    "Disk:       $($d.FriendlyName), $([math]::Round($d.Size / 1GB)) GB, $($d.HealthStatus), $wear, $($c.Temperature) C, $hours"
  }
  $file = "$env:TEMP\battery-check.xml"
  powercfg /batteryreport /output $file /xml | Out-Null
  $found = @(([xml](Get-Content $file)).BatteryReport.Batteries.Battery | Where-Object { $_ })
  Remove-Item $file
  if (-not $found) { "Battery:    not found" }
  foreach ($b in $found) {
    $new = [int]$b.DesignCapacity
    $now = [int]$b.FullChargeCapacity
    $left = if ($new -gt 0) { "$([math]::Round(100 * $now / $new))% left" } else { "no value for a new battery" }
    "Battery:    $left ($now of $new mWh), cycles: $($b.CycleCount)"
  }
  "Windows:    $($win.Caption), build $($win.BuildNumber), activated: $(@($lic.LicenseStatus) -contains 1)"
  "BIOS admin password: $($pc.AdminPasswordStatus)   (0 = off, 1 = on, 2 or 3 = not reported)"
  dsregcmd /status | Select-String 'AzureAdJoined|DomainJoined'
}

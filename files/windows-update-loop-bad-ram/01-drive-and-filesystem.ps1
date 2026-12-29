# Run in Terminal (Admin). Reads only.
Get-PhysicalDisk | Get-StorageReliabilityCounter | Format-List DeviceId,Wear,Temperature,ReadErrorsUncorrected,WriteErrorsUncorrected
Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='disk','stornvme','Ntfs','Microsoft-Windows-Ntfs'; Level=1,2,3} -MaxEvents 30 -ErrorAction SilentlyContinue | Format-List TimeCreated,ProviderName,Id,Message
fsutil dirty query C:

---
title:       "Windows 11 25H2 Repair Version Loop? Test Your RAM First"
date:        2026-12-29
description: "Windows 11 kept reinstalling the 25H2 repair version and DISM stopped with error 14098. The cause was bad RAM. How I found it, step by step."
image:       "/images/posts/windows-update-loop-bad-ram/card.jpg"
tags:        ["windows", "guide", "sysadmin"]
categories:  ["guides"]
---

Windows 11 downloads "Windows 11, version 25H2 (repair version)", restarts, scans the disk, rolls everything back and starts again. On a laptop I was asked to fix, the cause was failing memory (RAM), and the clue that gave it away was one wrong bit in the registry.

Until I saw that bit, everything looked like a Windows problem, and I spent two days treating it as one. Below is what I ran, what came back, and what a good result looks like, so you can compare it with your own PC.

---

## Short on Time?

1. **Back up your files** to another drive.
2. **Run the Windows memory test.** Press **Windows + R**, type `mdsched.exe`, press Enter and let it restart the PC.
3. **Run [Memtest86+](https://memtest.org/) for at least one full pass.** It starts from a USB stick. A single error means the PC has a hardware problem.
4. **Repair Windows only when both tests are clean.**

> **The order matters.** A repair reads files into memory and writes them back to the disk. If the memory changes bits on the way, the repair itself can cause new damage.

---

## The Symptoms

- Windows Update offers **Windows 11, version 25H2 (repair version)** again and again.
- The PC restarts, scans the disk, undoes the update and starts over.
- DISM stops at about 55% with `Error: 14098`.
- The logs show `0x800f0831` or `0x80073712`.
- A repair from a Windows ISO fails, and its log ends with `0xC190011F`.
- Event Viewer has **Ntfs** events with ID **55** and **131** for drive C:.

None of these alone proves that the memory is bad. When several of them keep coming back after each repair, test it.

{{< window src="/images/posts/windows-update-loop-bad-ram/01-repair-version-loop.png" title="Settings" alt="Windows Update with the text Working on updates and Windows 11, version 25H2 (repair version), Downloading - 1%" caption="The update that never finished. I found no Microsoft page that explains what the repair version is." >}}

The laptop is a ThinkPad T14s Gen 1 (Intel) with an i5-10210U, 16 GB of memory and a 1 TB NVMe SSD.

---

## Step 1 - Check the Drive and the File System

1. Right-click the Start button and open **Terminal (Admin)**.
2. Paste these lines and press Enter. They only read.

{{< code-file src="/files/windows-update-loop-bad-ram/01-drive-and-filesystem.ps1" lang="powershell" >}}

**What I got:** the SSD looked healthy, with wear 0 and 42 C. The two error counters were blank, which means "not reported" and is not the same as zero. There were no `disk` or `stornvme` errors, but there were many from Ntfs:

{{< terminal title="Administrator: Terminal" caption="Two of the Ntfs events. The damaged file belongs to Windows Update." bad="cannot be corrected|contains a corrupted file record" >}}
TimeCreated  : 27/12/2026 19:30:32
ProviderName : Ntfs
Id           : 131
Message      : The file system structure on volume C: cannot be corrected.
               Please run the chkdsk utility on the volume C:.

[...]

TimeCreated  : 27/12/2026 18:48:23
ProviderName : Ntfs
Id           : 55
Message      : A corruption was discovered in the file system structure on volume C:.

               The Master File Table (MFT) contains a corrupted file record.  The file reference number is
               0xb000000038bc0.  The name of the file is "\Windows\servicing\Packages\Microsoft-Windows-Product-Data-Ge
               -26220-Version-EKB-Wrapper-Package~31bf3856ad364e35~amd64~~10.0.26100.9457.mum".
{{< /terminal >}}

That record had been reported since 2 December. On 1 December there was a different one, for a file of Adobe Acrobat. The command shows only the last 30 events, so there may have been earlier ones.

The last line answered `Volume - C: is NOT Dirty`, although the file system was damaged. Don't rely on that answer alone.

**A good result:** low wear and no events from `disk`, `stornvme` or `Ntfs`.

---

## Step 2 - Run DISM and sfc

1. In **Terminal (Admin)**, let DISM repair the component store, the place where Windows keeps its own update files:

```powershell
DISM /Online /Cleanup-Image /RestoreHealth
```

2. Then check the system files:

```powershell
sfc /scannow
```

**What I got:** sfc found damaged files and repaired them. DISM stopped at 54.9%, every time.

{{< terminal title="Administrator: Terminal" caption="DISM always stopped at the same place." bad="Error: 14098" >}}
PS C:\> DISM /Online /Cleanup-Image /RestoreHealth
[...]
Image Version: 10.0.26200.9457
[...]
Error: 14098
{{< /terminal >}}

I also reset the Windows Update cache. It had no lasting effect here, but if you want to try it, run this in **Command Prompt as administrator**:

```bat
net stop usosvc
net stop wuauserv
net stop bits
net stop cryptsvc /y
ren C:\Windows\SoftwareDistribution SoftwareDistribution.old
ren C:\Windows\System32\catroot2 catroot2.old
net start cryptsvc
net start bits
net start wuauserv
net start usosvc
```

While these services are stopped, the Windows Update page says "Something went wrong". That goes away when they run again.

**A good result:** DISM reaches 100% and completes successfully, and sfc finds no integrity violations.

---

## Step 3 - Check the Disk Offline

1. Open **Settings > System > Recovery** and next to **Advanced startup** click **Restart now**.
2. Choose **Troubleshoot > Advanced options > Command Prompt**.
3. Find the letter of your Windows drive. In recovery it is not always C:. Type `dir C:\` and look for the folder `Windows`. If it isn't there, try `D:` and so on.
4. Check the file system of that drive while Windows is not running:

```bat
chkdsk C: /f
```

5. Back in Windows, check once more in **Terminal (Admin)**:

```powershell
chkdsk C: /scan
```

**What I got:** no problems in either check. The offline one also said it could not get a handle to the event log, and the online one counted 0 KB in bad sectors. Event 98 now reported that C: was healthy. Then I ran DISM again: 54.9%, error 14098.

**A good result:** no problems in both, and DISM works afterwards.

---

## Step 4 - Repair Windows from an ISO

1. Download a Windows 11 ISO from Microsoft and double-click it.
2. Run `setup.exe` from the drive that appears, and keep your files and apps.

The logo soon vanished and for minutes nothing seemed to happen. Setup was still working in the background. This shows whether it is alive:

```powershell
Get-Process setup*,SetupHost,SetupPrep
```

**What I got:** setup failed at about 30% and rolled back. Somebody else described [the same rollback at 30%](https://learn.microsoft.com/en-us/answers/questions/6008451/windows-11-25h2-cbs-component-store-inconsistency) on Microsoft Q&A, where a registry fix and a later update solved it. The same symptom can have another cause.

**A good result:** setup finishes and you are back on your desktop, with your programs.

---

## Step 5 - Read the Setup Logs

1. Open `C:\Windows\Logs\MoSetup\BlueBox.log` and go to the end.

{{< terminal title="BlueBox.log" caption="Setup did not refuse to continue. It crashed." bad="MOSETUP_E_PROCESS_CRASHED|0xC190011F" >}}
2026-12-27 21:07:01: Process exit code: [0x3]
2026-12-27 21:07:01: SetupHost process returned: [0x3], but SetupHostResult registry key was missing.
2026-12-27 21:07:01: SetupHost result missing... remapping [0x3] to MOSETUP_E_PROCESS_CRASHED.
2026-12-27 21:07:01: LaunchProcessInSession returned: [0xC190011F]
{{< /terminal >}}

2. Look for crashes at the same time in **Event Viewer > Windows Logs > Application**, event ID 1000.

**What I got:** one second before setup, `TiWorker.exe` had crashed in `cbscore.dll` with `0xc0000005`. TiWorker is the part of Windows that installs updates. It had crashed in the same way at 19:29, almost certainly during the repair version. Two different copies of setup had died the same way, so the ISO was not to blame.

**A good result:** no crashes of `TiWorker.exe` or `SetupHost.exe`.

For a full copy of the logs there is [script 06](/files/windows-update-loop-bad-ram/06-setup-logs-and-version-records.ps1). Windows Update can wipe the originals.

---

## Step 6 - Find the Damaged Packages

1. In **Terminal (Admin)**, paste [this script](/files/windows-update-loop-bad-ram/02-find-damaged-packages.ps1). It only reads, and writes a report.

{{< code-file src="/files/windows-update-loop-bad-ram/02-find-damaged-packages.ps1" lang="powershell" >}}

2. Open `C:\cbs-check.txt`.

{{< terminal title="cbs-check.txt" caption="Two damaged packages. The first file was missing, the second was 0 bytes." >}}
===== registered packages with a missing or empty file
Composition-Core-merged-Package~31bf3856ad364e35~amd64~~10.0.26100.9278.mum  state=112
Microsoft-Windows-Product-Data-Ge-26220-Version-EKB-Wrapper-Package~31bf3856ad364e35~amd64~~10.0.26100.9457.mum  state=112
{{< /terminal >}}

**A good result:** nothing under the first heading.

> **Your names will be different.** The names in this post come from one PC. Write down the ones in your own report and use those from here on.

---

## Step 7 - Download Good Copies

1. Take the last number in the package name and find the update that brought it. Microsoft explains this in [Fix Windows Update corruptions](https://learn.microsoft.com/en-us/troubleshoot/windows-server/installing-updates-features-roles/fix-windows-update-errors). For me `9457` was [KB5129195](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5129195-windows-11-24h2-25h2-security-update) and `9278` was [KB5120998](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/08/kb5120998-windows-11-24h2-25h2-update).
2. Search for the KB number in the [Microsoft Update Catalog](https://www.catalog.update.microsoft.com/) and check the title: your Windows version, `x64`, your number.
3. Save the `.msu` files in `C:\Fix2`.

{{< window src="/images/posts/windows-update-loop-bad-ram/03-update-catalog-details.png" title="Microsoft Update Catalog" alt="Update Details for 2026-09 Cumulative Update for Windows 11, version 25H2 for x64-based Systems (KB5129195) (26200.9457), size 4933.5 MB" caption="Version, x64, KB number and build are all in the title." >}}

I got the wrong file two ways. Check the file name before you go on:

- **KB5043080.** The download window also lists this older checkpoint update. I downloaded it twice instead of the one I needed.
- **ARM64.** The same update exists for another type of processor. For an Intel or AMD PC the name must contain `x64`.

{{< figure src="/images/posts/windows-update-loop-bad-ram/02-wrong-arm64-download.png" alt="The folder C:\Fix2 with two files: windows11.0-kb5129195-arm64 and windows11.0-kb5120998-x64" caption="The first file is the wrong one: arm64 instead of x64." >}}

4. Unpack the updates and check the files with [script 03](/files/windows-update-loop-bad-ram/03-extract-good-copies.ps1). **First replace the KB numbers and the package names in it with your own.** This is the part that matters. It compares your file with the signed catalog that is already in Windows:

{{< code-file src="/files/windows-update-loop-bad-ram/03-extract-good-copies.ps1" lang="powershell" from="$same = " to="if ($same -and $listed)" >}}

**What I got:** the same answer for both files.

{{< terminal title="Administrator: Terminal" caption="Both files passed the check. The package name follows on the same line." ok="READY  same catalog: True  hash in catalog: True" >}}
READY  same catalog: True  hash in catalog: True  [...]
READY  same catalog: True  hash in catalog: True  [...]
{{< /terminal >}}

**A good result:** `READY` for every file, which means that both checks passed. With `MISMATCH`, `NOT FOUND` or `NO CATALOG`, stop here.

---

## Step 8 - Put the Files Back

> **Warning:** this step writes to `C:\Windows\servicing\Packages`. Make a full backup first. Use only files that were marked `READY`. **If the memory test has not passed yet, stop and go to step 11.** I did it in the wrong order.

1. Try the supported way first and give DISM the folder with the good files:

```powershell
DISM /Online /Cleanup-Image /RestoreHealth /Source:C:\Packages /LimitAccess
```

**What I got:** error 14098 again (`0x80073712`).

2. Copy the files with [script 04](/files/windows-update-loop-bad-ram/04-put-files-back.ps1), again with your own names in it. It never replaces a file that has content.

{{< code-file src="/files/windows-update-loop-bad-ram/04-put-files-back.ps1" lang="powershell" from="# never overwrite" to="robocopy $src" >}}

The [`/B` option of robocopy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy) copies in backup mode, which gets past the permissions of the folder without changing them.

3. Restart and run DISM again, as in step 2.

**What I got:** `FIXED` for both files (1684 and 827 bytes). DISM reached 55.0% and failed again, but the log had changed:

{{< terminal title="CBS.log" caption="The two files were no longer reported as damaged. One damaged version record was left." bad="CorruptWinners" ok="Total Detected Corruption:	0" >}}
2026-12-27 22:40:10, Info                  CBS    Total Detected Corruption:	2
[...]
2026-12-27 22:51:10, Error                 CSI    0000000a@2026/12/27:20:51:10.542 (F) Attempting to mark store corrupt with category [l:14 ml:15]'CorruptWinners'[gle=0x80004005]
[...]
2026-12-27 22:51:11, Info                  CBS    Total Detected Corruption:	0
{{< /terminal >}}

[Script 05](/files/windows-update-loop-bad-ram/05-scan-component-store.ps1) makes a short version of this log.

4. Check that Windows can read its lists of packages and features:

```powershell
DISM /Online /Get-Packages /Format:Table
DISM /Online /Get-Features /Format:Table
```

**A good result:** both lists appear without an error. They did, so setup was worth another try.

---

## Step 9 - Run Setup a Second Time

1. Start `setup.exe` from the ISO again, as in step 4.

**What I got:** the crash at 30% was gone. The last number I saw was 59%, and then: "Windows 11 installation has failed".

2. Open `C:\Windows\Logs\SetupDiag\SetupDiagResults.xml` and look for `ProfileName`. Mine said `UnknownDriverMigrationFailure`. The setup log had the file:

{{< terminal title="setup-logs3.txt" caption="A file was missing from a Lenovo driver package." bad="Error: 0x80070002" >}}
2026-12-28 00:40:44, Error                 SP         Failed to process migration of driver package C:\Windows\System32\DriverStore\FileRepository\udcdriver.inf_amd64_826dbf9bc6f0af78\udcdriver.inf. Error: 0x80070002[gle=0x0000007a]
2026-12-28 00:40:45, Error                 SP     Operation failed: Process Drivers for Migration. Error: 0x80070002[gle=0x000000b7]
{{< /terminal >}}

So far there was damage in a file of Acrobat, in two Windows packages, in a driver and in the version records. These things have nothing to do with each other. I stopped repairing and made an image of the whole disk with Acronis.

---

## Step 10 - The Flipped Bit

1. In **Terminal (Admin)**, run [script 06](/files/windows-update-loop-bad-ram/06-setup-logs-and-version-records.ps1). Besides the logs, it goes through the registry records that say which version of each Windows component is in use.
2. Open `C:\setup-logs3.txt` and look for `version records`.

It checked 20,864 records. Only one was really wrong:

{{< terminal title="setup-logs3.txt" caption="The same component twice. The 64-bit record is right, the 32-bit one is not." bad="default=[<0x11>0.0.26100.9278]" ok="default=[10.0.26100.9278]" >}}
bad=False  amd64_microsoft-windows-frameworkudk_31bf3856ad364e35_none_b91db5969c73058c\10.0  default=[10.0.26100.9278]
    10.0.26100.9278 = Binary 1
bad=True  wow64_microsoft-windows-frameworkudk_31bf3856ad364e35_none_c3725fe8d0d3c787\10.0  default=[<0x11>0.0.26100.9278]
    10.0.26100.9278 = Binary 1
20864 records checked
{{< /terminal >}}

On the screen the wrong value was `0.0.26100.9278`, as if the first digit was missing. It wasn't. In its place was `0x11`, a control character that you can't see. The digit `1` is `0x31`.

{{< bits a="31" a-label="Should be" b="11" b-label="Was stored" alt="0x31 is 0011 0001 in binary and 0x11 is 0001 0001. Only the third bit from the left is different: 1 became 0." caption="One bit out of eight. That was the whole difference between the right value and the damaged one." >}}

A program with a bug would write a wrong version, or none at all. It would hardly turn off one bit inside one character. Memory that fails does exactly that.

The hint had been there from the start: `CorruptWinners` was already in the log for this same component on the first evening, before I replaced anything. I didn't know yet what I was looking at.

> **Don't repair everything marked `bad=True`.** The script prints it for many healthy records too, such as staged feature packages and .NET.

[Script 07](/files/windows-update-loop-bad-ram/07-show-the-flipped-bit.ps1) prints the character codes of one record. I never ran it in this form. I read the character from the saved report.

---

## Step 11 - Test the Memory

1. Press **Windows + R**, type `mdsched.exe` and choose to restart now.

**What I got:** an error at 10% of the test.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/05-windows-memory-diagnostic-errors.jpg" alt="Windows Memory Diagnostics Tool, overall test status 10% complete, with the yellow text Hardware problems were detected" caption="Windows had its own answer ready the whole time." >}}

2. Start the PC from a USB stick with [Memtest86+](https://memtest.org/) and let it finish at least one full pass. I used version 7.00. The site has a newer one, and explains what to do if Secure Boot blocks it.

**What I got:** the test failed within three minutes. On the right is the laptop from step 12, after an hour.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/06-memtest-fail-old-laptop.jpg" alt="Memtest86+ on the old laptop with a large red FAIL: time 0:02:32, 1 error" src2="/images/posts/windows-update-loop-bad-ram/11-memtest-pass-new-laptop.jpg" alt2="Memtest86+ on the replacement laptop with a large green PASS: time 1:00:44, pass 1, 0 errors" caption="The old laptop after 2:32 and the replacement after 1:00:44." >}}

Without the banner you can see what went wrong: at address `0001585e5fc0` the test expected `ffffffffffffffff` and found `ffffff7fffffffff`. That is one bit again, in a different position from the one in the registry.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/07-memtest-failing-bit.jpg" alt="Memtest86+ on the old laptop: failing address 0001585e5fc0 (5.37GB), expected ffffffffffffffff, found ffffff7fffffffff" caption="One 7 among the f's: a single bit that should be 1 was 0." >}}

I left it running. It counted more than 19 errors, and then the laptop restarted by itself.

**A good result:** `Pass: 1` or more, with `Errors: 0`.

On most desktops and many laptops you would now replace the memory. On this model it is [soldered to the board, with no slots](https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_T14s_Gen_1_Intel/ThinkPad_T14s_Gen_1_Intel_Spec.PDF). Windows can also be told to avoid bad addresses with `bcdedit`, but [it may ignore that list since Windows 10 2004](https://www.memtest86.com/blacklist-ram-badram-badmemorylist.html), and here the errors were spreading. I didn't try it.

> **Looking for another laptop?** [How to Buy a Used Laptop](/en/posts/how-to-buy-used-laptop/) shows what to check before you pay, including the memory.

---

## Step 12 - Move the SSD to Another Laptop

1. Test the memory of the other PC first. Mine was a ThinkPad T490s with an i5-8365U and 16 GB.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/10-memtest-new-laptop-start.jpg" alt="Memtest86+ on the replacement laptop at the start: time 0:01:24, status Testing, pass 0, 0 errors" caption="No errors after a minute and a half says very little yet. Wait for Pass: 1." >}}

2. If the drive is encrypted with BitLocker, find your recovery key before you move it. Windows may ask for it on the other PC.
3. Move the SSD and start Windows.
4. Let Windows Update finish.
5. Run DISM and sfc again, as in step 2.

**What I got:** a large update went through in nearly two hours, with several restarts. DISM reached 100% and completed successfully, the image version was now 10.0.26200.10251, and sfc found no integrity violations. Windows activated itself. It was never wiped.

{{< window src="/images/posts/windows-update-loop-bad-ram/09-updates-working-again.png" title="Settings" alt="Windows Update with the text Updates in progress: Windows 11, version 26H2 is offered and a .NET Framework security update KB5137282 is downloading" caption="Ordinary updates again, and no repair version in the list." >}}

One thing was left. Windows Hello opened as an empty window, because the old sign-in data had come over with the SSD.

{{< window src="/images/posts/windows-update-loop-bad-ram/12-windows-hello-blank.png" title="Settings" alt="An empty Windows Hello setup window over the sign-in options in Settings" caption="Windows Hello setup with nothing in it." >}}

What solved it was to [remove the PIN and set up a new one](https://learn.microsoft.com/en-us/answers/questions/4379239/windows-hello-not-working-fingerprint-sensor-setup).

---

## What I Would Do First Next Time

The memory test. I left it for the end of the list, and that was my mistake. The Windows test needed only minutes to find the problem, and it would have saved two days.

Two things should have sent me there sooner:

- **Damage in unrelated places.** An Acrobat file and a Windows package were both reported as damaged within two days. One bad update doesn't do that.
- **Repairs that don't last.** sfc and chkdsk both said that all was well, and the next step failed anyway.

I would also make the backup before the first repair. Mine came after the second.

---

## Good to Know

- **I can't prove that the memory caused every damaged file.** It fits what I saw, but there is no way to check it afterwards.
- **It may be more than the memory chips.** The restart during the test means that the board or the processor could be involved.
- **The two-hour update was probably the repair version.** Its build number matches the setup files of the repair version. I didn't check the update history.
- **The scripts were made for this one PC.** Read them before you use them. Numbers 03, 04 and 07 have its package names inside. In number 03 I made the check stricter afterwards, and I haven't run it since.

---

## Error Codes

| Code | Where I saw it | What it meant here |
|---|---|---|
| `14098` | DISM | The component store is damaged |
| `0x800f0831` | CBS log, setup log | A package file was empty or missing |
| `0x80073712` | DISM with my own files | The component store was still damaged |
| `0xC190011F` | BlueBox.log | Setup crashed |
| `0xc0000005` | Application log | `TiWorker.exe` crashed in `cbscore.dll` |
| `0x80070002` | Setup log, SetupDiag | A driver file was missing |
| Ntfs 55 | System log | A file record on C: was corrupted |
| Ntfs 131 | System log | Windows could not repair the file system while running |
| Ntfs 98 | System log | First it asked for an offline repair, later it reported C: as healthy |

---

## Sources

- [Fix Windows Update corruptions and installation failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/installing-updates-features-roles/fix-windows-update-errors), Microsoft: the error codes, and how to find and use good copies
- [Error 0x800F0831](https://learn.microsoft.com/en-us/troubleshoot/windows-server/installing-updates-features-roles/troubleshoot-windows-update-installation-error-corruption), Microsoft
- [Repair a Windows Image](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/repair-a-windows-image?view=windows-11), Microsoft: DISM with `/Source` and `/LimitAccess`
- [robocopy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy), Microsoft
- [KB5129195](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5129195-windows-11-24h2-25h2-security-update) and [KB5120998](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/08/kb5120998-windows-11-24h2-25h2-update), Microsoft
- [The same rollback at 30% on another PC](https://learn.microsoft.com/en-us/answers/questions/6008451/windows-11-25h2-cbs-component-store-inconsistency), Microsoft Q&A
- [An empty Windows Hello window](https://learn.microsoft.com/en-us/answers/questions/4379239/windows-hello-not-working-fingerprint-sensor-setup), Microsoft Q&A
- [ThinkPad T14s Gen 1 (Intel) specifications](https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_T14s_Gen_1_Intel/ThinkPad_T14s_Gen_1_Intel_Spec.PDF), Lenovo
- [Blocking bad memory addresses](https://www.memtest86.com/blacklist-ram-badram-badmemorylist.html), PassMark
- [Memtest86+](https://memtest.org/)

---

*This repair was done from 27 to 29 December 2026 on Windows 11 25H2, with Memtest86+ 7.00. If your screens look a little different, Windows has probably been updated.*

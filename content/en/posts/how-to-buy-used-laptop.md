---
title:       "How to Buy a Used Laptop: What to Check, Step by Step"
date:        2026-12-30
aliases:     ["/laptop"]
description: "How to check a used laptop before you buy it: battery, SSD, memory, Windows and hidden locks, with one command you can copy and paste."
image:       "/images/posts/how-to-buy-used-laptop/card.jpg"
tags:        ["guide", "windows", "tools"]
categories:  ["guides"]
---

A laptop I was asked to fix seemed to be in good order. Windows started and the SSD looked healthy, only the updates kept failing. It took me two days to find out that its [memory was bad](/en/posts/windows-update-loop-bad-ram/). On that model it was soldered to the board, so it couldn't simply be replaced.

A free test found the fault in less than three minutes. If you are about to buy a used laptop, do the checks before you pay, not after. This guide takes you through them in order: at home before you go, next to the seller, and on the first evening with the laptop.

It is for laptops with Windows. You need a phone with internet, a USB stick for the tests at home, and no technical knowledge.

---

## Short on Time?

1. **Look up the exact model.** Can it run Windows 11? Is the memory soldered?
2. **Try everything with your hands:** screen, keyboard, ports, charger.
3. **Open the BIOS.** If it asks for a password, don't buy the laptop.
4. **Paste one command** and compare the result with the [table](#step-4---run-the-check).
5. **At home, test the memory and install Windows again,** while you can still return the laptop.

> **On the seller's laptop,** open this guide at `blog.chatrix.one/en/laptop`. It is short enough to type.

---

## Step 1 - Look Up the Model Before You Go

Ask the seller for the exact model. "ThinkPad" or "HP, i5" is not enough. Then search for the model name and the word "specifications" and check:

- **Windows 11.** The processor must be on [Microsoft's list](https://support.microsoft.com/en-us/windows/windows-11-system-requirements-86c11283-ea52-4782-9efd-7674389a7ba3). Support for Windows 10 [ended on 14 October 2025](https://support.microsoft.com/en-us/windows/windows-10-support-has-ended-on-october-14-2025-2ca8b313-1946-43d3-b55c-2b95b107f281), so a laptop that can't run Windows 11 should cost much less.
- **Memory.** If the specification says "soldered", you can't replace that part. Some models also have a free slot, others have none.
- **Battery.** Find out what a new one costs for this model.

Ask the seller three more things: why they are selling it, whether the original charger is included, and whether the laptop used to belong to a company.

---

## Step 2 - Try It with Your Hands

Ask for a laptop that is charged and turned on. Then:

1. **Wi-Fi:** connect the laptop to your phone's hotspot and open this guide on it. Then you can start the tests from here.
2. **Screen:** open the [monitor test by EIZO](https://www.eizo.be/monitor-test/), a maker of professional monitors. Choose **Reject all** for the cookies and press **Start test**. Look for dots that don't change colour, spots, lines and dark corners.
3. **Keyboard:** open the [test by QMK](https://config.qmk.fm/#/test), an open source keyboard project, and press every key. It must turn green on the screen. The **Fn** key usually isn't detected.
4. **Touchscreen, if there is one:** open [this test](https://patrickhlauke.github.io/touch/tracker/multi-touch-tracker.html) and put a few fingers on the screen. A circle must appear under each of them. Then move one finger slowly across the whole screen, also along the edges. The circle must follow it without jumping or disappearing.
5. **Touchpad:** move the pointer to every edge of the screen and try both buttons.
6. **Hinges:** open and close the lid slowly. It should stay where you leave it, without cracking sounds.
7. **Ports:** plug a USB stick or a phone into each one.
8. **Charger:** plug it in and move the plug a little. The charging must not stop.
9. **Camera, microphone and speakers:** record a short video in the Camera app and play it.

> **No internet?** For the screen, open a white and a black picture in full screen. For the keyboard, use Notepad. On a touchscreen, draw with your finger in Paint.

---

## Step 3 - Look for a BIOS Password

The BIOS is the menu that opens before Windows starts. A password there can stay on a laptop for years without anyone noticing.

1. Restart the laptop.
2. While the logo is on the screen, press the BIOS key several times. It is often **F1**, **F2**, **F10** or **Del**. On a ThinkPad it is **F1**.
3. The menu must open without asking for a password. Leave it without saving.

> **If it asks for a password, the seller must remove it in front of you.** Lenovo, for example, says that a forgotten supervisor password [can't be reset and the system board has to be replaced](https://download.lenovo.com/manual/thinkpad_t14g5_t16g3_p14sg5/ug/html_en/en/What_to_do_if_you_forget_your_supervisor_password.html).

---

## Step 4 - Run the Check

One command shows the battery, the SSD, the memory, Windows and the most common locks. It only reads. It creates one temporary file for the battery and deletes it.

1. Right-click the Start button and open **Terminal (Admin)**. In Windows 10 it is called **Windows PowerShell (Admin)**.
2. Copy the whole block, paste it there and press Enter. If Windows warns you about several lines, choose **Paste anyway**.

{{< code-file src="/files/how-to-buy-used-laptop/laptop-check.ps1" lang="powershell" >}}

It takes a few seconds. This is the result from my own ThinkPad T490:

{{< terminal title="Administrator: Terminal" caption="A healthy used laptop. The battery has been through 671 charge cycles and still holds 82%." ok="82% left|Healthy|activated: True" >}}
Laptop:     LENOVO ThinkPad T490 (20N3S9VX0F)
Processor:  Intel(R) Core(TM) i5-8265U CPU @ 1.60GHz
Memory:     8 GB, 2400 MHz, ChannelA-DIMM0
Memory:     8 GB, 2400 MHz, ChannelB-DIMM0
Disk:       Samsung SSD 970 EVO Plus 1TB, 932 GB, Healthy, wear 0%, 46 C, hours not reported
Battery:    82% left (41380 of 50450 mWh), cycles: 671
Windows:    Microsoft Windows 11 Pro, build 26300, activated: True
BIOS admin password: 0   (0 = off, 1 = on, 2 or 3 = not reported)

             AzureAdJoined : NO
              DomainJoined : NO
{{< /terminal >}}

**Compare it with this table.** The limits for the battery and for the wear of the disk are my own advice, not a standard.

| Line | Good | Stop and think |
|---|---|---|
| Laptop, Processor, Memory | The same as in the ad | Anything is different |
| Disk | `Healthy`, low wear | Any other word, or wear above 80% |
| Battery | 80% or more | Below 60%: buy only with a big discount |
| Windows | `activated: True` | `False`: ask why |
| BIOS admin password | `0` | `1`: go back to step 3 |
| AzureAdJoined, DomainJoined | `NO` | `YES`: the laptop still belongs to a company's network |

> **`YES` means don't buy it yet.** First the company has to remove its registration. The seller must arrange that, not you.

---

## Step 5 - See the Battery Report

Windows can save the whole history of the battery as a web page. This command is also short enough to type if the laptop has no internet:

```powershell
powercfg /batteryreport /output "C:\battery-report.html"
```

Open `C:\battery-report.html` in the browser and find **Installed batteries**.

{{< window src="/images/posts/how-to-buy-used-laptop/battery-report.png" title="Battery report" alt="Installed batteries: design capacity 50,450 mWh, full charge capacity 41,250 mWh, cycle count 671" caption="The same T490. I covered the serial number." >}}

- **DESIGN CAPACITY** is what the battery held when it was new.
- **FULL CHARGE CAPACITY** is what it holds now. Here 41,250 of 50,450 mWh makes 82%.
- **CYCLE COUNT** is the number of charge cycles. Some laptops don't report it.

The number can differ a little from the one in step 4, because Windows keeps updating its estimate.

---

## Step 6 - Before You Pay

- **Agree on a return.** Ask for a few days to test the laptop at home, and get it in writing. A text message is better than nothing.
- **Get a receipt** or a short note with the date, the model, the serial number and the seller's name.
- **Know who you are buying from.** In the EU, a used laptop from a shop or another professional seller has a [legal guarantee](https://europa.eu/youreurope/citizens/consumers/shopping/guarantees/index_en.htm). It is two years, and in some countries it can be shortened to no less than one. If you buy online from such a seller, you can also [return it within 14 days](https://europa.eu/youreurope/citizens/consumers/shopping/returns/index_en.htm) without giving a reason. Neither rule covers a purchase from a private person.

---

## Step 7 - Test the Memory at Home

Do this first, before you install anything. Bad memory can also damage a fresh Windows.

1. Press **Windows + R**, type `mdsched.exe` and choose to restart now. The test starts by itself.
2. Then start the laptop from a USB stick with [Memtest86+](https://memtest.org/) and wait for **Pass: 1**. With 16 GB this takes about an hour.

**A good result:** no errors in either test. A single error is enough to return the laptop.

You can see what both tests look like in [the story about the bad memory](/en/posts/windows-update-loop-bad-ram/).

---

## Step 8 - Install Windows Again

You don't know what the previous owner installed. A clean installation removes it, and it is also the real test for a company lock.

> **This deletes everything on the laptop.** Don't sign in to your e-mail, bank or other accounts before it is done.

1. On another PC, open [Microsoft's download page](https://www.microsoft.com/en-us/software-download/windows11) and create a USB stick with the Media Creation Tool.
2. Start the laptop from the USB stick and follow [Microsoft's steps](https://support.microsoft.com/en-us/windows/reinstall-windows-with-the-installation-media-d8369486-3e33-7d9c-dccc-859e2b022fc7). When it asks for a product key, choose **I don't have a product key** and select the same edition as before, for example Pro.
3. Connect to the internet during the setup.

**A good result:** Windows asks you for your own account and is usually activated by itself once it is online.

**A bad result:** the setup shows the name of a company and asks for a work account. The laptop is still registered there, and [installing Windows again doesn't remove that](https://learn.microsoft.com/en-us/answers/questions/1348857/used-laptop-microsoft-intune-registered). Return it.

---

## When to Walk Away

- The BIOS asks for a password that the seller doesn't know.
- The laptop is still registered to a company.
- The seller doesn't let you turn it on, restart it or run the check.
- The model or the memory is not what the ad says.
- The price is far too good, and there is no charger, no receipt and no explanation.

---

## Good to Know

- **The check doesn't test the memory.** It only shows how much there is. Only step 7 can find errors.
- **It can't show which memory is soldered.** My T490 lists two parts of 8 GB that look the same, but [one of them is soldered](https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_T490/ThinkPad_T490_Spec.PDF).
- **"Not reported" is neither good nor bad.** Some drives and laptops don't give Windows every value.
- **`NO` is not a guarantee.** A laptop that has just been reset can still be registered to a company. That is why step 8 needs the internet.
- **The battery report contains the name of the computer.** Don't post the whole page online.

---

## Sources

- [powercfg options](https://learn.microsoft.com/en-us/windows-hardware/design/device-experiences/powercfg-command-line-options), Microsoft
- [What the wear of a drive means](https://learn.microsoft.com/en-us/windows-hardware/drivers/storage/msft-storagereliabilitycounter), Microsoft
- [Values of the BIOS admin password](https://learn.microsoft.com/en-us/windows/win32/cimwin32prov/win32-computersystem), Microsoft
- [AzureAdJoined and DomainJoined](https://learn.microsoft.com/en-us/entra/identity/devices/troubleshoot-device-dsregcmd), Microsoft
- [Windows Autopilot registration](https://learn.microsoft.com/en-us/autopilot/registration-overview), Microsoft: how companies register their laptops

---

*Tested in December 2026 on a ThinkPad T490 with Windows 11 Pro. If your screens look a little different, Windows has probably been updated, but the steps stay the same.*

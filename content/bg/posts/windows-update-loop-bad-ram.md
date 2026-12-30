---
title:       "Windows 11 се обновява до безкрай? Първо проверете RAM паметта"
date:        2026-12-29
description: "Windows 11 непрекъснато инсталираше 25H2 (repair version), а DISM спираше с грешка 14098. Причината беше повредена RAM памет. Как я открих, стъпка по стъпка."
image:       "/images/posts/windows-update-loop-bad-ram/card.jpg"
tags:        ["windows", "ръководство", "sysadmin"]
categories:  ["guides"]
---

Windows 11 изтегля "Windows 11, version 25H2 (repair version)", рестартира се, проверява диска, връща всичко обратно и започва отначало. При лаптопа, който ме помолиха да поправя, причината се оказа повредена памет (RAM). Какво я издаде? Един-единствен грешен бит в системния регистър.

Докато не видях този бит, всичко приличаше на проблем в самия Windows и цели два дни търсих грешката там. По-долу ще намерите какво изпълних, какво получих и как изглежда добрият резултат, за да можете да сравните с Вашия компютър.

> Снимките са от Windows на английски, затова цитирам надписите така, както се виждат на екрана, а значението им е в скоби.

---

## Накратко

1. **Направете резервно копие** на файловете си на друг диск.
2. **Стартирайте теста на паметта в Windows.** Натиснете **Windows + R**, напишете `mdsched.exe`, натиснете Enter и разрешете рестартирането.
3. **Пуснете [Memtest86+](https://memtest.org/) за поне един пълен цикъл.** Програмата се стартира от USB памет. Дори само една грешка означава, че компютърът има хардуерен проблем.
4. **Поправяйте Windows едва тогава, когато и двата теста приключат без грешки.**

> **Редът е важен.** При поправката Windows зарежда файловете в паметта и след това ги записва обратно на диска. Ако паметта промени някой бит, самата поправка може да повреди още файлове.

---

## Симптомите

- Windows Update предлага **Windows 11, version 25H2 (repair version)** отново и отново.
- Компютърът се рестартира, проверява диска, отменя обновяването и започва отначало.
- DISM спира на около 55% с `Error: 14098`.
- В логовете се срещат `0x800f0831` или `0x80073712`.
- Поправката на Windows от ISO файл е неуспешна, а логът ѝ завършва с `0xC190011F`.
- В Event Viewer (преглед на събития) има събития от **Ntfs** с номера **55** и **131** за диск C:.

Нито един от тези симптоми сам по себе си не доказва, че паметта е повредена. Ако обаче няколко от тях се появяват отново след всяка поправка, проверете я.

{{< window src="/images/posts/windows-update-loop-bad-ram/01-repair-version-loop.png" title="Settings" alt="Windows Update с надпис Working on updates и Windows 11, version 25H2 (repair version), Downloading - 1%" caption="Обновяването, което така и не завърши. Не открих страница на Microsoft, която да обяснява какво представлява repair version." >}}

Лаптопът е ThinkPad T14s Gen 1 (Intel) с процесор i5-10210U, 16 GB памет и 1 TB NVMe SSD.

---

## Стъпка 1 - Проверете диска и файловата система

1. Натиснете бутона Start с десния бутон на мишката и отворете **Terminal (Admin)**.
2. Поставете тези редове и натиснете Enter. Те само четат информация и не променят нищо.

{{< code-file src="/files/windows-update-loop-bad-ram/01-drive-and-filesystem.ps1" lang="powershell" >}}

**При мен:** дискът изглеждаше здрав, с износване 0 и температура 42 градуса. Двата брояча за грешки бяха празни. Това означава, че дискът не съобщава стойност, а не че грешките са нула. Нямаше грешки от `disk` и `stornvme`, но от Ntfs имаше много:

{{< terminal title="Administrator: Terminal" caption="Две от събитията на Ntfs. Повреденият файл е част от Windows Update." bad="cannot be corrected|contains a corrupted file record" >}}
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

Windows съобщаваше за този запис още от 2 декември. На 1 декември повреденият запис беше друг, за файл на Adobe Acrobat. Командата показва само последните 30 събития, така че може да е имало и по-ранни.

Последният ред отговори `Volume - C: is NOT Dirty` (дискът не е отбелязан за проверка), въпреки че файловата система беше повредена. Не разчитайте само на този отговор.

**Добър резултат:** ниско износване и нито едно събитие от `disk`, `stornvme` или `Ntfs`.

---

## Стъпка 2 - Стартирайте DISM и sfc

1. В **Terminal (Admin)** стартирайте DISM. Той поправя component store, мястото, където Windows пази файловете за своите обновявания:

```powershell
DISM /Online /Cleanup-Image /RestoreHealth
```

2. След това проверете системните файлове:

```powershell
sfc /scannow
```

**При мен:** sfc откри повредени файлове и ги поправи. DISM обаче всеки път спираше на 54,9%.

{{< terminal title="Administrator: Terminal" caption="DISM винаги спираше на едно и също място." bad="Error: 14098" >}}
PS C:\> DISM /Online /Cleanup-Image /RestoreHealth
[...]
Image Version: 10.0.26200.9457
[...]
Error: 14098
{{< /terminal >}}

Изчистих и временните файлове на Windows Update. При мен това нямаше траен ефект, но ако желаете да опитате, изпълнете командите в **Command Prompt**, стартиран като администратор:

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

Докато тези услуги са спрени, страницата на Windows Update показва "Something went wrong" (нещо се обърка). Надписът изчезва, когато ги стартирате отново.

**Добър резултат:** DISM стига до 100% и завършва успешно, а sfc не открива грешки.

---

## Стъпка 3 - Проверете диска, докато Windows не работи

1. Отворете **Settings > System > Recovery** (възстановяване) и до **Advanced startup** натиснете **Restart now**.
2. Изберете **Troubleshoot > Advanced options > Command Prompt**.
3. Проверете коя е буквата на диска с Windows, защото тук тя невинаги е C:. Напишете `dir C:\` и потърсете папката `Windows`. Ако я няма, опитайте с `D:` и така нататък.
4. Проверете файловата система на този диск:

```bat
chkdsk C: /f
```

5. Когато се върнете в Windows, направете още една проверка в **Terminal (Admin)**:

```powershell
chkdsk C: /scan
```

**При мен:** и двете проверки не откриха проблеми. Първата съобщи и че няма достъп до лога със събитията, а втората отчете 0 KB в повредени сектори. Събитие 98 вече показваше, че диск C: е изправен. Стартирах DISM отново и получих същото, 54,9% и грешка 14098.

**Добър резултат:** двете проверки не откриват проблеми и след тях DISM завършва успешно.

---

## Стъпка 4 - Поправете Windows от ISO файл

1. Изтеглете ISO файл с Windows 11 от Microsoft и го отворете с двойно щракване.
2. От появилия се диск стартирайте `setup.exe` и изберете да запазите файловете и приложенията си.

Логото скоро изчезна и няколко минути изглеждаше, че не се случва нищо. Инсталацията обаче продължаваше във фонов режим. Дали още работи, ще разберете с тази команда:

```powershell
Get-Process setup*,SetupHost,SetupPrep
```

**При мен:** инсталацията прекъсна на около 30% и върна всичко обратно. В Microsoft Q&A друг потребител описва [същото прекъсване на 30%](https://learn.microsoft.com/en-us/answers/questions/6008451/windows-11-25h2-cbs-component-store-inconsistency), но при него проблемът е решен с корекция в системния регистър и с по-ново обновяване. Един и същ симптом може да има различни причини.

**Добър резултат:** инсталацията завършва и отново виждате работния си плот, заедно с програмите си.

---

## Стъпка 5 - Прочетете логовете на инсталацията

1. Отворете `C:\Windows\Logs\MoSetup\BlueBox.log` и отидете в края му.

{{< terminal title="BlueBox.log" caption="Инсталацията не е отказала да продължи, а е прекъснала внезапно." bad="MOSETUP_E_PROCESS_CRASHED|0xC190011F" >}}
2026-12-27 21:07:01: Process exit code: [0x3]
2026-12-27 21:07:01: SetupHost process returned: [0x3], but SetupHostResult registry key was missing.
2026-12-27 21:07:01: SetupHost result missing... remapping [0x3] to MOSETUP_E_PROCESS_CRASHED.
2026-12-27 21:07:01: LaunchProcessInSession returned: [0xC190011F]
{{< /terminal >}}

2. Проверете за сривове по същото време в **Event Viewer > Windows Logs > Application**, събитие с номер 1000.

**При мен:** една секунда преди инсталацията се беше сринал и `TiWorker.exe`, в `cbscore.dll`, с код `0xc0000005`. TiWorker е частта от Windows, която инсталира обновяванията. Същият срив имаше и в 19:29 ч., почти сигурно по време на repair version. Щом две различни инсталации са прекъснали по един и същ начин, проблемът не беше в ISO файла.

**Добър резултат:** няма сривове на `TiWorker.exe` и `SetupHost.exe`.

Ако желаете да запазите копие на всички логове, използвайте [скрипт 06](/files/windows-update-loop-bad-ram/06-setup-logs-and-version-records.ps1). Windows Update може да изтрие оригиналите.

---

## Стъпка 6 - Открийте повредените пакети

1. В **Terminal (Admin)** поставете [този скрипт](/files/windows-update-loop-bad-ram/02-find-damaged-packages.ps1). Той не променя нищо в Windows, а само записва резултата във файл.

{{< code-file src="/files/windows-update-loop-bad-ram/02-find-damaged-packages.ps1" lang="powershell" >}}

2. Отворете `C:\cbs-check.txt`.

{{< terminal title="cbs-check.txt" caption="Два повредени пакета. Първият файл липсваше, а вторият беше с размер 0 байта." >}}
===== registered packages with a missing or empty file
Composition-Core-merged-Package~31bf3856ad364e35~amd64~~10.0.26100.9278.mum  state=112
Microsoft-Windows-Product-Data-Ge-26220-Version-EKB-Wrapper-Package~31bf3856ad364e35~amd64~~10.0.26100.9457.mum  state=112
{{< /terminal >}}

**Добър резултат:** под първото заглавие няма нищо.

> **При Вас имената ще бъдат други.** Имената в тази статия са от един конкретен компютър. Запишете си тези от Вашия файл и оттук нататък използвайте само тях.

---

## Стъпка 7 - Изтеглете здрави копия

1. Вижте последното число в името на пакета и намерете обновяването, с което е инсталиран. Microsoft описва как в [Fix Windows Update corruptions](https://learn.microsoft.com/en-us/troubleshoot/windows-server/installing-updates-features-roles/fix-windows-update-errors). При мен `9457` беше от [KB5129195](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5129195-windows-11-24h2-25h2-security-update), а `9278` от [KB5120998](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/08/kb5120998-windows-11-24h2-25h2-update).
2. Потърсете KB номера в [Microsoft Update Catalog](https://www.catalog.update.microsoft.com/) и проверете дали в заглавието са Вашата версия на Windows, `x64` и Вашето число.
3. Запазете `.msu` файловете в `C:\Fix2`.

{{< window src="/images/posts/windows-update-loop-bad-ram/03-update-catalog-details.png" title="Microsoft Update Catalog" alt="Update Details за 2026-09 Cumulative Update for Windows 11, version 25H2 for x64-based Systems (KB5129195) (26200.9457), размер 4933.5 MB" caption="Версията, x64, KB номерът и числото са в самото заглавие." >}}

Преди да продължите, проверете имената на файловете. Аз сгреших по два начина:

- **KB5043080.** В прозореца за изтегляне е и това по-старо обновяване. Два пъти изтеглих него вместо нужното.
- **ARM64.** Същото обновяване има и вариант за друг вид процесори. Ако компютърът Ви е с Intel или AMD, в името трябва да пише `x64`.

{{< figure src="/images/posts/windows-update-loop-bad-ram/02-wrong-arm64-download.png" alt="Папката C:\Fix2 с два файла: windows11.0-kb5129195-arm64 и windows11.0-kb5120998-x64" caption="Първият файл е грешен, защото е arm64, а не x64." >}}

4. Разархивирайте обновяванията и проверете файловете със [скрипт 03](/files/windows-update-loop-bad-ram/03-extract-good-copies.ps1). **Преди това заменете KB номерата и имената на пакетите в него с Вашите.** Най-важна е тази част, в която Вашият файл се сравнява с данните в подписания каталог, който вече е в Windows:

{{< code-file src="/files/windows-update-loop-bad-ram/03-extract-good-copies.ps1" lang="powershell" from="$same = " to="if ($same -and $listed)" >}}

**При мен:** резултатът беше еднакъв и за двата файла.

{{< terminal title="Administrator: Terminal" caption="И двата файла преминаха проверката. Името на пакета е в края на същия ред." ok="READY  same catalog: True  hash in catalog: True" >}}
READY  same catalog: True  hash in catalog: True  [...]
READY  same catalog: True  hash in catalog: True  [...]
{{< /terminal >}}

**Добър резултат:** `READY` за всеки файл. Това означава, че и двете проверки са успешни. Ако видите `MISMATCH`, `NOT FOUND` или `NO CATALOG`, спрете дотук.

---

## Стъпка 8 - Върнете файловете на мястото им

> **Внимание:** тази стъпка записва в `C:\Windows\servicing\Packages`. Първо направете пълно резервно копие. Използвайте само файлове, за които сте получили `READY`. **Ако все още не сте проверили паметта, спрете и преминете към стъпка 11.** Аз го направих в грешния ред.

1. Опитайте първо с DISM, като му посочите папката със здравите файлове:

```powershell
DISM /Online /Cleanup-Image /RestoreHealth /Source:C:\Packages /LimitAccess
```

**При мен:** отново грешка 14098 (`0x80073712`).

2. Копирайте файловете със [скрипт 04](/files/windows-update-loop-bad-ram/04-put-files-back.ps1), като и в него въведете Вашите имена. Той никога не заменя файл, в който има съдържание.

{{< code-file src="/files/windows-update-loop-bad-ram/04-put-files-back.ps1" lang="powershell" from="# never overwrite" to="robocopy $src" >}}

С [опцията `/B`](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy) robocopy копира в режим за резервни копия. Така записва в защитената папка, без да променя правата ѝ.

3. Рестартирайте и стартирайте DISM отново, както в стъпка 2.

**При мен:** `FIXED` и за двата файла (1684 и 827 байта). DISM стигна до 55,0% и отново спря, но в лога вече имаше разлика:

{{< terminal title="CBS.log" caption="Двата файла вече не се отчитат като повредени. Остана един повреден запис за версия." bad="CorruptWinners" ok="Total Detected Corruption:	0" >}}
2026-12-27 22:40:10, Info                  CBS    Total Detected Corruption:	2
[...]
2026-12-27 22:51:10, Error                 CSI    0000000a@2026/12/27:20:51:10.542 (F) Attempting to mark store corrupt with category [l:14 ml:15]'CorruptWinners'[gle=0x80004005]
[...]
2026-12-27 22:51:11, Info                  CBS    Total Detected Corruption:	0
{{< /terminal >}}

Със [скрипт 05](/files/windows-update-loop-bad-ram/05-scan-component-store.ps1) ще получите съкратен вариант на този лог.

4. Проверете дали Windows може да прочете списъците с пакетите и функциите си:

```powershell
DISM /Online /Get-Packages /Format:Table
DISM /Online /Get-Features /Format:Table
```

**Добър резултат:** двата списъка се показват без грешка. При мен беше така, затова реших да опитам с инсталацията още веднъж.

---

## Стъпка 9 - Стартирайте инсталацията още веднъж

1. Стартирайте отново `setup.exe` от ISO файла, както в стъпка 4.

**При мен:** този път инсталацията премина 30%. Последното число, което видях, беше 59%, а след това се появи "Windows 11 installation has failed" (инсталирането на Windows 11 е неуспешно).

2. Отворете `C:\Windows\Logs\SetupDiag\SetupDiagResults.xml` и потърсете `ProfileName`. При мен там пишеше `UnknownDriverMigrationFailure`, а кой е файлът, показа логът на инсталацията:

{{< terminal title="setup-logs3.txt" caption="Липсваше файл от драйвер на Lenovo." bad="Error: 0x80070002" >}}
2026-12-28 00:40:44, Error                 SP         Failed to process migration of driver package C:\Windows\System32\DriverStore\FileRepository\udcdriver.inf_amd64_826dbf9bc6f0af78\udcdriver.inf. Error: 0x80070002[gle=0x0000007a]
2026-12-28 00:40:45, Error                 SP     Operation failed: Process Drivers for Migration. Error: 0x80070002[gle=0x000000b7]
{{< /terminal >}}

Дотук имаше повреди във файл на Acrobat, в два пакета на Windows, в драйвер и в записите за версиите. Те нямат нищо общо помежду си. Спрях с поправките и направих копие на целия диск с Acronis.

---

## Стъпка 10 - Обърнатият бит

1. В **Terminal (Admin)** стартирайте [скрипт 06](/files/windows-update-loop-bad-ram/06-setup-logs-and-version-records.ps1). Освен логовете, той преглежда и записите в системния регистър, в които е посочено коя версия на всеки компонент на Windows се използва.
2. Отворете `C:\setup-logs3.txt` и потърсете `version records`.

От проверените 20 864 записа само един наистина беше грешен:

{{< terminal title="setup-logs3.txt" caption="Един и същ компонент, записан два пъти. 64-битовият запис е верен, а 32-битовият е повреден." bad="default=[<0x11>0.0.26100.9278]" ok="default=[10.0.26100.9278]" >}}
bad=False  amd64_microsoft-windows-frameworkudk_31bf3856ad364e35_none_b91db5969c73058c\10.0  default=[10.0.26100.9278]
    10.0.26100.9278 = Binary 1
bad=True  wow64_microsoft-windows-frameworkudk_31bf3856ad364e35_none_c3725fe8d0d3c787\10.0  default=[<0x11>0.0.26100.9278]
    10.0.26100.9278 = Binary 1
20864 records checked
{{< /terminal >}}

На екрана грешната стойност изглеждаше като `0.0.26100.9278`, сякаш първата цифра липсва. Тя обаче не липсваше. На нейното място имаше `0x11`, управляващ символ, който не се вижда. Цифрата `1` се записва като `0x31`.

{{< bits a="31" a-label="Трябва да е" b="11" b-label="Записано е" alt="В двоичен вид 0x31 е 0011 0001, а 0x11 е 0001 0001. Различава се само третият бит отляво, който от 1 е станал 0." caption="Един бит от осем. Това беше цялата разлика между вярната и повредената стойност." >}}

Ако в някоя програма има грешка, тя би записала друга версия или изобщо нищо. Едва ли би променила един-единствен бит в един символ. При повредена памет се случва точно това.

Следата беше пред мен от самото начало. Още първата вечер, преди да заменя каквото и да е, в лога имаше `CorruptWinners` за същия този компонент, но тогава не знаех какво означава.

> **Не поправяйте всичко, отбелязано с `bad=True`.** Скриптът показва така и много здрави записи, например подготвени, но неинсталирани функции и части от .NET.

[Скрипт 07](/files/windows-update-loop-bad-ram/07-show-the-flipped-bit.ps1) показва кодовете на символите в един запис. В този вид не съм го изпълнявал, защото прочетох символа от вече запазения файл.

---

## Стъпка 11 - Проверете паметта

1. Натиснете **Windows + R**, напишете `mdsched.exe` и изберете рестартиране веднага.

**При мен:** грешка още на 10% от теста.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/05-windows-memory-diagnostic-errors.jpg" alt="Windows Memory Diagnostics Tool, изпълнени 10% от теста, с жълт надпис Hardware problems were detected" caption="Hardware problems were detected означава, че е открит хардуерен проблем. Този тест е част от самия Windows." >}}

2. Стартирайте компютъра от USB памет с [Memtest86+](https://memtest.org/) и изчакайте поне един пълен цикъл. Използвах версия 7.00. На сайта има по-нова, както и обяснение какво да направите, ако Secure Boot не позволява стартирането ѝ.

**При мен:** тестът откри грешка за по-малко от три минути. На втората снимка е лаптопът от стъпка 12 след един час.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/06-memtest-fail-old-laptop.jpg" alt="Memtest86+ на стария лаптоп с голям червен надпис FAIL: време 0:02:32, 1 грешка" src2="/images/posts/windows-update-loop-bad-ram/11-memtest-pass-new-laptop.jpg" alt2="Memtest86+ на другия лаптоп с голям зелен надпис PASS: време 1:00:44, 1 пълен цикъл, 0 грешки" caption="Старият лаптоп след 2:32 минути и другият след 1:00:44 часа." >}}

Под червения надпис се вижда и самата грешка. На адрес `0001585e5fc0` тестът е очаквал `ffffffffffffffff`, а е прочел `ffffff7fffffffff`. Отново е сгрешен само един бит, но на друго място в сравнение с този от регистъра.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/07-memtest-failing-bit.jpg" alt="Memtest86+ на стария лаптоп: адрес 0001585e5fc0 (5.37GB), очаквано ffffffffffffffff, прочетено ffffff7fffffffff" caption="Цифрата 7 сред буквите f показва, че един бит е 0, а трябва да е 1." >}}

Оставих теста да продължи. Грешките станаха повече от 19, след което лаптопът се рестартира сам.

**Добър резултат:** `Pass: 1` или повече и `Errors: 0`.

При повечето настолни компютри и при много лаптопи на този етап просто ще смените паметта. При този модел тя е [запоена на дънната платка и няма слотове](https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_T14s_Gen_1_Intel/ThinkPad_T14s_Gen_1_Intel_Spec.PDF). С `bcdedit` можете да укажете на Windows да не използва повредените адреси, но [от Windows 10 2004 насам той може да не се съобрази със списъка](https://www.memtest86.com/blacklist-ram-badram-badmemorylist.html). Освен това грешките ставаха все повече, затова не опитах.

> **Търсите друг лаптоп?** В ръководството [Как да купите лаптоп втора употреба](/posts/how-to-buy-used-laptop/) ще видите какво да проверите, преди да платите, включително и паметта.

---

## Стъпка 12 - Преместете SSD диска в друг лаптоп

1. Първо проверете паметта и на другия компютър. При мен това беше ThinkPad T490s с процесор i5-8365U и 16 GB памет.

{{< laptop src="/images/posts/windows-update-loop-bad-ram/10-memtest-new-laptop-start.jpg" alt="Memtest86+ на другия лаптоп в началото: време 0:01:24, състояние Testing, 0 пълни цикъла, 0 грешки" caption="Минута и половина без грешки все още не е доказателство. Изчакайте да се появи Pass: 1." >}}

2. Ако дискът е криптиран с BitLocker, намерете ключа за възстановяване, преди да го преместите. Възможно е Windows да го поиска на другия компютър.
3. Преместете диска и стартирайте Windows.
4. Изчакайте Windows Update да приключи.
5. Стартирайте отново DISM и sfc, както в стъпка 2.

**При мен:** едно голямо обновяване се инсталира за почти два часа, с няколко рестартирания. DISM стигна до 100% и завърши успешно, версията вече беше 10.0.26200.10251, а sfc не откри грешки. Windows се активира автоматично и не се наложи да го инсталирам наново.

{{< window src="/images/posts/windows-update-loop-bad-ram/09-updates-working-again.png" title="Settings" alt="Windows Update с надпис Updates in progress: предлага се Windows 11, version 26H2, а обновяването за сигурност на .NET Framework KB5137282 се изтегля" caption="Отново само обичайните обновявания, а repair version вече не е в списъка." >}}

Остана един проблем. Windows Hello се отваряше като празен прозорец, защото заедно с диска бяха пренесени и старите данни за вход.

{{< window src="/images/posts/windows-update-loop-bad-ram/12-windows-hello-blank.png" title="Settings" alt="Празен прозорец Windows Hello setup върху настройките за вход в Settings" caption="Прозорецът за настройка на Windows Hello, в който няма нищо." >}}

Проблемът се реши, когато [премахнах PIN кода и създадох нов](https://learn.microsoft.com/en-us/answers/questions/4379239/windows-hello-not-working-fingerprint-sensor-setup).

---

## С какво бих започнал следващия път

С теста на паметта. Оставих го за накрая и това беше моята грешка. На теста в Windows му бяха необходими само минути, за да открие проблема, и щеше да ми спести два дни.

Имаше два признака, които трябваше да ме насочат по-рано:

- **Повреди на места без връзка помежду им.** В рамките на два дни Windows съобщи за повреден файл на Acrobat и за повреден пакет на Windows. Едно неуспешно обновяване не прави това.
- **Поправки без траен резултат.** И sfc, и chkdsk показаха, че всичко е наред, но следващата стъпка пак беше неуспешна.

Бих направил и резервното копие преди първата поправка. Аз го направих едва след втората.

---

## Добре е да знаете

- **Не мога да докажа, че паметта е повредила всички файлове.** Това обяснява всичко, което видях, но вече няма как да бъде проверено.
- **Възможно е проблемът да не е само в чиповете памет.** Лаптопът се рестартира по време на теста, така че причината може да е и в дънната платка или в процесора.
- **Двучасовото обновяване вероятно е било repair version.** Номерът му съвпада с този на инсталационните файлове, но не проверих историята на обновяванията.
- **Скриптовете са писани за един конкретен компютър.** Прочетете ги, преди да ги използвате. В номера 03, 04 и 07 са записани имената на неговите пакети. По-късно направих проверката в номер 03 по-строга и след това не съм го изпълнявал отново.

---

## Кодове на грешките

| Код | Къде го видях | Какво означаваше тук |
|---|---|---|
| `14098` | DISM | Повреден component store |
| `0x800f0831` | CBS лог, лог на инсталацията | Файл от пакет е празен или липсва |
| `0x80073712` | DISM с моите файлове | Component store все още е повреден |
| `0xC190011F` | BlueBox.log | Инсталацията се е сринала |
| `0xc0000005` | Лог Application | Срив на `TiWorker.exe` в `cbscore.dll` |
| `0x80070002` | Лог на инсталацията, SetupDiag | Липсва файл от драйвер |
| Ntfs 55 | Лог System | Повреден запис за файл на диск C: |
| Ntfs 131 | Лог System | Windows не може да поправи файловата система, докато работи |
| Ntfs 98 | Лог System | Първо изисква проверка извън Windows, а по-късно отчита, че C: е изправен |

---

## Източници

Всички са на английски.

- [Fix Windows Update corruptions and installation failures](https://learn.microsoft.com/en-us/troubleshoot/windows-server/installing-updates-features-roles/fix-windows-update-errors), Microsoft: кодовете на грешките и как да намерите и използвате здрави копия
- [Грешка 0x800F0831](https://learn.microsoft.com/en-us/troubleshoot/windows-server/installing-updates-features-roles/troubleshoot-windows-update-installation-error-corruption), Microsoft
- [Repair a Windows Image](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/repair-a-windows-image?view=windows-11), Microsoft: DISM с `/Source` и `/LimitAccess`
- [robocopy](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy), Microsoft
- [KB5129195](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/09/kb5129195-windows-11-24h2-25h2-security-update) и [KB5120998](https://support.microsoft.com/en-us/servicing/os/windows-11/2026/08/kb5120998-windows-11-24h2-25h2-update), Microsoft
- [Същото прекъсване на 30% при друг компютър](https://learn.microsoft.com/en-us/answers/questions/6008451/windows-11-25h2-cbs-component-store-inconsistency), Microsoft Q&A
- [Празен прозорец на Windows Hello](https://learn.microsoft.com/en-us/answers/questions/4379239/windows-hello-not-working-fingerprint-sensor-setup), Microsoft Q&A
- [Характеристики на ThinkPad T14s Gen 1 (Intel)](https://psref.lenovo.com/syspool/Sys/PDF/ThinkPad/ThinkPad_T14s_Gen_1_Intel/ThinkPad_T14s_Gen_1_Intel_Spec.PDF), Lenovo
- [Блокиране на повредени адреси в паметта](https://www.memtest86.com/blacklist-ram-badram-badmemorylist.html), PassMark
- [Memtest86+](https://memtest.org/)

---

*Поправката е направена от 27 до 29 декември 2026 г. на Windows 11 25H2, с Memtest86+ 7.00. Ако екраните Ви изглеждат малко различно, Windows вероятно е обновен.*

# Blog screenshots

Real Conversations screenshots against a fake chatrix.one, on the office NUC
(Proxmox CT 140 `android-test`, shared with the app audit; notes in
intel-nuc/ANDROID-TEST-CT.md). Nothing here touches the real chatrix.one.

How it fits together:

- `server-setup.sh` (CT, root): ejabberd 26.09 with production's modules on
  127.0.0.1 (5322, 5323, 5443), and a DNS on 127.0.0.2 that fakes only the
  XMPP records of chatrix.one. The website chatrix.one stays real.
  Accounts: maria, ivan, elena, georgi, petar (`/srv/blog-screens/accounts`).
- `emu.sh` (CT, user audit): the blog phones `blog-a` (and `blog-b` for two-phone
  steps), Android 17 AOSP, Pixel 7 size, clean status bar via demo mode.
- `ui.py` (CT, user audit): tap, type, wait, screenshot, log in.
- `conversations-guide.sh` (CT, root): all pictures of the Conversations guide in one
  go, as a new user (`en|bg start`, then `en|bg chat`; about 4 minutes a language).
  `welcome-bot.py` plays the welcome bot for it.
- `motion.py`: trims gesture films to the movement and its result, and refuses
  one that ends too early (`motion.py check *.webp`). Tests: `test_motion.py`
  (needs Pillow).
- `windows-net.sh` (CT, root): lets the Windows VM (Proxmox VM 150), and nothing
  else, reach the fake chatrix.one; `start nosite` also fakes the name itself.
- `win.py` (NUC host, root): clicks, types and takes pictures in the Windows VM.
- `sync-to-nuc.sh` (chatrix.eu, root): copies the ejabberd program and these
  scripts into the CT.

A session:

```bash
ssh nuc pct start 140
tools/screenshots/sync-to-nuc.sh
ssh nuc 'pct exec 140 -- bash /srv/blog-screens/tools/server-setup.sh'
ssh nuc 'pct exec 140 -- su audit -s /bin/bash -c "cd /srv/blog-screens/tools && ./emu.sh start a && ./emu.sh tidy"'
# ... ui.py steps, ui.py shot <name> ...
ssh nuc 'pct exec 140 -- su audit -s /bin/bash -c "/srv/blog-screens/tools/emu.sh stop"'
ssh nuc 'pct exec 140 -- systemctl stop blog-xmpp blog-dns'; ssh nuc pct stop 140
```

Shots land in `/srv/blog-screens/runs/shots/` (full size plus a 360 px preview).
Conversations comes from F-Droid (x86_64 build, signed by Daniel Gultsch,
certificate SHA-256 9c2e57c8...6ccf86).

Windows session (VM 150 `win11-shots`; notes in intel-nuc/WINDOWS-VM.md):

```bash
ssh nuc 'pct start 140; qm start 150'
ssh nuc 'pct exec 140 -- bash /srv/blog-screens/tools/server-setup.sh'
ssh nuc 'pct exec 140 -- bash /srv/blog-screens/tools/windows-net.sh start nosite'
# in Windows (qm guest exec): DNS server 10.10.99.40, and once the test
# certificate (/srv/blog-screens/xmpp/conf/cert.pem) into LocalMachine\\Root
ssh nuc '/root/windows-vm/win.py click:400,300 type:hello wait:1 shot:name'
# after: DNS back to 9.9.9.9, windows-net.sh stop, stop CT 140
```

Linux Mint session (Dino calls, December 2026): a temporary VM started from the
live ISO, driven with the same tools: `VMID=<id> win.py ...` and
`VM_MAC=<its network card> windows-net.sh start nosite`. The phone answers with a
film as its front camera: `CAMERA=<film.mp4> emu.sh start c 5554`. What we learned:

- The sound card of the VM stalls and then Dino sends no sound at all. Make a
  null sink with `pactl` and set it as the default speaker before the call.
- With a simulated webcam (PipeWire or v4l2loopback) Dino sent the picture or
  nothing, never picture and sound together. A voice call works in full. Not
  tested with a real webcam.
- Closing the call screen on the phone does not end the call: the next one is
  declined. `am force-stop eu.siacs.conversations` clears it.

Use `nosite` for every login except when the real website must be in the picture:
some apps ask the website how to connect and would reach the real server.

## Webchat (Converse.js) in a real browser

- `webchat.sh push` (on chatrix.eu) copies the live page of https://chatrix.one/webchat/ into the CT;
  `webchat.sh start en|bg [WxH]` / `stop` runs it in Chromium against the test server.
  The browser resolves nothing outside, so a test login cannot reach the real server.
- `webchat.py <steps>` clicks and types; `webchat-guide.sh en|bg` takes all pictures of the guide.

## Terminal programs

- `term.sh start [COLSxROWS]` opens Alacritty + tmux in a private network where only the test
  server exists (as chatrix.one). It refuses to start when an outside address answers.
  Do not go back to `IPAddressDeny=`: it does nothing in this container (tried 2026-12-25).
- `profanity-guide.sh en|bg` takes all pictures of the Profanity guide with the files that the
  guide offers for download. Copy them first:
  `tar -cz -C static/files profanity | ssh nuc 'pct exec 140 -- tar -xz -C /srv/blog-screens/tools'`

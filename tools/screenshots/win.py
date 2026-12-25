#!/usr/bin/env python3
"""Runs on the NUC host as root: mouse, keyboard and pictures of the Windows VM
(Proxmox VM 150 win11-shots), through QEMU's own control socket.

win.py step [step ...]; steps run in order:
  click:X,Y  rclick:X,Y  dbl:X,Y  move:X,Y  scroll:N (minus = down)
  drag:X1,Y1,X2,Y2
  type:TEXT (US keyboard, ASCII)   key:ctrl-l (qcodes joined with -)
  wait:SECONDS   shot:NAME (PNG in /root/windows-vm/shots)
Positions are pixels of the 1280x800 screen.
"""
import json
import os
import re
import socket
import sys
import time

VMID = int(os.environ.get("VMID", "150"))  # 160 = the temporary Linux Mint VM
SOCK = f"/var/run/qemu-server/{VMID}.qmp"
SHOTS = "/root/windows-vm/shots"
W, H = 1280, 800
PLAIN = {" ": "spc", "-": "minus", "=": "equal", "[": "bracket_left", "]": "bracket_right",
         ";": "semicolon", "'": "apostrophe", "`": "grave_accent", "\\": "backslash",
         ",": "comma", ".": "dot", "/": "slash", "\n": "ret", "\t": "tab"}
SHIFT = {"_": "minus", "+": "equal", "{": "bracket_left", "}": "bracket_right", ":": "semicolon",
         '"': "apostrophe", "~": "grave_accent", "|": "backslash", "<": "comma", ">": "dot",
         "?": "slash", **dict(zip("!@#$%^&*()", "1234567890"))}


def keys_for(ch):
    if ch.isascii() and ch.isalnum():
        return ["shift", ch.lower()] if ch.isupper() else [ch]
    if ch in PLAIN:
        return [PLAIN[ch]]
    if ch in SHIFT:
        return ["shift", SHIFT[ch]]
    raise SystemExit(f"cannot type {ch!r}: ASCII only")


class Vm:
    """One short connection per command: Proxmox needs the same socket."""

    def cmd(self, name, **args):
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(20)
            s.connect(SOCK)
            f = s.makefile("rw")
            f.readline()
            for c in ({"execute": "qmp_capabilities"}, {"execute": name, "arguments": args}):
                f.write(json.dumps(c) + "\n")
                f.flush()
                while True:
                    r = json.loads(f.readline())
                    if "error" in r:
                        raise SystemExit(f"{name}: {r['error']['desc']}")
                    if "return" in r:
                        break

    def move(self, x, y):
        if not (0 <= x < W and 0 <= y < H):
            raise SystemExit(f"{x},{y} is outside the {W}x{H} screen")
        self.cmd("input-send-event", events=[
            {"type": "abs", "data": {"axis": a, "value": round(v * 32767 / (m - 1))}}
            for a, v, m in (("x", x, W), ("y", y, H))])
        time.sleep(0.1)

    def button(self, name, states=(True, False)):
        for down in states:
            self.cmd("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": name}}])
            time.sleep(0.05)

    def press(self, names):
        self.cmd("send-key", keys=[{"type": "qcode", "data": n} for n in names], **{"hold-time": 30})
        time.sleep(0.06)


def run(vm, step):
    kind, _, arg = step.partition(":")
    if kind in ("click", "rclick", "dbl", "move"):
        vm.move(*(int(v) for v in arg.split(",")))
        for _ in range({"move": 0, "dbl": 2}.get(kind, 1)):
            vm.button("right" if kind == "rclick" else "left")
    elif kind == "drag":
        x1, y1, x2, y2 = (int(v) for v in arg.split(","))
        vm.move(x1, y1)
        vm.button("left", (True,))
        for i in range(1, 9):
            vm.move(x1 + (x2 - x1) * i // 8, y1 + (y2 - y1) * i // 8)
        vm.button("left", (False,))
    elif kind == "scroll":
        for _ in range(abs(int(arg))):
            vm.button("wheel-up" if int(arg) > 0 else "wheel-down")
    elif kind == "type":
        for ch in arg:
            vm.press(keys_for(ch))
    elif kind == "key":
        vm.press(arg.split("-"))
    elif kind == "wait":
        time.sleep(float(arg))
    elif kind == "shot":
        if not re.fullmatch(r"[a-z0-9-]+", arg):
            raise SystemExit(f"bad picture name {arg!r}")
        vm.cmd("screendump", filename=f"{SHOTS}/{arg}.png", format="png")
    else:
        raise SystemExit(f"unknown step {step!r}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for s in sys.argv[1:]:
        run(Vm(), s)

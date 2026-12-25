#!/usr/bin/env python3
"""Drive the webchat browser of webchat.sh (NUC CT 140, user audit).
Run with /srv/blog-screens/venv/bin/python (needs aiohttp).

  webchat.py step [step ...]
    click:<css>          click the middle of the first visible match
    text:<words>         click the smallest visible element with this text
    type:<text>          type where the cursor is      key:<Enter|Escape|Tab>
    field:<css>          like click, and select what is already in it
    reload               load the page again
    away                 move the mouse off the page (hides tooltips)
    wait:<seconds>       until:<css>  wait until it is visible (20 s)
    gone:<css>           wait until it is no longer visible (20 s)
    js:<expression>      print the result
    console:<seconds>    print warnings and errors of the page for so long
    allow                say yes to notifications, as if the reader clicked Allow
    shot:<name>          the whole browser window -> runs/shots/<name>.png
    page:<name>          only the page, without the browser's bar
"""
import asyncio
import base64
import json
import subprocess
import sys

import aiohttp

SHOTS = "/srv/blog-screens/runs/shots"
FIND = """(()=>{const vis=e=>{const r=e.getBoundingClientRect();
 return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
 const q=%s,by=%s;let l;
 if(by==='css')l=[...document.querySelectorAll(q)].filter(vis);
 else l=[...document.querySelectorAll('body *')].filter(e=>vis(e)&&e.textContent.trim()===q)
   .sort((a,b)=>a.querySelectorAll('*').length-b.querySelectorAll('*').length);
 if(!l.length)return null;l[0].scrollIntoView({block:'nearest'});
 const r=l[0].getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()"""


class Page:
    def __init__(self, ws):
        self.ws, self.n = ws, 0

    async def call(self, method, **params):
        self.n += 1
        await self.ws.send_json({"id": self.n, "method": method, "params": params})
        async with asyncio.timeout(30):
            while True:
                m = json.loads((await self.ws.receive()).data)
                if m.get("id") == self.n:
                    if "error" in m:
                        raise RuntimeError(m["error"])
                    return m["result"]

    async def console(self, seconds):
        await self.call("Runtime.enable")
        end = asyncio.get_running_loop().time() + seconds
        while (left := end - asyncio.get_running_loop().time()) > 0:
            try:
                m = json.loads((await asyncio.wait_for(self.ws.receive(), left)).data)
            except TimeoutError:
                break
            if m.get("method") == "Runtime.consoleAPICalled" and m["params"]["type"] in ("error", "warning"):
                a = [str(x.get("value") or x.get("description") or "") for x in m["params"]["args"]]
                print(m["params"]["type"], " ".join(a)[:400])

    async def js(self, code):
        r = await self.call("Runtime.evaluate", expression=code, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", "js error"))
        return r["result"].get("value")

    async def find(self, q, by="css"):
        return await self.js(FIND % (json.dumps(q), json.dumps(by)))

    async def click(self, q, by="css"):
        p = await self.until(q, by)
        for t in ("mouseMoved", "mousePressed", "mouseReleased"):
            await self.call("Input.dispatchMouseEvent", type=t, x=p[0], y=p[1],
                            button="none" if t == "mouseMoved" else "left", clickCount=1)

    async def until(self, q, by="css", want=True):
        for _ in range(80):
            p = await self.find(q, by)
            if bool(p) == want:
                return p
            await asyncio.sleep(0.25)
        raise SystemExit(f"{'not found' if want else 'still there'}: {q}")


KEYS = {"Enter": 13, "Escape": 27, "Tab": 9}


async def main(steps):
    async with aiohttp.ClientSession() as s:
        async with s.get("http://127.0.0.1:9333/json") as r:
            url = next(t["webSocketDebuggerUrl"] for t in await r.json(content_type=None)
                       if t["type"] == "page")
        async with s.ws_connect(url, max_msg_size=0) as ws:
            p = Page(ws)
            for step in steps:
                do, _, arg = step.partition(":")
                if do == "click":
                    await p.click(arg)
                elif do == "text":
                    await p.click(arg, "text")
                elif do == "type":
                    await p.call("Input.insertText", text=arg)
                elif do == "key":
                    k = dict(key=arg, code=arg, windowsVirtualKeyCode=KEYS[arg])
                    await p.call("Input.dispatchKeyEvent", type="keyDown",
                                 **(k | ({"text": "\r"} if arg == "Enter" else {})))
                    await p.call("Input.dispatchKeyEvent", type="keyUp", **k)
                elif do == "field":
                    await p.click(arg)
                    await p.js("document.activeElement.select()")
                elif do == "reload":
                    await p.call("Page.reload")
                    await asyncio.sleep(2)
                elif do == "away":
                    await p.call("Input.dispatchMouseEvent", type="mouseMoved", x=1, y=1)
                    subprocess.run(["xdotool", "mousemove", "10000", "10000"],
                                   env={"DISPLAY": ":7"}, check=True)
                    await asyncio.sleep(0.5)
                elif do == "wait":
                    await asyncio.sleep(float(arg))
                elif do in ("until", "gone"):
                    await p.until(arg, want=do == "until")
                elif do == "js":
                    print(json.dumps(await p.js(arg), ensure_ascii=False, indent=1))
                elif do == "console":
                    await p.console(float(arg))
                elif do == "allow":
                    await p.call("Browser.grantPermissions", origin="https://chatrix.one",
                                 permissions=["notifications"])
                elif do == "shot":
                    subprocess.run(["import", "-display", ":7", "-window", "root", f"{SHOTS}/{arg}.png"], check=True)
                elif do == "page":
                    r = await p.call("Page.captureScreenshot", format="png")
                    open(f"{SHOTS}/{arg}.png", "wb").write(base64.b64decode(r["data"]))
                else:
                    raise SystemExit(f"unknown step: {step}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    asyncio.run(main(sys.argv[1:]))

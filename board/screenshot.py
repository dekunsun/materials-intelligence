"""Capture a PNG of one board view with headless Chrome. Used for the figure in the README.

Start the board first, then run this script:

    .venv/bin/streamlit run board/app.py --server.port 8502 --server.headless true
    .venv/bin/python board/screenshot.py overview en board/overview.png

The script starts its own headless Chrome with a throwaway profile, opens the view, waits until
Streamlit has drawn it, sizes the window to the page's full height and saves the screenshot.
It needs Google Chrome; the only Python package it uses is websockets, which Streamlit already installs.
"""

from __future__ import annotations

import asyncio
import base64
import json
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from websockets.asyncio.client import connect

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DEBUG_PORT = 9333
WIDTH = 1280  # CSS pixels; the image is saved at 2x for sharp text
# Height of the page content: Streamlit scrolls inside its own container, so measure the content block
# (without its bottom padding) rather than the window. Returns 0 until the view has been drawn.
PAGE_HEIGHT_JS = """(() => {
  const main = document.querySelector('[data-testid="stMain"]');
  if (!main || main.innerText.trim().length < 200 || document.querySelector('[data-testid="stSkeleton"]')) return 0;
  const block = main.querySelector('[data-testid="stMainBlockContainer"]') || main;
  const bottom = block.getBoundingClientRect().bottom + main.scrollTop - parseFloat(getComputedStyle(block).paddingBottom);
  return Math.ceil(bottom) + 32;
})()"""
# Streamlit's own "Deploy" toolbar is not part of the board.
HIDE_TOOLBAR_JS = "document.querySelectorAll('[data-testid=stToolbar]').forEach(e => e.style.display = 'none')"


async def capture(url: str, out: Path) -> None:
    with tempfile.TemporaryDirectory() as profile:
        chrome = subprocess.Popen(
            [CHROME, "--headless=new", "--hide-scrollbars", "--no-first-run", f"--user-data-dir={profile}",
             f"--remote-debugging-port={DEBUG_PORT}", f"--window-size={WIDTH},900", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            ws_url = None
            for _ in range(50):  # wait for Chrome's debugging endpoint
                try:
                    pages = json.load(urllib.request.urlopen(f"http://127.0.0.1:{DEBUG_PORT}/json"))
                    ws_url = next(p["webSocketDebuggerUrl"] for p in pages if p["type"] == "page")
                    break
                except Exception:
                    await asyncio.sleep(0.2)
            if ws_url is None:
                raise SystemExit("Chrome did not start")
            ws = await connect(ws_url, max_size=None)  # no size limit: the screenshot comes back as one message
            next_id = 0

            async def send(method: str, **params):
                nonlocal next_id
                next_id += 1
                await ws.send(json.dumps({"id": next_id, "method": method, "params": params}))
                while True:  # skip events until the reply to this call arrives
                    msg = json.loads(await ws.recv())
                    if msg.get("id") == next_id:
                        return msg.get("result", {})

            async def set_size(height: int) -> None:
                await send("Emulation.setDeviceMetricsOverride", width=WIDTH, height=height, deviceScaleFactor=2, mobile=False)

            await set_size(900)
            await send("Page.navigate", url=url)
            height = 0
            for _ in range(60):  # up to 30 s for Streamlit to draw the view
                await asyncio.sleep(0.5)
                value = (await send("Runtime.evaluate", expression=PAGE_HEIGHT_JS, returnByValue=True))["result"].get("value")
                if value and value == height:  # drawn, and the height has stopped changing
                    break
                height = value or 0
            if not height:
                raise SystemExit(f"The board did not render at {url}. Is it running?")
            await set_size(int(height))
            await send("Runtime.evaluate", expression=HIDE_TOOLBAR_JS)
            await asyncio.sleep(1.5)  # let the layout settle at the new size
            png = (await send("Page.captureScreenshot", format="png"))["data"]
            out.write_bytes(base64.b64decode(png))
            await ws.close()
            print(f"saved {out} ({WIDTH} x {int(height)} CSS px at 2x)")
        finally:
            chrome.terminate()
            chrome.wait()


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: screenshot.py <overview|direction|decisions|modules> <en|zh> <out.png>")
    view, lang, out = sys.argv[1:]
    asyncio.run(capture(f"http://localhost:8502/?view={view}&lang={lang}", Path(out)))

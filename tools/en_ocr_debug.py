"""Dump every OCR box the EN pipeline's own recognizer reads on a screen.

Runs MaaFramework's OCR (same PP-OCR models the pipeline loads) over a live
capture or a saved PNG, so the text Maa-HBR will actually see is visible in
about a second instead of a 30 s task run:

    python tools/en_ocr_debug.py                       # live screen, full frame
    python tools/en_ocr_debug.py shot.png              # offline
    python tools/en_ocr_debug.py shot.png 294 553 199 167   # offline, inside roi

Prints: text | box(x,y,w,h) | score, top-to-bottom.
"""

import sys
from pathlib import Path

import numpy as np
from maa.controller import Win32Controller, MaaWin32ScreencapMethodEnum
from maa.pipeline import JOCR
from maa.tasker import Tasker
from maa.resource import Resource
from maa.toolkit import Toolkit

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(r"C:\Users\Primary\AppData\Local\Temp\opencode")


def live_controller():
    Toolkit.init_option(str(OUT / "maa-test"))
    win = next(w for w in Toolkit.find_desktop_windows()
               if getattr(w, "class_name", "") == "UnityWndClass")
    ctrl = Win32Controller(hWnd=win.hwnd,
                           screencap_method=MaaWin32ScreencapMethodEnum.FramePool)
    ctrl.post_connection().wait()
    return ctrl


def main():
    args = sys.argv[1:]
    roi = None
    ctrl = live_controller()
    if args and args[0].endswith(".png"):
        from PIL import Image
        img = np.asarray(Image.open(args[0]).convert("RGB"))
        if len(args) >= 5:
            roi = [int(v) for v in args[1:5]]
    else:
        img = np.asarray(ctrl.post_screencap().wait().get())

    res = Resource()
    for bundle in ("assets/resource", "assets/resource_en"):
        res.post_bundle(str(ROOT / bundle)).wait()
    tasker = Tasker()
    tasker.bind(res, ctrl)

    h, w = img.shape[:2]
    param = JOCR(roi=tuple(roi) if roi else (0, 0, w, h))
    detail = tasker.post_recognition("OCR", param, img).wait().get()
    reco = detail.nodes[0].recognition if detail.nodes else None
    boxes = [dict(box=tuple(r.box), text=getattr(r, "text", ""), score=r.score)
             for r in (reco.all_results if reco else [])]
    boxes = sorted(boxes, key=lambda b: (b["box"][1] // 12, b["box"][0]))
    for b in boxes:
        x, y, w, h = b["box"]
        print(f"{b['text']!r}  ({x},{y},{w},{h})  {b['score']:.3f}")
    print(f"-- {len(boxes)} boxes")


if __name__ == "__main__":
    main()

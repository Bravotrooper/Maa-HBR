"""Replay pipeline node recognition against saved screenshots.

No game, no clicks, no controller window: DbgController feeds the image and the
recognizer is the pipeline's own, so a saved screen answers "would this node
match here?" in about a second.

    python tools/en_replay.py tests/screens/home.png AtHomepage EndHomepage
    python tools/en_replay.py --table tests/screens/replay.json

Table mode exits 1 on any mismatch, so it gates like a test.
"""

import json
import sys
from dataclasses import fields
from pathlib import Path

import numpy as np
from PIL import Image
from maa.pipeline import (JAnd, JColorMatch, JDirectHit, JFeatureMatch, JOCR,
                          JOr, JTemplateMatch)
from maa.resource import Resource
from maa.tasker import Tasker

ROOT = Path(__file__).resolve().parent.parent
CLASSES = {"OCR": JOCR, "And": JAnd, "Or": JOr, "ColorMatch": JColorMatch,
           "TemplateMatch": JTemplateMatch, "FeatureMatch": JFeatureMatch,
           "DirectHit": JDirectHit}


def load_nodes():
    nodes = {}
    for pf in sorted((ROOT / "assets/resource_en/pipeline").glob("*.json")):
        for name, node in json.loads(pf.read_text(encoding="utf-8")).items():
            nodes[name] = node
    return nodes


def build(node):
    kind = node.get("recognition", "DirectHit")
    cls = CLASSES[kind]
    names = {f.name for f in fields(cls)}
    kw = {k: v for k, v in node.items() if k in names}
    if isinstance(kw.get("template"), str):
        kw["template"] = [kw["template"]]
    for key in ("lower", "upper"):
        if key in kw and kw[key] and not isinstance(kw[key][0], list):
            kw[key] = [kw[key]]
    return kind, cls(**kw)


def make_tasker():
    # The framework insists on a bound controller; this one has no input methods
    # configured, so replaying can read the window but never send it a click.
    # (No game window: MaaFramework's DbgController would need MaaDbgControlUnit.dll,
    # which the Python wheel does not ship, so open the game to run the table.)
    from maa.controller import Win32Controller, MaaWin32ScreencapMethodEnum
    from maa.toolkit import Toolkit
    Toolkit.init_option(str(ROOT.parent))
    win = next((w for w in Toolkit.find_desktop_windows()
                if getattr(w, "class_name", "") == "UnityWndClass"
                and "HeavenBurnsRed" in (getattr(w, "window_name", "") or "")), None)
    if win is None:
        raise SystemExit("en_replay needs the HBR window open (no game window found)")
    ctrl = Win32Controller(hWnd=win.hwnd,
                           screencap_method=MaaWin32ScreencapMethodEnum.FramePool)
    ctrl.post_connection().wait()
    res = Resource()
    for bundle in ("assets/resource", "assets/resource_en"):
        res.post_bundle(str(ROOT / bundle)).wait()
    tasker = Tasker()
    tasker.bind(res, ctrl)
    return tasker


def run(tasker, node, img):
    kind, param = build(node)
    detail = tasker.post_recognition(kind, param, img).wait().get()
    return detail.nodes[0].recognition


def describe(reco):
    texts = [getattr(r, "text", None) for r in (reco.all_results or [])]
    texts = [t for t in texts if t]
    bit = f" {texts[:3]}" if texts else ""
    if reco.algorithm in ("And", "Or"):
        raw = reco.raw_detail
        subs = raw if isinstance(raw, list) else (raw or {}).get("detail", [])
        bits = []
        for s in subs if isinstance(subs, list) else []:
            inner = s.get("detail") if isinstance(s, dict) else None
            got = ""
            if isinstance(inner, dict):
                got = str(inner.get("all", ""))[:60]
            bits.append(f"{s.get('algorithm')}={s.get('box')}{got and ' ' + got}")
        bit = " " + " | ".join(bits)
    return f"{reco.algorithm} hit={reco.hit} box={reco.box}{bit}"


def task_overrides(task_name, options):
    """pipeline_override of an interface task plus chosen option cases."""
    if not task_name:
        return {}
    iface = json.loads((ROOT / "assets/interface.json").read_text(encoding="utf-8"))
    task = next(t for t in iface["task"] if t["name"] == task_name)
    patches = [task.get("pipeline_override") or {}]
    for opt_name, case_name in (options or {}).items():
        case = next(c for c in iface["option"][opt_name]["cases"]
                    if c["name"] == case_name)
        patches.append(case.get("pipeline_override") or {})
    merged = {}
    for patch in patches:
        for node, keys in patch.items():
            merged.setdefault(node, {}).update(keys)
    return merged


def main():
    nodes = load_nodes()
    tasker = make_tasker()

    if sys.argv[1:2] == ["--table"]:
        table = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        bad = 0
        for case in table:
            img = np.asarray(Image.open(ROOT / case["image"]).convert("RGB"))
            overrides = task_overrides(case.get("task"), case.get("options"))
            for node_name, want in case["expect"].items():
                node = {**nodes[node_name], **overrides.get(node_name, {})}
                reco = run(tasker, node, img)
                ok = bool(reco.hit) == want
                bad += not ok
                print(f"{'PASS' if ok else 'FAIL'} {Path(case['image']).name} {node_name} want={want} {describe(reco)}")
        print(f"-- {len(table)} screens, {bad} failures")
        sys.exit(1 if bad else 0)

    img = np.asarray(Image.open(sys.argv[1]).convert("RGB"))
    for name in sys.argv[2:]:
        print(f"{name}: {describe(run(tasker, nodes[name], img))}")


if __name__ == "__main__":
    main()

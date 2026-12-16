"""Validate the EN overlay headlessly (no MaaFramework binding needed).

Checks: EN/CN pipeline node-name parity per file, every referenced template
exists in resource_en/image, no CJK left in EN pipeline `expected` values,
interface.json option references resolve, pipeline_override node names exist,
and reports remaining CJK in interface expected/labels (descriptions exempt).
Run from repo root: python tools/validate_en_overlay.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
# Nodes the EN overlay adds on purpose; must match EXTRA_NODES in
# tools/build_en_overlay.py (the parity check below allows only these).
EN_EXTRA_NODES = {"Gift.json": {"GiftMenu"}}
failures = []
warnings = []

def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

def strings_of(v):
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        out = []
        for x in v:
            out += strings_of(x)
        return out
    return []

en_img = {p.name for p in (ROOT / "assets/resource_en/image").iterdir() if p.is_file()}
en_nodes = {}
for pf in sorted((ROOT / "assets/resource_en/pipeline").glob("*.json")):
    en = load(pf)
    cn = load(ROOT / "assets/resource/pipeline" / pf.name)
    missing = set(cn) - set(en)
    extra = set(en) - set(cn)
    if missing or extra - EN_EXTRA_NODES.get(pf.name, set()):
        failures.append(f"{pf.name}: node set differs from CN (missing={missing}, unexpected extra={extra - EN_EXTRA_NODES.get(pf.name, set())})")
    en_nodes[pf.name] = set(en)
    for node_name, node in en.items():
        for s in strings_of(node.get("expected", [])):
            if CJK.search(s):
                failures.append(f"{pf.name}:{node_name} still has CJK expected {s!r}")
        for t in strings_of(node.get("template", [])):
            if t not in en_img:
                failures.append(f"{pf.name}:{node_name} template {t!r} not in resource_en/image")
all_en_node_names = set().union(*en_nodes.values()) if en_nodes else set()

iface = load(ROOT / "assets/interface.json")
opt_keys = set(iface.get("option", {}).keys())
for t in iface.get("task", []):
    for o in t.get("option", []) or []:
        if o not in opt_keys:
            failures.append(f"task {t.get('name')!r} references missing option {o!r}")
cjk_expected, cjk_labels = [], []
def walk(v, key_hint=""):
    if isinstance(v, dict):
        for k, x in v.items():
            if k == "expected":
                for s in strings_of(x):
                    if CJK.search(s):
                        cjk_expected.append(s)
            elif k == "name" and isinstance(x, str) and CJK.search(x):
                cjk_labels.append(x)
            if k == "pipeline_override" and isinstance(x, dict):
                for node_name in x:
                    if node_name not in all_en_node_names:
                        failures.append(f"interface pipeline_override references unknown node {node_name!r}")
            walk(x, k)
    elif isinstance(v, list):
        for i in v:
            walk(i, key_hint)
walk(iface)
if cjk_expected:
    warnings.append(f"interface.json still has {len(cjk_expected)} CJK expected strings: {sorted(set(cjk_expected))[:20]}")
if cjk_labels:
    warnings.append(f"interface.json still has {len(set(cjk_labels))} distinct CJK labels/names (GUI cosmetics): {sorted(set(cjk_labels))[:20]}")

# EN OCR model set present?
model_dir = ROOT / "assets/resource_en/model/ocr"
for f in ["det.onnx", "rec.onnx", "keys.txt"]:
    if not (model_dir / f).exists():
        failures.append(f"EN OCR model missing {f}")

print(f"EN pipeline files: {len(en_nodes)}, nodes: {len(all_en_node_names)}, EN images: {len(en_img)}")
for w in warnings:
    print(f"WARN: {w}")
if failures:
    print(f"\nFAIL ({len(failures)}):")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)
print("OK: EN overlay validates (node parity, templates, no CJK expected in pipelines, interface refs resolve)")

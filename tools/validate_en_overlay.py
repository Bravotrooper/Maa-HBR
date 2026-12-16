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
    if set(en) != set(cn):
        failures.append(f"{pf.name}: node set differs from CN (missing={set(cn)-set(en)}, extra={set(en)-set(cn)})")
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
base_cn = load(ROOT / "assets/interface_cn.json")
resources = [r["name"] for r in iface.get("resource", [])]
if resources != ["Bilibili (CN)", "Global"]:
    failures.append(f"resource entries must be ['Bilibili (CN)', 'Global'], got {resources}")
cn_path = next((r["path"] for r in iface["resource"] if r["name"] == "Bilibili (CN)"), None)
gl_path = next((r["path"] for r in iface["resource"] if r["name"] == "Global"), None)
if cn_path != ["{PROJECT_DIR}/resource"]:
    failures.append(f"Bilibili resource must load only the CN base, got {cn_path}")
if gl_path != ["{PROJECT_DIR}/resource", "{PROJECT_DIR}/resource_en"]:
    failures.append(f"Global resource must layer resource_en over resource, got {gl_path}")

opt_map = iface.get("option", {})
for t in iface.get("task", []):
    res = t.get("resource")
    if not isinstance(res, list) or len(res) != 1 or res[0] not in resources:
        failures.append(f"task {t.get('name')!r} must be filtered to one resource, got {res}")
        continue
    for o in t.get("option", []) or []:
        if o not in opt_map:
            failures.append(f"task {t.get('name')!r} references missing option {o!r}")
        elif opt_map[o].get("resource") != res:
            failures.append(f"task {t.get('name')!r} ({res}) uses option {o!r} of {opt_map[o].get('resource')}")
    if res == ["Bilibili (CN)"]:
        base = next((b for b in base_cn["task"] if b["name"] == t["name"]), None)
        if base is None or {k: v for k, v in t.items() if k != "resource"} != base:
            failures.append(f"Bilibili task {t.get('name')!r} differs from original interface_cn.json")
for k, v in opt_map.items():
    res = v.get("resource")
    if not isinstance(res, list) or len(res) != 1 or res[0] not in resources:
        failures.append(f"option {k!r} must be filtered to one resource, got {res}")
    elif res == ["Bilibili (CN)"]:
        base = base_cn["option"].get(k)
        if base is None or {kk: vv for kk, vv in v.items() if kk != "resource"} != base:
            failures.append(f"Bilibili option {k!r} differs from original interface_cn.json")
for k in base_cn["option"]:
    if k not in opt_map:
        failures.append(f"original Bilibili option {k!r} missing from interface.json")
for t in base_cn["task"]:
    if not any(x["name"] == t["name"] for x in iface.get("task", [])):
        failures.append(f"original Bilibili task {t['name']!r} missing from interface.json")

def walk(v, in_global):
    if isinstance(v, dict):
        for k, x in v.items():
            if k == "expected" and in_global:
                for s in strings_of(x):
                    if CJK.search(s):
                        warnings.append(f"Global interface still has CJK expected {s!r}")
            elif k == "name" and in_global and isinstance(x, str) and CJK.search(x):
                warnings.append(f"Global interface still has CJK name {x!r}")
            if k == "pipeline_override" and isinstance(x, dict):
                for node_name in x:
                    if node_name not in all_en_node_names:
                        failures.append(f"interface pipeline_override references unknown node {node_name!r}")
            walk(x, in_global)
    elif isinstance(v, list):
        for i in v:
            walk(i, in_global)

for t in iface.get("task", []):
    walk(t, t.get("resource") == ["Global"])
for k, v in opt_map.items():
    walk({k: v}, v.get("resource") == ["Global"])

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

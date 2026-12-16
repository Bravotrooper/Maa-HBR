"""Inventory Maa-HBR pipeline/interface for EN adaptation.

Walks assets/resource/pipeline/*.json and assets/interface.json and emits
docs/en-adaptation/inventory.json + inventory.md classifying every node:
OCR (and whether its expected strings are already Latin/digits or contain
CJK), TemplateMatch (template file names), or action-only.
Stdlib only. Run from repo root: python tools/en_inventory.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
CROP = re.compile(r"__\d+_\d+_\d+_\d+__")

def strings_of(v):
    if isinstance(v, str):
        return [v]
    if isinstance(v, list):
        out = []
        for x in v:
            out += strings_of(x)
        return out
    return []

def classify(node):
    rec = node.get("recognition", "DirectHit" if "action" in node else "None")
    exp = strings_of(node.get("expected", []))
    if rec == "OCR":
        kind = "ocr-cjk" if any(CJK.search(e) for e in exp) else "ocr-latin"
    elif rec == "TemplateMatch":
        kind = "template"
    elif rec == "Or":
        kind = "or-composite"
    else:
        kind = "action-only"
    return kind, exp

def main():
    pipe_dir = ROOT / "assets" / "resource" / "pipeline"
    inventory = {"pipeline_files": {}, "totals": {}, "interface": {}}
    all_templates = set()
    unique_expected = set()
    for pf in sorted(pipe_dir.glob("*.json")):
        data = json.loads(pf.read_text(encoding="utf-8"))
        nodes = []
        counts = {}
        for name, node in data.items():
            if not isinstance(node, dict):
                continue
            kind, exp = classify(node)
            counts[kind] = counts.get(kind, 0) + 1
            unique_expected.update(exp)
            tmpl = strings_of(node.get("template", []))
            all_templates.update(tmpl)
            nodes.append({
                "node": name,
                "kind": kind,
                "recognition": node.get("recognition"),
                "expected": exp,
                "template": tmpl,
                "template_is_crop": [bool(CROP.search(t)) for t in tmpl],
                "roi": node.get("roi"),
            })
        inventory["pipeline_files"][pf.name] = {"node_count": len(nodes), "counts": counts, "nodes": nodes}
    # interface.json: collect every pipeline_override expected string
    iface = json.loads((ROOT / "assets" / "interface.json").read_text(encoding="utf-8"))
    iface_expected = []
    def walk(v, trail=""):
        if isinstance(v, dict):
            for k, x in v.items():
                if k == "expected":
                    for s in strings_of(x):
                        iface_expected.append({"path": trail, "expected": s})
                else:
                    walk(x, f"{trail}/{k}")
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{trail}[{i}]")
    walk({"task": [t for t in iface.get("task", []) if "Global" in (t.get("resource") or [])],
          "option": {k: v for k, v in iface.get("option", {}).items() if "Global" in (v.get("resource") or [])}})
    global_tasks = [t for t in iface.get("task", []) if "Global" in (t.get("resource") or [])]
    inventory["interface"] = {
        "resource_entries": iface.get("resource"),
        "controllers": iface.get("controller"),
        "task_count": len(global_tasks),
        "tasks": [t.get("name") for t in global_tasks],
        "option_names": [k for k, v in iface.get("option", {}).items() if "Global" in (v.get("resource") or [])],
        "override_expected": iface_expected,
    }
    totals = {}
    for f in inventory["pipeline_files"].values():
        for k, c in f["counts"].items():
            totals[k] = totals.get(k, 0) + c
    totals["nodes"] = sum(f["node_count"] for f in inventory["pipeline_files"].values())
    totals["templates_referenced"] = len(all_templates)
    totals["unique_expected_in_pipeline"] = len(unique_expected)
    totals["unique_cjk_expected_in_pipeline"] = len([e for e in unique_expected if CJK.search(e)])
    totals["iface_override_expected"] = len(iface_expected)
    inventory["totals"] = totals

    out_dir = ROOT / "docs" / "en-adaptation"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")

    md = ["# Maa-HBR pipeline inventory (for EN adaptation)", "",
          f"- Total nodes: **{totals['nodes']}** across {len(inventory['pipeline_files'])} pipeline files",
          f"- By kind: {totals}",
          f"- Unique `expected` strings in pipelines: {totals['unique_expected_in_pipeline']} "
          f"({totals['unique_cjk_expected_in_pipeline']} contain CJK)",
          f"- Unique templates referenced: {totals['templates_referenced']}",
          f"- interface.json tasks: {inventory['interface']['task_count']}, override expected strings: {len(iface_expected)}", ""]
    for fname, f in sorted(inventory["pipeline_files"].items()):
        md.append(f"## {fname} ({f['node_count']} nodes, {f['counts']})")
        md.append("")
        for n in f["nodes"]:
            exp = (" expected=" + ", ".join(repr(e) for e in n["expected"])) if n["expected"] else ""
            tmpl = (" template=" + ", ".join(n["template"]) + (" [CROP]" if any(n["template_is_crop"]) else "")) if n["template"] else ""
            md.append(f"- `{n['node']}` [{n['kind']}]{exp}{tmpl}")
        md.append("")
    md.append("## interface.json override expected strings")
    md.append("")
    for e in iface_expected:
        md.append(f"- `{e['expected']}` ({e['path']})")
    (out_dir / "inventory.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps(totals, ensure_ascii=False))
    print(f"wrote {out_dir / 'inventory.md'} and inventory.json")

if __name__ == "__main__":
    main()

# Maa-HBR English (Global) adaptation

EN overlay for the Yostar/Steam global client (`HeavenBurnsRed.exe`, tag `HBR_EN`),
built on top of the CN (Bilibili) resource. CN pipelines under `assets/resource/`
are **never modified**; all EN changes live in `assets/resource_en/` plus EN
strings in `assets/interface.json` (this fork branch is EN-targeted — CN battle
tasks will not match with the translated interface overrides).

## How it works

- `assets/interface.json` resource list now has two entries:
  `Bilibili (CN)` = `{PROJECT_DIR}/resource` (base), and
  `English (Global)` = `[{PROJECT_DIR}/resource, {PROJECT_DIR}/resource_en`]`
  (EN pipeline/image/model files layered over the CN base).
- `assets/resource_en/pipeline/*.json` — copies of the 7 CN pipeline files with:
  EN OCR `expected` strings (75 node patches), text-bearing templates converted
  to OCR (mission tabs, gift/lottery buttons, login button), and space-
  normalization `replace` pairs (the en PP-OCR rec model has no space glyph,
  so `Gift Box` OCRs as `GiftBox`; same trick the CN pipeline uses for `AUTO OFF`).
- `assets/resource_en/image/` — copies of all CN templates (icon templates are
  language-independent; text crops were converted to OCR instead of recaptured).
- `assets/resource_en/model/ocr/` — PPOCR v4 set: `det.onnx` from `zh_cn`,
  `rec.onnx` + `keys.txt` from `en_us` (official pairing, see MaaCommonAssets README).
- `tools/build_en_overlay.py` regenerates all of the above from the CN source;
  `tools/en_inventory.py` inventories the CN surface; `tools/validate_en_overlay.py`
  checks parity/templates/references headlessly.
- `install.py` copies `resource_en/` into the release package when present.

EN strings were mined from the installed EN client itself (hbrip extraction of
`MasterLocalize.json` + `LoadLocalizeTextConfig.asset.json`), not guessed.
See `string-mapping.md` for every CN->EN decision and its evidence;
`inventory.md` for the full node surface (135 nodes: 62 CJK-OCR, 28 Latin-OCR,
24 template, 20 action-only, 1 composite).

## Verification done (headless)

- `validate_en_overlay.py`: node-name parity CN vs EN (135/135), all referenced
  templates present, zero CJK `expected` left in EN pipelines or interface
  overrides, interface option references resolve.
- OCR spike (ONNX, en_us rec): all test phrases read correctly modulo spaces
  (9/18 exact, 9/18 only missing space glyphs — handled by `replace` pairs).
- Not run: MaaFramework resource check (`check_resource.py` needs the MaaFramework
  Python binding from a `deps/` download, not PyPI) and any live-game task run.

## Phase 4: live debug loop (needs the EN client on screen)

Run Maa-HBR.exe, select resource `English (Global)`, controller `PC`
(Win32, `Seize` mouse + `DXGI_DesktopDup` capture per upstream README), game
fullscreen 16:9. Enable MFA debug output; for each task in this order, run it,
then fix using `debug/maa.log` + debug screenshots:

1. Back to Home (incl. `Tap to Start` / `Agree` login flow)
2. Claim Gifts / Claim Mission Rewards / Weekly Free Gift / Daily Free Recruitment
3. Prism Battle core loop (stage select -> AP dialog -> squad select -> Sortie -> rewards)
4. Caverns/Oubliette sweeps, Hyperbolic Time Arena, Arts Battles, Story Maze

Known-unverified items are listed at the end of `string-mapping.md` (stage-type
tab names, mission tab names, AP dialog wording, auto-sweep buttons, Arts
Battle stage-list format, retained CN templates). Fix those from debug
screenshots of the real EN UI — do not guess.

## Cosmetic leftovers

Task/option/boss labels and task descriptions in `interface.json` are fully
translated (applied by `tools/build_en_overlay.py`). The CN base pipelines under
`assets/resource/` intentionally retain their Chinese source strings — they are
the upstream fallback layer that the EN overlay overrides, not user-facing text.
The original Chinese personalization doc remains at `docs/zh_cn/`; an English
translation lives at `docs/en/personalization.md`.

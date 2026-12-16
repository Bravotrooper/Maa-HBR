# Maa-HBR English (Global) adaptation

EN overlay for the Yostar/Steam global client (`HeavenBurnsRed.exe`, tag `HBR_EN`),
built on top of the CN (Bilibili) resource. CN pipelines and the original
upstream Bilibili tasks/options under `assets/interface_cn.json` are **never
modified**; all EN changes live in `assets/resource_en/` plus the generated
Global task/option set in `assets/interface.json`.

## How it works

- `assets/interface.json` has two complete server settings, picked by the
  `resource` selector in the GUI:
  - **Bilibili (CN)** loads only `assets/resource` and shows the untouched
    original upstream tasks/options (Chinese labels, CN overrides). Its
    pristine source is `assets/interface_cn.json` (upstream `interface.json`).
  - **Global** loads `{PROJECT_DIR}/resource` then `{PROJECT_DIR}/resource_en`
    and shows the EN tasks/options (translated labels, EN overrides).
  Every task and option carries a `resource` filter so only the selected
  server's set is shown; the builder regenerates the combined file from
  `assets/interface_cn.json`.
- `assets/resource_en/pipeline/*.json` — copies of the 7 CN pipeline files with:
  EN OCR `expected` strings (87 node patches), text-bearing templates converted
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
- `pytest tests/ -q`: 13 characterization tests on the generated overlay.
- `en_replay.py --table tests/screens/replay.json`: 30 saved EN screens, 0 drift.
- OCR spike (ONNX, en_us rec): all test phrases read correctly modulo spaces
  (9/18 exact, 9/18 only missing space glyphs — handled by `replace` pairs).
- Not run: MaaFramework `check_resource.py` (needs the `deps/` binding download).

## Live verification (EN client v4.0.3, 2026-12-15/16)

Run against the real Yostar client at 1280x720 windowed (Maa captures that size).
Confirmed end to end and wired back into `tools/build_en_overlay.py`:

- **Hub / login / back to home**: `AtHomepage` also accepts the hub's idle
  dialogue (bottom bar hidden, only the cat's `???` name tag readable) and
  `SkipHomepageDialogue` dismisses it, so "Back to Home" leaves the hub clean.
- **Main Scenario radial**: `MainStory` reads the dimmed card as `MainScenarie`,
  `SelectStageType` overrides (`Relive Memories`, `Arena`) click on target.
- **Dialogue advance**: EN drops the "Tap screen to proceed" hint after the
  first viewing, so `ClickScreen` misses; `[JumpBack]Click` (blind click at
  475,320) is appended to the story chains (`SelectTime`, `MainStoryDungeon`,
  `NextTimePeriod`, `RunRight/Left`, `StartBattle`, `Sally`). Verified: a click
  advances an EN dialogue box and a story scene runs through to the dungeon.
- **Confirm dialogs**: EN says `Confirm`, CN says OK — `OK` now matches both
  ("Resume play from Chapter 1, Day 6?", "Return to the Home screen?").
- **Memo/story select**: `Memory Selection` -> chapter cards -> time list.
- **Recruit**: hub label sits at y630 or y657 depending on hub layout (`Lottery`
  is an Or of two ROIs); landing title is `Recruit`, bottom tabs are
  `Ordinary/Ticket Recruitment`. The 2nd Anniversary "Daily Free Ten-Roll
  Recruitment" banner is a carousel slide (the top-right arrow cycles banners)
  and resets daily at 0:00 UTC-7. `FreeLottery` keys off its "N free
  recruitment(s) available" line, not the "Free once per day!" label that stays
  after the pull is used, so a used-up banner is never clicked; with no free
  pull `TraverseLottery` backs out to the hub.
- **Arena**: reached from the hub's Power Training ring (`Arena`), titled
  `Basic Training`. `ArenaTraining` matches the stage list, `StartFight` the
  `Sortie` button, `EndFight` the results titles (`Battle Result`; `Rewards` is
  clipped in its ROI) and `Fight Again` the retry dialog. The `Squad` option
  accepts EN's default `Squad N` names as well as CN-style `01`.
- **Story dungeon**: `MainStoryDungeon` (`Day` panel), `Menu`, `UnitButton`
  (`Squads` in the pause dial). The exploration phase has no `Sortie`, so the
  CN `Sally` step is unreachable there; Esc closes the pause dial.

Still unverified live: the Reward Missions task end to end (its entry nodes now
match the EN Missions screen, but the claim itself was not run), the
`StartFight`/AP/ticket dialog on EN wording, and a full Story Maze farm cycle.
Story Maze is blocked by account
progress on the test account (Main Scenario only at Chapter 1 Day 6): Relive
Memories lists just Prologue and Chapter 1, and entering the maze answers with
"Unlocked by advancing in the Main Scenario". So the day/time screens
(`SelectDay`, `SelectTime`, `StartFromTheMiddle`) have never been on screen; in
addition `NextStory` re-fires while the centred chapter still matches its
`expected`, so an unfinished account loops there instead of exiting.

Known noise: `UseAPOrTickets` logs "templates or threshold is empty" on every
loop of an Arena run. Its default template list is empty upstream; the node is
harmless on zero-cost stages, and the real AP-consuming dialog is the unverified
part above.

## Phase 4: live debug loop (needs the EN client on screen)

Run Maa-HBR.exe, select resource `English (Global)`, controller `PC`
(Win32, `Seize` mouse + `DXGI_DesktopDup` capture per upstream README), game
windowed 1280x720 (a 2560x1600 fullscreen client captures as 16:10 and misses
every ROI). Enable MFA debug output; for each task in this order, run it,
then fix using `debug/maa.log` + debug screenshots:

1. Back to Home (incl. `Tap to Start` / `Agree` login flow)
2. Claim Gifts / Claim Mission Rewards / Weekly Free Gift / Daily Free Recruitment
3. Prism Battle core loop (stage select -> AP dialog -> squad select -> Sortie -> rewards)
4. Caverns/Oubliette sweeps, Hyperbolic Time Arena, Arts Battles, Story Maze

Known-unverified items are listed at the end of `string-mapping.md` (stage-type
tab names, mission tab names, AP dialog wording, auto-sweep buttons, Arts
Battle stage-list format, retained CN templates). Fix those from debug
screenshots of the real EN UI — do not guess.

### Replay saved screens instead of re-running the task

Most failures are recognition, not actions, and recognition needs no game:
save a screenshot, then ask the pipeline's own recognizer what it sees. Both
run offline in about a second.

```bash
python tools/en_ocr_debug.py shot.png            # every OCR box: text, box, score
python tools/en_replay.py shot.png GetReward     # one node: hit, box, sub-results
python tools/en_replay.py --table tests/screens/replay.json
```

The table is the drift gate: `tests/screens/replay.json` asserts which nodes must
match (and must *not* match) on each saved screen, and exits 1 on any change.
Screenshots stay out of git (encoding for these tools needs a capture from the
game); `tests/screens/README.md` says how to add one.

A live task run clicks, and a story scene is the one screen where that is
destructive — advance it in the game, never through the bot. `run_maa_test.py`
refuses to start unless the homepage marker matches.

## Cosmetic leftovers

Task/option/boss labels and task descriptions in `interface.json` are fully
translated (applied by `tools/build_en_overlay.py`). The CN base pipelines under
`assets/resource/` intentionally retain their Chinese source strings — they are
the upstream fallback layer that the EN overlay overrides, not user-facing text.
The original Chinese personalization doc remains at `docs/zh_cn/`; an English
translation lives at `docs/en/personalization.md`.

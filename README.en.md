# Maa-HBR Global

MaaFramework automation for **Heaven Burns Red (Global / English server)**, ported from
[KarylDAZE/Maa-HBR](https://github.com/KarylDAZE/Maa-HBR) (Chinese Bilibili server).
Uses the MaaPracticeBoilerplate project layout and works with MFAAvalonia.

## Status

- Pipelines, task list and options were ported and their Chinese UI strings translated to English.
- OCR expected strings and templates were **not yet verified against the live Global client**;
  templates that contain Chinese text (mission tabs, fight settings, etc.) still need to be
  recaptured from the English UI.

## Usage

1. Run the Global client in 16:9 fullscreen (e.g. 1280x720 or 1920x1080) and keep it focused.
2. Name your teams with their 2-digit index (`01`-`20`), e.g. `03TimeTraining`, `12GemPrism`.
3. Run a GUI (MFAAvalonia) with this folder as the project, pick the controller `PC`, check
   `Start Game` / `Return to Home`, then select the tasks you want.

Notes:

- `Start Game` cannot launch the PC client itself; configure the launch path in the GUI's
  startup settings.
- Battle tasks expect the game's auto-battle options to be preset (AUTO-FULL mode).
- Repeat count is handled by the GUI; tasks are not repeatable in `interface.json`.

## Development

```bash
pnpm install
pnpm check          # schema + i18n + maa-tools resource check
```

Validation-only port; no Python agent code is used by the pipelines (the scaffolded `agent/`
folder is carried over unused). Resource pack lives in `resource/base/` with pipelines in
`resource/base/pipeline/` and OCR models in `resource/base/model/ocr/`.

License: AGPL-3.0-or-later, inherited from Maa-HBR.

<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <img alt="LOGO" src="assets/resource/image/Ogasawara.png" width="256" height="256" />
</p>

<div align="center">

# Maa-HBR

<!-- prettier-ignore-start -->
<!-- markdownlint-disable-next-line MD036 -->
An HBR automation helper built on the new Maa architecture
<!-- prettier-ignore-end -->

![GitHub License](https://img.shields.io/github/license/KarylDAZE/Maa-HBR)
![GitHub Repo stars](https://img.shields.io/github/stars/KarylDAZE/Maa-HBR)
![GitHub Downloads (all assets, all releases)](https://img.shields.io/github/downloads/KarylDAZE/Maa-HBR/total)
[![mirrorc](https://img.shields.io/badge/Mirror%E9%85%B1-%239af3f6?logo=countingworkspro&logoColor=4f46e5)](https://mirrorchyan.com/zh/projects)

</div>

> **English (Global) fork:** this branch adds a layered English resource overlay
> (`assets/resource_en/`) for the global EN client — see
> [docs/en-adaptation/README.md](docs/en-adaptation/README.md). The GUI resource
> selector offers `Bilibili (CN)` (the untouched original project) and `Global`
> (the EN overlay, with EN tasks and options).

## Introduction

This project uses image recognition + simulated control to simplify the daily
routine in Heaven Burns Red.

Powered by [MaaFramework](https://github.com/MaaAssistantArknights/MaaFramework)
and [MFAAvalonia](https://github.com/SweetSmellFox/MFAAvalonia).

## Requirements

Install the [**vc_redist**](https://aka.ms/vs/17/release/vc_redist.x64.exe) runtime.

The MFAAvalonia GUI requires the [**.NET 10**](https://dotnet.microsoft.com/zh-cn/download) runtime.

## Quick start

Video demo: [Maa-HBR release video](https://www.bilibili.com/video/BV1xs14Y6ELJ) (Chinese)

Download the archive for your platform from the latest
[Releases](https://github.com/KarylDAZE/Maa-HBR/releases) page, extract it, and
run `Maa-HBR.exe`.

1. Check the tasks you want to run, and drag them into execution order.
2. Search for and connect your ADB device (emulator) or Win32 window.
3. Configure MFA settings; try several screen-capture methods and pick the one
   with the shortest screenshot time.
4. Start the tasks.

GUI: ![GUI](assets/resource/image/GUI.png)

## Notes

- **Squad names must contain the squad number (01-20); numbers under 10 need a
  leading zero. E.g. `03 Hyperbolic Time Arena`, `12 Jewel Prism Battle`.**
- Keep emulator screenshot times low, and avoid slow game-resource loading or
  network speeds, otherwise recognition errors or timeouts may occur.
- On PC, the game must be fullscreen at a 16:9 aspect ratio, and you must not
  operate the computer while tasks run. Capture and touch must be
  `DXGI_DesktopDup` and `Seize` respectively. If you don't want the script to
  seize the mouse, or your aspect ratio isn't 16:9, see the
  [remote local multi-user desktop guide](https://www.bilibili.com/opus/805995851989123075)
  (Chinese). After starting tasks, manually switch to the game window
  (`HeavenBurnsRed.exe`).
- Arrange task order sensibly (or keep the default): e.g. spend stamina before
  claiming mission rewards; run Story Maze / Arena farming last.
- Before using combat-related features, pre-configure battle settings,
  Hyperbolic Time Arena challenge settings, and the squad for each battle type.
  Combat only supports AUTO — set the attack-skill release mode under AUTO-FULL
  and each character's automatic skill configuration, e.g.:
  ![Attack skill release mode](assets/resource/image/FightSettings1.png)
  ![Automatic character skill configuration](assets/resource/image/FightSettings2.png)

## Q&A

- Q: Why farm the Story Maze?
  A: 1. It farms slash/pierce/blow solution far more efficiently than the Arena
  and Hyperbolic Time Arena. 2. Story Maze battles raise skill levels; Arena
  and Hyperbolic Time Arena battles do not.
- Q: Why farm Arts Battles?
  A: Arts Battles can run at the same time as offline Arena/Hyperbolic Time
  Arena farming, and they level up style skills — though efficiency may be
  lower than Story Maze farming.

## TODO

- [X] Weekly free gift
- [ ] Weekly tasks / auto alchemy
- [ ] Auto accessory affix rerolling
- [X] Elemental corridor sweeping

## Reporting issues

Open an issue in [GitHub Issues](https://github.com/KarylDAZE/Maa-HBR/issues)
with a **detailed description, screenshots, and the `debug/maa.log` file** from
the Maa-HBR directory.

## Acknowledgements

### Open-source libraries

- [MaaFramework](https://github.com/MaaAssistantArknights/MaaFramework)
  An image-recognition-based automated black-box testing framework.
- [MFAAvalonia](https://github.com/SweetSmellFox/MFAAvalonia)
  A general-purpose GUI based on the new MAA architecture.

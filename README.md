<!-- markdownlint-disable MD033 MD041 -->
<p align="center">
  <img alt="LOGO" src="assets/resource/image/Ogasawara.png" width="256" height="256" />
</p>

<div align="center">

# Maa-HBR

<!-- prettier-ignore-start -->
<!-- markdownlint-disable-next-line MD036 -->
An automation helper for Heaven Burns Red, built on the new Maa architecture
<!-- prettier-ignore-end -->

![GitHub License](https://img.shields.io/github/license/KarylDAZE/Maa-HBR)
![GitHub Repo stars](https://img.shields.io/github/stars/KarylDAZE/Maa-HBR)
![GitHub Downloads (all assets, all releases)](https://img.shields.io/github/downloads/KarylDAZE/Maa-HBR/total)
[![mirrorc](https://img.shields.io/badge/Mirror%E9%85%B1-%239af3f6?logo=countingworkspro&logoColor=4f46e5)](https://mirrorchyan.com/zh/projects)

</div>

## Introduction

This project combines image recognition with simulated input to streamline the daily
routine of Heaven Burns Red (also known as 炽焰天穹 / 绯染天空 / 红烧天堂).

Powered by [MaaFramework](https://github.com/MaaAssistantArknights/MaaFramework) and
[MFAAvalonia](https://github.com/SweetSmellFox/MFAAvalonia).


## Requirements

Install the [**vc_redist**](https://aka.ms/vs/17/release/vc_redist.x64.exe) runtime.

The MFAAvalonia GUI requires the [**.NET 10**](https://dotnet.microsoft.com/zh-cn/download) framework.


## Quick Start

Video demo: [Maa-HBR automation script released](https://www.bilibili.com/video/BV1xs14Y6ELJ)

Download the archive for your platform from the latest
[Releases](https://github.com/KarylDAZE/Maa-HBR/releases), extract it and run
`Maa-HBR.exe` to get started.

1. Tick the tasks you need, then drag them into the order you want them to run.
2. Search for and connect your own ADB device (emulator) or Win32 window.
3. Configure the MFA settings; for example, try the different screencap methods and pick
   the one with the shorter capture time.
4. Start the tasks.

GUI: ![GUI](assets/resource/image/GUI.png)


## Notes
- **The team name must contain the team slot number (01-20), and slots below 10 need a
  leading zero. For example: `03 Time Training Grounds`, `12 Gem Prism Battle`.**
- Keep the emulator's screenshot time low, and make sure game asset loading and your
  network are not too slow, otherwise recognition may fail or time out.
- On PC, the game must be fullscreen with a 16:9 aspect ratio, and you must not operate
  the computer while tasks are running. Screencap and touch mode must be set to
  `DXGI_DesktopDup` and `Seize` respectively. If you do not want the script to take over
  the mouse, or your screen is not 16:9, see the
  [remote local multi-user desktop setup](https://www.bilibili.com/opus/805995851989123075).
  After starting the tasks you also need to switch to the game window
  (`HeavenBurnsRed.exe`) yourself.
- Order the tasks sensibly (or just run the default order): spend stamina first, then
  claim mission rewards, and leave story maze idling / arena for last.
- Set up combat settings, Time Training Grounds challenge settings and the team for each
  battle mode in advance. Only auto battle is supported, so configure the attack skill
  release mode and the character skill auto-configuration under AUTO-FULL, e.g.:
  ![Attack skill release mode](assets/resource/image/FightSettings1.png)
  ![Character skill auto-configuration](assets/resource/image/FightSettings2.png)


## Q&A
- Q: Why idle in the story maze?
- A: 1. Farming Slash/Pierce/Blunt solutions in the story maze is far more efficient than
  in the arena or the Time Training Grounds. 2. Story maze battles raise skill levels,
  while arena and Time Training Grounds battles do not.
- Q: Why idle in the Technical Simulation Battle?
- A: It can idle at the same time as offline arena / Time Training Grounds idling, and it
  levels style skills, though it may be less efficient than story maze idling.

## TODO

- [X] Weekly free gift
- [ ] Weekly / automatic alchemy
- [ ] Automatic accessory stat rerolling
- [X] Attribute Corridor farming


## Feedback
You can open an issue directly on [GitHub issues](https://github.com/KarylDAZE/Maa-HBR/issues).
Please include a **detailed description of the problem, relevant screenshots, and the
`debug/maa.log` file from your Maa-HBR directory**.


## Credits

### Open-source libraries

- [MaaFramework](https://github.com/MaaAssistantArknights/MaaFramework)  
An image-recognition-based black-box automation testing framework
- [MFAAvalonia](https://github.com/SweetSmellFox/MFAAvalonia)  
A general-purpose GUI built on the new MAA architecture.

# CN -> EN string mapping (EN overlay)

Evidence sources: UI = client's LoadLocalizeTextConfig.asset.json (extracted via hbrip from the local EN install);
M = MasterLocalize.json label; C = candidate, UNVERIFIED against the live EN UI (needs screenshot/debug loop).

## Pipeline node patches

- `General.json:EndGame` -> ['End Game']
- `General.json:AcceptAgreement` -> ['Agree']
- `General.json:Login` -> ['Tap to Start', 'BURNS', 'HEAVEN']
- `General.json:LoginButton` -> ['Tap to Start', 'BURNS', 'HEAVEN']
- `General.json:EndHomepage` -> ['Menu']
- `General.json:SkipHomepageDialogue` -> ['\\?\\?\\?']
- `General.json:HomepageButton` -> ['HOME']
- `General.json:ClickScreen` -> ['Tap screen to proceed', 'Tap to Start']
- `General.json:Menu` -> ['Menu']
- `General.json:UnitButton` -> ['Squads']
- `General.json:ExitMenu` -> ['Squads', 'Character', 'Memorias', 'Inventory']
- `General.json:Cancel` -> ['Cancel']
- `General.json:OK` -> ['OK', 'Confirm']
- `General.json:SkipTimeLimitShop` -> ['Limited-Time Shop', 'Limited Shop', 'Shop']
- `General.json:SkipBaseball` -> ['Bunt', 'Hit and Run']
- `General.json:GetCommonReward` -> ['Claim']
- `Gift.json:Gift` -> ['Gift']
- `Gift.json:GiftBox` -> ['Gift Box']
- `Gift.json:GetConfirm` -> ['Claim']
- `Gift.json:GetCancel` -> ['Cancel']
- `Gift.json:HasWeeklyFreeGift` -> ['Free Gift']
- `Gift.json:PurchaseWeeklyFreeGift` -> ['Weekly Free Gift']
- `Gift.json:ConfirmPurchase` -> ['Purchase']
- `Lottery.json:AtLottery` -> ['Recruit', 'Recruitment', 'Rec']
- `Lottery.json:AtLottery1` -> ['Recruitment']
- `Lottery.json:FreeLottery` -> (?<!\d)[1-9]\d* *free *recruit
- `Lottery.json:FreeLotteryTag` -> (?<!\d)[1-9]\d* *free *recruit
- `Lottery.json:TraverseLottery` -> Recruit x
- `Lottery.json:ConfirmLottery` -> ['Recruit x 10', 'Recruit x10', 'Recruit x 1']
- `Mission.json:Mission` -> ['Mission']
- `Mission.json:MonthlyMission` -> ['Monthly Missions', 'Monthly']
- `Mission.json:DailyMission` -> ['Pass', 'Light Pass', 'Premium Pass']
- `Mission.json:ConfirmAtDailyMission` -> ['Mission']
- `Mission.json:WeeklyMission` -> ['Daily']
- `Mission.json:AccumulatedMission` -> ['Weekly']
- `Mission.json:ChallengeMission` -> ['Milestones', 'Challenges']
- `Mission.json:EventMission` -> ['Challenge']
- `Mission.json:LimitedTimeMission` -> ['Event']
- `Mission.json:BackToHomepage` -> ['Limited-Time', 'Limited Time', 'Limited']
- `Mission.json:EnterRewardMission` -> ['Reward Missions', 'Bonus Missions', 'Incentive Missions', 'Missions']
- `Mission.json:GetReward1` -> ['Claim', 'Receive']
- `Battle.json:MainStory` -> ['Story', 'Main Story', 'Scenario', 'Scenari']
- `Battle.json:Event` -> ['Event']
- `Battle.json:SelectEvent` -> ['Open', 'Now Open', 'Available']
- `Battle.json:EnterEventPrismBattle` -> ['Event Prism Battle']
- `Battle.json:SelectOrbBossType` -> ['Orb Boss', 'OrbBoss']
- `Battle.json:SelectDungeonType` -> ['Caverns of Cultivation', 'Cultivation']
- `Battle.json:SelectDungeonLevel` -> ['Caverns of Fire']
- `Battle.json:ArenaTraining` -> ['Basic Training', 'Arena Training']
- `Battle.json:StartFight` -> ['Fight', 'Squad Formation', 'Challenge']
- `Battle.json:AtConfirmConsumeRate` -> ['Reward', 'Rate']
- `Battle.json:ApNotEnough` -> ['Insufficient Stamina', 'Not Enough Stamina', 'Out of Stamina']
- `Battle.json:Sally` -> ['Sortie']
- `Battle.json:EndFight` -> ['Battle Result', 'Rewards']
- `Battle.json:GiveUp` -> ['Give Up']
- `Battle.json:FightAgain` -> ['Fight Again']
- `Battle.json:EndAutoSweep` -> ['Quit Automatic Battle Mode']
- `Battle.json:EndAutoSweepButton` -> ['End Training']
- `Battle.json:AutoSweepButton` -> ['Auto Battle', 'Auto']
- `Casual.json:StartCasual` -> ['Casual']
- `Casual.json:EnterArtsBattle` -> ['Arts Battles', 'Arts Battle']
- `Casual.json:SelectArtsBattleMode` -> ['Arts Battles', 'Arts Battle']
- `Casual.json:SelectArtsBattleNormal` -> ['Battle', 'Fight']
- `Casual.json:SelectArtsBattleEndless` -> ['Endless']
- `Casual.json:SwipeToTop` -> ['Season Pts.', 'Season Points']
- `Casual.json:SelectUnitButton` -> ['Select Squad']
- `Casual.json:StartArtsBattle` -> ['Challenge']
- `Casual.json:EndArtsBattle` -> ['Rewards']
- `Dungeon.json:StartFromTheMiddle` -> ['Flashback', 'Start from the Middle']
- `Dungeon.json:SelectNormalStory` -> ['Flashback']
- `Dungeon.json:NextTimePeriod` -> ['Next Period']
- `Dungeon.json:RunRight` -> ['Proceed']
- `Dungeon.json:RunLeft` -> ['Proceed']

## interface.json overrides

- `棱镜战` -> `Prism Battle`
- `宝石棱镜战` -> `Jewel Prism Battle`
- `光球BOSS` -> `Orb Boss`
- `废域` -> `Garden of Memories`
- `开放中` -> `['Open', 'Now Open']`
- `精选` -> `Featured`
- `跳过` -> `Skip`
- `宝珠迷宫` -> `Oubliette of Tears`
- `圣环之庭` -> `Gardens of Sacred Rings`
- `B46-B50` -> `L46~L50`
- `竞技场` -> `Arena`
- `出击` -> `Sortie`
- `追溯过去` -> `Flashback`
- `第二章` -> `Chapter 2`
- `第三章` -> `Chapter 3`
- `第四章` -> `Chapter 4`
- `第五章` -> `Chapter 5`
- `序章` -> `Prologue`
- `第一章` -> `Chapter 1`
- `消耗备用体力` -> `Backup Stamina`
- `炎之回廊` -> `Caverns of Fire`
- `冰之回廊` -> `Caverns of Ice`
- `雷之回廊` -> `Caverns of Thunder`
- `光之回廊` -> `Caverns of Light`
- `暗之回廊` -> `Caverns of Darkness`
- `黄金跳虫巢穴` -> `Gold Skitterer Hive`
- `雷鸣之庭` -> `Garden of Thunderstrikes`
- `无尽模式` -> `ENDLESS`
- `深渊重锤` -> `Abyssal Crusher`
- `钻石眼魔` -> `Chrysalis`
- `针嘴鸟` -> `Razorwing`
- `群山重锤` -> `Alloy Crusher`
- `冰雹马` -> `Hail Gorgon`
- `石柱像T` -> `Pyle Golem T`
- `坚甲皓珠` -> `Gyrevault`
- `掩面死神O` -> `Veiled Charon O`
- `阿拉克尼巨蛛A` -> `Arachne A`
- `异度监测之眼R` -> `Exo Observer R`
- `异度监测之眼B` -> `Exo Observer B`
- `异度监测之眼Y` -> `Exo Observer Y`
- `异度监测之眼W` -> `Exo Observer W`
- `异度监测之眼P` -> `Exo Observer P`
- `空无R` -> `Nihil Rectus R`
- `空无B` -> `Nihil Rectus B`
- `空无Y` -> `Nihil Rectus Y`
- `空无W` -> `Nihil Rectus W`
- `空无P` -> `Nihil Rectus P`
- `阿蒙之门R` -> `Amon R`
- `阿蒙之门B` -> `Amon B`
- `阿蒙之门Y` -> `Amon Y`
- `阿蒙之门W` -> `Amon W`
- `阿蒙之门P` -> `Amon P`
- `\[31A\]普通` -> `NORMAL \[31-A\] BATTLE`
- `\[31A\]困难` -> `HARD \[31-A\] BATTLE`
- `\[31B\]普通` -> `NORMAL \[31-B\] BATTLE`
- `\[31B\]困难` -> `HARD \[31-B\] BATTLE`
- `\[31C\]普通` -> `NORMAL \[31-C\] BATTLE`
- `\[31C\]困难` -> `HARD \[31-C\] BATTLE`
- `\[31D\]普通` -> `NORMAL \[31-D\] BATTLE`
- `\[31D\]困难` -> `HARD \[31-D\] BATTLE`
- `\[31E\]普通` -> `NORMAL \[31-E\] BATTLE`
- `\[31E\]困难` -> `HARD \[31-E\] BATTLE`
- `\[31F\]普通` -> `NORMAL \[31-F\] BATTLE`
- `\[31F\]困难` -> `HARD \[31-F\] BATTLE`
- `\[31X\]普通` -> `NORMAL \[31-X\] BATTLE`
- `\[31X\]困难` -> `HARD \[31-X\] BATTLE`
- `\[MIX\]困难` -> `\[MIX\]`
- `Story Maze Stage / SelectStageType` (option override): `Flashback` -> `Relive Memories` (EN radial menu)
- `Stamina / Ticket / Stamina (use backup if insufficient)` (option override): `ConsumeAPStones` -> And gate on `Use Reserve Life Points`

## Known-unverified (Phase 4 debug loop must confirm on live EN client)

- Stage-type tabs: Prism Battle / Jewel Prism Battle / Orb Boss / Garden of Memories (废域)
- Mission tabs: Total/Cumulative (累计) wording
- AP dialogs: AtConfirmConsumeRate title, ApNotEnough wording; UseAPOrTickets/AddAP/ClearAP templates and the insufficient-stamina prompt shown before the Recover Life Point(s) modal
- Story Maze after `Relive Memories`: SelectStory/PreviousStory/NextStory/SelectDay/SelectTime/SelectUnit on the EN past-story picker
- Auto-sweep buttons: EndAutoSweep / AutoSweepButton wording
- Arts Battles stage list format (`NORMAL [31-A] BATTLE` pattern) and MIX stage
- Event status text (Open/Now Open), Featured tab, Event Prism Battle entry
- Baseball node (SkipBaseball), ClickScreen second alternative, Challenge button
- Battle tutorial tips: no ClickScreen string on the EN tip; dismissal unhandled
- Template-retained nodes: AtHomePage2/TopLevel crops, TimeTrainingArena icon, Consume*/AddAp/ClearAp icons
- EN boss names on select screens (core name without [Vision] prefix assumed)

## EN layout changes (verified on the live client, 2026-12-15)

- Hub variants: the early hub (Main Scenario Chapter 1 Day 4) shows the bottom bar
  Menu 57,637 | Recruit 158,636 | Gift 276,636 | Missions 357,637, Battles 968,637,
  Extras 1182,636, and no HOME button. The other hub variant shows Menu 90,658 |
  Missions 280,655 with a HOME button bottom-right. AtHomepage/EndHomepage key on the
  bottom-left `Menu` button (roi 40,600,140,100): both variants show it, the Menu dial
  does not.
- Gift: the CN node works unchanged on EN. Its roi [207,557,178,163] covers the early
  hub's Gift button at 276,636; the other hub variant has no Gift label there, so the
  node simply does not match on it. (The Menu dial also has a Gift entry, unused.)
- Gift Box `Claim All`: OCR reads the label whether or not anything is claimable, so
  `GetGift` is an And with a saturation gate. Live frames: enabled pill 8567 px with
  S>=80 (CN template S 125-140); empty box 0 px (S 38-51, max 51). Both verified.
- ClickScreen: EN has no "Tap screen to proceed" in dialogue (the whole box is
  tappable), but the string DOES appear on the memoria/acquire overlay under
  "SS[...] Acquired", so ClickScreen still handles reward popups and still cannot
  dismiss a dialogue line.
- SkipStory's CN template matches the EN dialogue `>|` button at (1105,46,52,49);
  clicking it through is untested (destructive to story).
- Dialogue cluster in 1280x720: `<` 957,69 | pause 1035,69 | `>|` 1123,69 | `>>` 1226,69;
  the hub/Garden dialogue row has 8 buttons (back, cat/home, frame, log, gear, pause,
  skip, fast-forward).
- Missions, enabled Claim All (capture 20-59): Milestones tab selected, GetReward And
  hits (OCR `C...` at 1034,601, ColorMatch count 10655). All tab nodes match as on
  the disabled live frame; the capture is shifted ~15 px up so ConfirmAtDailyMission
  (roi y=0) reads `Missior` there only because the title is cropped.
- Main Scenario radial (capture 21-01): reached from the hub entry card. Hub card OCR
  is `Main` (536,563) + `Scenario` (577,559); radial header is `Main Scenario`
  (528,555), so MainStory's roi/expected cover both (clicks card at ~609,568).
  Radial labels: Continue 518,432 (icon ~557,378); Socializations & Recollections
  333,498; Relive Memories 609,498 (icon ~668,458); locked Latest Munitions Store
  226,389 and Latest Free Time 160,498; GoBack hits the back arrow (34,9,50,55).
  Story Maze Stage override now targets `Relive Memories` (was CN `Flashback`); the
  base target_offset lands at ~660,462 = icon. Screen after clicking it unverified.
  Base SelectStageType/SelectStory/SelectDay/SelectUnit without option overrides
  still false-hit radial labels (hazard if used outside Story Maze Farming).
- Recover Life Point(s) modal (capture 21-04): buttons Spend Quartz / Use Reserve
  Life Points / Use Lifestones, grey (S<100, 0 px) when Life Points to Restore=0.
  ConsumeAPStones is now And(OCR `Use Lifestones`, ColorMatch S>=100 count 400) on
  roi [810,565,320,85]; Stamina/Ticket backup case uses the same gate on
  `Use Reserve Life Points` roi [480,565,340,85]. ExitWindow's CN template hits
  the modal X (1100,81,69,67). UseAPOrTickets/AddAP/ClearAP templates and
  AtConfirmConsumeRate do not match this frame; HasSelectedUnit false-hits
  `Usage History` at 303,99 (roi 256,58,833,61) on this modal.
- Settings panel (capture 21-05): no pipeline node; ExitWindow hits its X
  (1111,30,69,67).
- Battle (captures 21-09 tutorial tip, 21-09_1 ready screen): Auto hits AUTO OFF
  (208,23 / 220,24); IsAutoOn/Full/EndFight/Sally/ClickScreen/SkipStory/GiveUp all
  miss. `Withdraw` is only the keyboard hint at (650,678), so GiveUp does not
  take it. The tutorial tip has no ClickScreen string; dismissing it is unhandled.
- Arena training stage list (capture 21-22): header `Basic Training` (105,3) with
  clear count 2/5, rows Beginner Lv. 1/2/3 (Slash/Pierce/Crush), pink `Sortie`
  button at (878,610). ArenaTraining now expects Basic Training / Arena Training;
  Arena Training Farming's StartFight override (`Sortie`, roi 277,411,1000,265)
  hits that button, and base Sally (`Sortie`) also hits it. SelectStageType for
  that task is now `Arena` (was Hyperbolic Time Arena, a CN->EN mix-up: CN 竞技场
  is Arena; Hyperbolic Time Arena is CN 时之修炼场). GoBack's CN arrow template
  does NOT match this screen's back arrow. Base SelectStageType/SelectBoss/
  SelectOrbBoss/SelectLevel (no expected) and HasSelectedUnit/SelectUnit/
  HasSelectedArtsBattleUnit (no expected) false-hit here without their task/
  option overrides; the Squad option now matches EN's default `Squad N` names as
  well as CN-style `01` (so HasSelectedUnit no longer misses with Squad=1).
  The screen after Sortie and the list containing the `Arena` entry are unseen.

